"""Build a deterministic, reviewable semantic snapshot from an exact Git revision.

Scope: explicitly tracked Grounding Pack lines, ADR identity/status, optional
Python/JS import *syntax*, and authored .sensemaking/knowledge/*.json records.
We never synthesize owner intent, semantic dependencies or test guarantees.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

# Preserve the previous private import name for existing callers.
from .authored_contract_validation import _validate_authored_contract_flows as _validate_authored_contract_flows
from .knowledge import (
    AUTHORED_SCHEMA_VERSIONS, KnowledgeClaim, KnowledgeRelation, KnowledgeSnapshot, read_authored_claim,
    read_authored_relation, stable_id, validate_snapshot,
)
from .continuity import PROFILE, verify_pins
from .committed_source import CommittedSourceUnsupported, CommittedSourceView
from .models import ObservationKind
from .probes import probe_js_module_imports, probe_manifest_dependencies, probe_python_imports
# Retain the previous import surface for existing consumers. The definitions
# now live in the shared low-level source boundary, not the snapshot builder.
from .source_access import (
    _filtered_paths as _filtered_paths,
    _git as _git,
    _local_evidence_path as _local_evidence_path,
    _source as _source,
    _source_fingerprint,
    temporary_commit_checkout as temporary_commit_checkout,
    verified_tracked_sources as verified_tracked_sources,
)

_TAG = re.compile(r"(?:\[(policy|code|test|owner|delegated):\s*([^\]]+)\]|\[(hypothesis)\])\s*$")
_STATUS = re.compile(r"^\*\*Status:?\*\*:?\s*(.+)$", re.IGNORECASE)
_GROUNDING = (".sensemaking/intent.md", ".sensemaking/context.md", ".sensemaking/invariants.md")
_LIMITS = (
    "This is a bounded projection of tracked sources; missing claims/edges mean NOT ASSESSED, not absent.",
    "Declared authorities, authored edges and cited tests are source claims, not automatically verified truth.",
    "Observed code imports are syntax only; neither runtime dependency nor architectural significance is inferred.",
    "No query or graph relationship authorizes a product decision, merge, deployment or release.",
)


def _check_authored_evidence(root: Path, tracked: set[str], refs: tuple[str, ...]) -> None:
    for ref in refs:
        path = _local_evidence_path(ref)
        if path is not None:
            _source(root, tracked, path)


def _source_hashes(
    root: Path, tracked: set[str], refs: tuple[str, ...], *,
    fingerprint_memo: dict[Path, str] | None = None,
) -> dict[str, str]:
    """Hash supported, tracked evidence so changed cited bytes remain visible.

    Each reference still undergoes its original source validation. Reuse only
    the digest for the same validated path within the enclosing snapshot build.
    Each record gets its own sorted mapping, preserving source attribution.
    """
    hashes: dict[str, str] = {}
    for ref in refs:
        local = _local_evidence_path(ref)
        if local is not None:
            source = _source(root, tracked, local)
            hashes[local] = _source_fingerprint(source, memo=fingerprint_memo)
    return dict(sorted(hashes.items()))


def _grounding_claims(
    root: Path, tracked: set[str], *, fingerprint_memo: dict[Path, str] | None = None,
) -> list[KnowledgeClaim]:
    paths = [* _GROUNDING, *(p for p in sorted(tracked) if p.startswith(".sensemaking/decisions/") and p.endswith(".md"))]
    found: list[KnowledgeClaim] = []
    for path in paths:
        if path not in tracked:
            continue
        lines = _source(root, tracked, path).read_text(encoding="utf-8").splitlines()
        kind = "goal" if path.endswith("intent.md") else "invariant" if path.endswith("invariants.md") else "decision" if "/decisions/" in path else "domain_concept"
        for line_num, line in enumerate(lines, 1):
            m = _TAG.search(line)
            if not m:
                continue
            authority = m.group(1) or "hypothesis"
            authority_ref = (m.group(2) or "hypothesis").strip()
            statement = line[:m.start()].strip()
            if not statement or statement.startswith("#"):
                continue
            source_ref = f"file:{path}:line:{line_num}"
            referenced = authority_ref if authority in {"policy", "code", "test"} else None
            present = None
            if referenced:
                try:
                    _source(root, tracked, referenced)
                    present = True
                except ValueError:
                    present = False
            hashes = _source_hashes(root, tracked, (source_ref,), fingerprint_memo=fingerprint_memo)
            if present is True and referenced:
                hashes.update(_source_hashes(root, tracked, (f"file:{referenced}",), fingerprint_memo=fingerprint_memo))
            found.append(KnowledgeClaim(
                id=stable_id("pack", path, str(line_num), statement, authority),
                kind=kind, statement=statement,
                epistemic_status="hypothetical" if authority == "hypothesis" else "declared",
                authority_kind=authority, authority_ref=authority_ref,
                source_ref=source_ref, evidence_refs=(source_ref,),
                attributes={"cited_source_present": present, "authority_verified": False,
                            "scope": "tagged Grounding Pack statement",
                            "source_sha256": hashes},
            ))
    return found


def _adr_excerpts(lines: list[str], max_chars: int = 1600) -> dict[str, str]:
    """Bounded verbatim ADR context/decision/consequence excerpts, NOT a summary."""
    sections: dict[str, list[str]] = {}
    current: str | None = None
    for line in lines:
        if line.startswith("## "):
            name = line[3:].strip().lower()
            current = name if name in {"context", "decision", "consequences", "rationale", "alternatives"} else None
            if current is not None:
                sections.setdefault(current, [])
        elif current is not None:
            sections[current].append(line)
    result: dict[str, str] = {}
    for name, body in sections.items():
        full_text = "\n".join(body).strip()
        if full_text:
            result[name] = full_text[:max_chars]
            if len(full_text) > max_chars:
                result[name + "_excerpt_truncated"] = "true"
    return result


def _adr_claims(
    root: Path, tracked: set[str], *, fingerprint_memo: dict[Path, str] | None = None,
) -> list[KnowledgeClaim]:
    result = []
    for p in sorted(tracked):
        if not re.fullmatch(r"docs/adr/\d{3,4}-[^/]+\.md", p):
            continue
        lines = _source(root, tracked, p).read_text(encoding="utf-8").splitlines()
        title = lines[0].lstrip("# ").strip() if lines else ""
        if not title:
            continue
        state = "unclassified"
        for line in lines[:18]:
            m = _STATUS.match(line.strip())
            if m:
                state = m.group(1).strip()
                break
        source_ref = f"file:{p}:line:1"
        result.append(KnowledgeClaim(
            id="adr:" + Path(p).name.split("-", 1)[0],
            kind="decision",
            statement=title, epistemic_status="observed",
            authority_kind="document", authority_ref=p,
            source_ref=source_ref, evidence_refs=(source_ref,),
            attributes={"declared_adr_status": state, "authority_verified": False,
                        "source_sha256": _source_hashes(root, tracked, (source_ref,), fingerprint_memo=fingerprint_memo),
                        "verbatim_sections": _adr_excerpts(lines),
                        "scope": "ADR title/status + bounded literal excerpts; source remains authoritative"},
        ))
    return result


def _authored_records(
    root: Path, tracked: set[str], target_ref: str | None = None, *,
    fingerprint_memo: dict[Path, str] | None = None,
) -> tuple[list[KnowledgeClaim], list[KnowledgeRelation]]:
    claims: list[KnowledgeClaim] = []
    edges: list[KnowledgeRelation] = []
    for p in sorted(tracked):
        if not p.startswith(".sensemaking/knowledge/") or not p.endswith(".json"):
            continue
        data = json.loads(_source(root, tracked, p).read_text(encoding="utf-8"))
        if not isinstance(data, dict) or set(data) != {"schema_version", "claims", "relations"} or data["schema_version"] not in AUTHORED_SCHEMA_VERSIONS:
            raise ValueError(f"invalid authored knowledge document: {p}")
        if not isinstance(data["claims"], list) or not isinstance(data["relations"], list):
            raise ValueError(f"authored claim/relation sets must be arrays: {p}")
        if len(data["claims"]) > 500 or len(data["relations"]) > 1000:
            raise ValueError(f"authored record oversized: {p}")
        for record in data["claims"]:
            claim = read_authored_claim(record, source_ref=f"file:{p}", schema_version=data["schema_version"])
            _check_authored_evidence(root, tracked, claim.evidence_refs)
            if PROFILE in claim.attributes:
                verify_pins(root, claim.attributes[PROFILE], target_ref)
            for owned_path in claim.attributes.get("owned_paths", []):
                _source(root, tracked, owned_path)
            references = (*claim.evidence_refs,
                          *(f"file:{owned}" for owned in claim.attributes.get("owned_paths", [])),
                          f"file:{p}")
            if claim.authority_kind in {"policy", "code", "test"}:
                _source(root, tracked, claim.authority_ref)
                references = (*references, f"file:{claim.authority_ref}")
            claims.append(KnowledgeClaim(
                **{**claim.__dict__, "attributes": {
                    **claim.attributes, "source_sha256": _source_hashes(root, tracked, references, fingerprint_memo=fingerprint_memo),
                }}
            ))
        for record in data["relations"]:
            relation = read_authored_relation(record, source_ref=f"file:{p}", schema_version=data["schema_version"])
            _check_authored_evidence(root, tracked, relation.evidence_refs)
            edges.append(KnowledgeRelation(
                **{**relation.__dict__, "attributes": {
                    **relation.attributes,
                    "source_sha256": _source_hashes(
                        root, tracked, (*relation.evidence_refs, f"file:{p}"),
                        fingerprint_memo=fingerprint_memo,
                    ),
                }}
            ))
    _validate_authored_contract_flows(root, tracked, claims, edges)
    return claims, edges


def _import_syntax(
    root: Path, tracked: set[str], target_ref: str, limit: int, *,
    fingerprint_memo: dict[Path, str] | None = None,
) -> tuple[list[KnowledgeClaim], list[KnowledgeRelation], bool]:
    result = probe_python_imports(root, target_ref=target_ref)
    items = [o for o in result.observations if o.kind is ObservationKind.PYTHON_IMPORT and o.subject in tracked]
    truncated = len(items) > limit or result.completeness.value != "complete"
    claims: dict[str, KnowledgeClaim] = {}
    edges: list[KnowledgeRelation] = []
    fingerprints: dict[str, dict[str, str]] = {}
    for item in sorted(items, key=lambda x: x.id)[:limit]:
        if item.subject not in fingerprints:
            fingerprints[item.subject] = _source_hashes(
                root, tracked, (f"file:{item.subject}",), fingerprint_memo=fingerprint_memo,
            )
        hashes = fingerprints[item.subject]
        source_id = stable_id("file", item.subject)
        # A relative spelling has importer-local meaning. Preserve the shared
        # absolute lexical identity and the original observation/edge identities.
        relative_literal = item.object.startswith(".")
        module_id = (
            stable_id("module", item.subject, item.object)
            if relative_literal else stable_id("module", item.object)
        )
        for key, kind, statement in ((source_id, "source", item.subject), (module_id, "domain_concept", "Imported module syntax: " + item.object)):
            if key not in claims:
                claims[key] = KnowledgeClaim(
                    id=key, kind=kind, statement=statement, epistemic_status="observed",
                    authority_kind="mechanical", authority_ref="probe:python-imports-v1",
                    source_ref=f"file:{item.subject}", evidence_refs=item.evidence_refs,
                    attributes={
                        "scope": "Python AST import syntax only",
                        "authority_verified": False,
                        "source_sha256": hashes,
                        **({
                            "identity_scope": "IMPORTER_LOCAL_LITERAL",
                            "import_literal": item.object,
                        } if relative_literal and key == module_id else {}),
                    },
                )
        edges.append(KnowledgeRelation(
            id=stable_id("import", item.id), subject=source_id, predicate="references",
            object=module_id, epistemic_status="observed", derivation="mechanical",
            source_ref=f"file:{item.subject}", evidence_refs=item.evidence_refs,
            attributes={
                "scope": "import syntax, not runtime or architecture",
                "source_sha256": hashes,
            },
        ))
    return list(claims.values()), edges, truncated




def _js_module_import_syntax(
    root: Path, tracked: set[str], target_ref: str, limit: int, *,
    fingerprint_memo: dict[Path, str] | None = None,
) -> tuple[list[KnowledgeClaim], list[KnowledgeRelation], bool]:
    """Project opt-in literal ES module specifiers, never resolved dependencies."""
    probe = probe_js_module_imports(root, target_ref=target_ref)
    items = [
        item for item in probe.observations
        if item.kind is ObservationKind.JS_MODULE_IMPORT and item.subject in tracked
    ]
    partial = len(items) > limit or probe.completeness.value != "complete"
    claims: dict[str, KnowledgeClaim] = {}
    edges: list[KnowledgeRelation] = []
    fingerprints: dict[str, dict[str, str]] = {}
    for item in sorted(items, key=lambda ob: ob.id)[:limit]:
        source = f"file:{item.subject}"
        if item.subject not in fingerprints:
            fingerprints[item.subject] = _source_hashes(root, tracked, (source,), fingerprint_memo=fingerprint_memo)
        hashes = fingerprints[item.subject]
        file_id = stable_id("file", item.subject)
        # A relative literal only has source-local meaning; do not merge
        # different importers into one provenance-bearing target claim.
        specifier_id = stable_id("js-module-specifier", item.subject, item.object)
        if file_id not in claims:
            claims[file_id] = KnowledgeClaim(
                id=file_id, kind="source", statement=item.subject,
                epistemic_status="observed", authority_kind="mechanical",
                authority_ref="probe:js-module-imports-v1",
                source_ref=source, evidence_refs=item.evidence_refs,
                attributes={
                    "scope": "Git-tracked JS/TS source with static ESM import syntax",
                    "authority_verified": False, "source_sha256": hashes,
                },
            )
        if specifier_id not in claims:
            claims[specifier_id] = KnowledgeClaim(
                id=specifier_id, kind="domain_concept",
                statement="Static JS/TS module specifier: " + item.object,
                epistemic_status="observed", authority_kind="mechanical",
                authority_ref="probe:js-module-imports-v1",
                source_ref=source, evidence_refs=item.evidence_refs,
                attributes={
                    "scope": "literal module specifier, never resolved or installed",
                    "authority_verified": False, "source_sha256": hashes,
                },
            )
        edges.append(KnowledgeRelation(
            id=stable_id("js-module-reference", item.id),
            subject=file_id, predicate="references", object=specifier_id,
            epistemic_status="observed", derivation="mechanical",
            source_ref=source, evidence_refs=item.evidence_refs,
            attributes={
                "scope": "static ES module syntax; not runtime or architecture",
                "source_sha256": hashes,
            },
        ))
    return list(claims.values()), edges, partial


def _manifest_dependency_declarations(
    root: Path, tracked: set[str], target_ref: str, limit: int, *,
    fingerprint_memo: dict[Path, str] | None = None,
) -> tuple[list[KnowledgeClaim], list[KnowledgeRelation], bool]:
    """Project already-supported manifest declarations as source-linked knowledge.

    A declaration is neither a resolved/installed dependency nor proof that a
    module imports it. Use one identity per manifest, field and declaration so
    different versions and optional/dev roles cannot be accidentally merged.
    """
    result = probe_manifest_dependencies(root, target_ref=target_ref)
    items = [ob for ob in result.observations
             if ob.kind is ObservationKind.MANIFEST_DEPENDENCY and ob.subject in tracked]
    partial = len(items) > limit or result.completeness.value != "complete"
    claims: dict[str, KnowledgeClaim] = {}
    relations: dict[str, KnowledgeRelation] = {}
    fingerprints: dict[str, dict[str, str]] = {}
    for item in sorted(items, key=lambda ob: ob.id)[:limit]:
        if item.subject not in fingerprints:
            fingerprints[item.subject] = _source_hashes(
                root, tracked, (f"file:{item.subject}",), fingerprint_memo=fingerprint_memo,
            )
        hashes = fingerprints[item.subject]
        source_id = stable_id("file", item.subject)
        field = str(item.metadata.get("manifest_field", "unknown"))
        declaration_id = stable_id("manifest-dependency", item.subject, field, item.object)
        source = f"file:{item.subject}"
        if source_id not in claims:
            claims[source_id] = KnowledgeClaim(
                id=source_id, kind="source", statement=item.subject,
                epistemic_status="observed", authority_kind="mechanical",
                authority_ref="probe:manifest-dependencies-v1",
                source_ref=source, evidence_refs=item.evidence_refs,
                attributes={
                    "scope": "Git-tracked manifest declaration source",
                    "authority_verified": False,
                    "source_sha256": hashes,
                },
            )
        claims[declaration_id] = KnowledgeClaim(
            id=declaration_id, kind="domain_concept",
            statement=f"Declared manifest dependency ({field}): {item.object}",
            epistemic_status="observed", authority_kind="mechanical",
            authority_ref="probe:manifest-dependencies-v1",
            source_ref=source, evidence_refs=item.evidence_refs,
            attributes={
                "scope": "manifest declaration, not installed/runtime dependency",
                "manifest_field": field,
                "authority_verified": False,
                "source_sha256": hashes,
            },
        )
        relation_id = stable_id("manifest-dependency-reference", item.id)
        relations[relation_id] = KnowledgeRelation(
            id=relation_id,
            subject=source_id, predicate="references", object=declaration_id,
            epistemic_status="observed", derivation="mechanical",
            source_ref=source, evidence_refs=item.evidence_refs,
            attributes={
                "manifest_field": field,
                "scope": "declared dependency only; installation/import not established",
                "source_sha256": hashes,
            },
        )
    return list(claims.values()), list(relations.values()), partial


def build_knowledge_snapshot(
    repo_root: str | Path, *,
    repository: str, target_ref: str,
    include_python_imports: bool = False,
    max_imports: int = 1000,
    include_js_module_imports: bool = False,
    max_js_imports: int = 1000,
    include_manifest_dependencies: bool = False,
    max_manifest_dependencies: int = 1000,
    include_repository_structure: bool = False,
    max_structural_files: int = 600,
    checkout_snapshot: tuple[Path, set[str]] | None = None,
) -> KnowledgeSnapshot:
    if not repository.strip() or len(repository) > 255:
        raise ValueError("explicit repository identity is required")
    if not 0 <= max_imports <= 10000:
        raise ValueError("max_imports must be between 0 and 10000")
    if not 0 <= max_js_imports <= 10000:
        raise ValueError("max_js_imports must be between 0 and 10000")
    if not 0 <= max_manifest_dependencies <= 10000:
        raise ValueError("max_manifest_dependencies must be between 0 and 10000")
    if not 1 <= max_structural_files <= 2000:
        raise ValueError("max_structural_files must be between 1 and 2000")
    if isinstance(repo_root, CommittedSourceView):
        # Exact committed view: already clean by construction; no checkout to verify.
        if (include_python_imports or include_js_module_imports or include_manifest_dependencies
                or include_repository_structure):
            raise CommittedSourceUnsupported("opt-in source profiles need a checkout")
        root, tracked = repo_root, repo_root.tracked
    elif checkout_snapshot is not None:
        # The caller has just observed this exact checkout clean at target_ref and has applied
        # representation_witness itself (the workspace fast path does; see workspace_knowledge).
        root, tracked = checkout_snapshot
    else:
        # Active-checkout builds refuse bytes that this configuration would not check out: a clean
        # status cannot show that difference, because status normalises line endings.
        root, tracked = verified_tracked_sources(repo_root, target_ref, representation=True)
    # The validated source boundary is one exact clean checkout. Retain only
    # path/digest entries during this build; no reuse across builds or revisions.
    fingerprint_memo: dict[Path, str] = {}
    claims = [
        *_grounding_claims(root, tracked, fingerprint_memo=fingerprint_memo),
        *_adr_claims(root, tracked, fingerprint_memo=fingerprint_memo),
    ]
    authored_claims, authored_edges = _authored_records(
        root, tracked, target_ref, fingerprint_memo=fingerprint_memo,
    )
    claims.extend(authored_claims)
    edges = [*authored_edges]
    limits = list(_LIMITS)
    scope = ["tracked Grounding Pack lines", "tracked ADR title/status", "tracked authored knowledge JSON"]
    if include_repository_structure:
        from .repository_bootstrap import structural_records
        structural_claims, structural_edges, partial = structural_records(
            root, tracked, max_structural_files=max_structural_files,
            _fingerprint_memo=fingerprint_memo,
        )
        claims.extend(structural_claims)
        edges.extend(structural_edges)
        scope.append("opt-in Git-tracked file/directory containment skeleton")
        if partial:
            limits.append("Structural file selection truncated; unselected paths are NOT ASSESSED.")
    if include_python_imports:
        extra_claims, extra_edges, partial = _import_syntax(
            root, tracked, target_ref, max_imports, fingerprint_memo=fingerprint_memo,
        )
        existing = {claim.id: claim for claim in claims}
        for claim in extra_claims:
            previous = existing.get(claim.id)
            if previous is None:
                claims.append(claim)
                existing[claim.id] = claim
            elif not (previous.kind == claim.kind and previous.statement == claim.statement):
                raise ValueError(f"conflicting knowledge claim identity: {claim.id}")
        edges.extend(extra_edges)
        scope.append("opt-in Python AST import syntax")
        if partial:
            limits.append("Python import observations truncated or partially parsed; absence is NOT ASSESSED.")
    if include_js_module_imports:
        extra_claims, extra_edges, partial = _js_module_import_syntax(
            root, tracked, target_ref, max_js_imports, fingerprint_memo=fingerprint_memo,
        )
        existing = {claim.id: claim for claim in claims}
        for claim in extra_claims:
            previous = existing.get(claim.id)
            if previous is None:
                claims.append(claim)
                existing[claim.id] = claim
            elif previous.kind != claim.kind or previous.statement != claim.statement:
                raise ValueError(f"conflicting knowledge claim identity: {claim.id}")
        edges.extend(extra_edges)
        scope.append("opt-in static JS/TS ESM module specifiers")
        limits.append(
            "JS/TS source observes only bounded literal static import/re-export "
            "specifiers; CommonJS, dynamic imports, aliases, runtime resolution "
            "and architectural dependency are NOT ASSESSED."
        )
        if partial:
            limits.append("Some JS/TS syntax, source files or observations are NOT ASSESSED.")
    if include_manifest_dependencies:
        extra_claims, extra_edges, partial = _manifest_dependency_declarations(
            root, tracked, target_ref, max_manifest_dependencies, fingerprint_memo=fingerprint_memo,
        )
        existing = {claim.id: claim for claim in claims}
        for claim in extra_claims:
            previous = existing.get(claim.id)
            if previous is None:
                claims.append(claim)
                existing[claim.id] = claim
            elif not (previous.kind == claim.kind and previous.statement == claim.statement):
                raise ValueError(f"conflicting knowledge claim identity: {claim.id}")
        edges.extend(extra_edges)
        scope.append("opt-in tracked manifest dependency declarations")
        limits.append(
            "Only supported pyproject.toml, package.json and requirements.txt fields "
            "are observed; declarations do not prove resolved, installed or imported dependencies."
        )
        if partial:
            limits.append("Manifest declarations truncated or partially parsed; absence is NOT ASSESSED.")
    snapshot = KnowledgeSnapshot(
        repository=repository.strip(), target_ref=target_ref,
        claims=tuple(sorted(claims, key=lambda x: x.id)),
        relations=tuple(sorted(edges, key=lambda x: x.id)),
        source_scope=tuple(scope), limits=tuple(limits),
    )
    validate_snapshot(snapshot)
    return snapshot
