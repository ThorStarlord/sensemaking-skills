"""Read-only draft verification for Git-authored semantic records.

Proposals are often untracked or edited in a dirty engineering workspace.
This checks schema, references, identity and linkage without indexing those
working bytes as committed architectural truth. Full source-pinned indexing
continues to require a separate CLEAN exact Git checkout.
"""

from __future__ import annotations

import hashlib
import json
import locale
import re
from pathlib import Path

from .continuity import PROFILE, verify_pins
from .knowledge import (
    AUTHORED_SCHEMA_VERSIONS, KnowledgeClaim, KnowledgeSnapshot, read_authored_claim,
    read_authored_relation, stable_id, validate_snapshot,
)
from .authored_contract_validation import _validate_authored_contract_flows
from .source_access import (
    _local_evidence_path, _source, committed_tree_paths,
    require_unredirected_git_environment, resolve_workspace_commit,
)
from .worktree_context import GitReadError, guarded_git_text, hidden_index_flag_paths

_LOCALE = locale.getpreferredencoding(False)  # the codec text=True used before

_ADR_PATH = re.compile(r"docs/adr/(\d{3,4})-[^/]+\.md\Z")
_MAX_PROPOSAL_BYTES = 524288


def _git(repo_root: Path, *arguments: str) -> str:
    # Guarded: fsmonitor and repository hooks are disabled. Configured filters keep running, as before.
    # Messages, codec and wording are the original ones.
    try:
        return guarded_git_text(repo_root, "--no-replace-objects", *arguments, disable_filters=False,
                                encoding=_LOCALE, errors="strict").strip()
    except GitReadError as exc:
        raise ValueError(f"Git source inspection failed: {exc.detail}") from exc


def _head_pack(root: Path, target_ref: str, relative: str) -> dict:
    """Read the sampled literal commit, not a moving HEAD or a replacement object."""
    try:
        # Preserve literal UTF-8 bytes and the established committed-pack size
        # contract. Unlike a proposal, this is an already reviewed pack.
        text = guarded_git_text(
            root, "--no-replace-objects", "cat-file", "blob", f"{target_ref}:{relative}",
            disable_filters=False, errors="strict",
        )
    except GitReadError as exc:
        raise ValueError(f"cannot read committed knowledge pack at {target_ref}: {relative}") from exc
    data = json.loads(text)
    if (
        not isinstance(data, dict)
        or data.get("schema_version") not in AUTHORED_SCHEMA_VERSIONS
        or not isinstance(data.get("claims"), list)
        or not isinstance(data.get("relations"), list)
    ):
        raise ValueError(f"invalid committed authored knowledge: {relative}")
    return data


def _safe_pack_path(root: Path, path: Path, *, detached: bool = False) -> tuple[Path, str]:
    candidate = path if path.is_absolute() else root / path
    relative = candidate.absolute().relative_to(root)
    allowed = (
        (("artifacts", "history"), (".sensemaking", "proposals"))
        if detached else ((".sensemaking", "knowledge"),)
    )
    if (
        not relative.parts or ".." in relative.parts
        or len(relative.parts) != 3
        or relative.parts[:2] not in allowed
        or relative.suffix != ".json"
    ):
        if detached:
            raise ValueError("detached draft must be a JSON file under artifacts/history/ or .sensemaking/proposals/")
        raise ValueError("proposal must be a JSON file under .sensemaking/knowledge/")
    current = root
    for index, part in enumerate(relative.parts):
        current = current / part
        if current.is_symlink():
            raise ValueError(f"symlink proposal refused: {relative}")
        if index < len(relative.parts) - 1 and current.exists() and not current.is_dir():
            raise ValueError(f"proposal parent is not a directory: {relative}")
    if not candidate.resolve().is_relative_to(root):
        raise ValueError("proposal escapes repository")
    return candidate, relative.as_posix()


def _safe_proposal(root: Path, proposal: Path, *, detached: bool = False) -> tuple[Path, str]:
    candidate, relative = _safe_pack_path(root, proposal, detached=detached)
    if not candidate.is_file() or candidate.stat().st_size > _MAX_PROPOSAL_BYTES:
        raise ValueError("proposal missing or exceeds 512 KiB")
    return candidate, relative


def inspect_knowledge_proposal(
    repo_root: Path, proposal: Path, *, destination: Path | None = None,
) -> dict:
    """Inspect proposed authored knowledge without clean-worktree requirements.

    The result is a mechanical preflight, NEVER semantic review/acceptance.
    All referenced local evidence must be Git tracked even for dirty proposals.
    """
    return _inspect_knowledge_proposals(repo_root, proposal, destination=destination)


def inspect_knowledge_proposal_set(repo_root: Path, proposals: tuple[Path, ...]) -> dict:
    """Validate an explicit set of working packs together, not a candidate commit."""
    if not 2 <= len(proposals) <= 8:
        raise ValueError("joint proposal preflight requires 2..8 distinct direct knowledge packs")
    return _inspect_knowledge_proposals(
        repo_root, proposals[0], additional_proposals=proposals[1:],
    )


def _inspect_knowledge_proposals(
    repo_root: Path, proposal: Path, *, destination: Path | None = None,
    additional_proposals: tuple[Path, ...] = (),
) -> dict:
    joint = bool(additional_proposals)
    if joint and destination is not None:
        raise ValueError("joint proposal preflight does not support detached destinations")
    require_unredirected_git_environment("knowledge proposal checks")
    root = repo_root.resolve()
    if not (root / ".git").exists():
        raise ValueError("target must be a Git checkout")
    path, source_relative = _safe_proposal(root, proposal, detached=destination is not None)
    if destination is None:
        relative = source_relative
        destination_path = path
    else:
        destination_path, relative = _safe_pack_path(root, destination)
    selected = [(path, relative)]
    if joint:
        selected.extend(_safe_proposal(root, extra) for extra in additional_proposals)
    selected_names = {name for _, name in selected}
    if len(selected_names) != len(selected):
        raise ValueError("joint proposal preflight requires distinct direct knowledge packs")
    target_ref = resolve_workspace_commit(root, "HEAD", literal_objects=True)
    committed = committed_tree_paths(root, target_ref)
    tracked = set(filter(None, _git(root, "ls-files", "-z").split("\0")))
    if destination is not None:
        # Reject both existing pack paths and committed/indexed file-directory
        # conflicts even if those paths have been removed in the worktree.
        def conflicts(name: str) -> bool:
            path_parts = Path(name).parts
            destination_parts = Path(relative).parts
            prefix_length = min(len(path_parts), len(destination_parts))
            return Path(*path_parts[:prefix_length]) == Path(*destination_parts[:prefix_length])

        if destination_path.exists() or any(conflicts(name) for name in committed | tracked):
            raise ValueError("detached draft requires a new unoccupied knowledge destination")
    worktree_clean = not bool(_git(root, "--no-optional-locks", "status", "--porcelain", "--untracked-files=all"))
    # Hidden index entries (assume-unchanged, skip-worktree) are not compared by status: not clean.
    # Read only when status is clean, so a dirty preflight is never made to fail on this read.
    if worktree_clean:
        try:
            worktree_clean = not hidden_index_flag_paths(root)
        except GitReadError as exc:
            raise ValueError(f"Git source inspection failed: {exc.detail}") from exc
    claims = []
    relations = []
    pack_records = []
    proposal_digests: dict[str, str] = {}
    candidate_raw_by_pack: dict[str, dict] = {}
    for selected_path, selected_relative in selected:
        raw = selected_path.read_bytes()
        if len(raw) > _MAX_PROPOSAL_BYTES:
            raise ValueError("proposal exceeds 512 KiB")
        proposal_digests[selected_relative] = hashlib.sha256(raw).hexdigest()
        data = json.loads(raw.decode("utf-8"))
        if not isinstance(data, dict) or set(data) != {"schema_version", "claims", "relations"}:
            raise ValueError("proposal must contain exactly schema_version, claims and relations")
        if data["schema_version"] not in AUTHORED_SCHEMA_VERSIONS or not isinstance(data["claims"], list) or not isinstance(data["relations"], list):
            raise ValueError("proposal must use an authored semantic schema_version (1 or 2) with array records")
        if len(data["claims"]) > 500 or len(data["relations"]) > 1000:
            raise ValueError("proposal exceeds authored record limits")
        candidate_raw_by_pack[selected_relative] = data
        version = data["schema_version"]
        claims.extend(read_authored_claim(
            item, source_ref=f"file:{selected_relative}", schema_version=version,
        ) for item in data["claims"])
        relations.extend(read_authored_relation(
            item, source_ref=f"file:{selected_relative}", schema_version=version,
        ) for item in data["relations"])
        if joint:
            pack_records.append({
                "proposal": selected_relative,
                "proposal_sha256": proposal_digests[selected_relative],
                "operation": "UPDATE_EXISTING" if selected_relative in committed else "ADD_NEW",
                "claims_checked": len(data["claims"]),
                "relations_checked": len(data["relations"]),
            })
    evidence: set[str] = set()
    for item in [*claims, *relations]:
        for ref in item.evidence_refs:
            local = _local_evidence_path(ref)
            if local is not None:
                _source(root, tracked, local)
                evidence.add(local)
        if isinstance(item, KnowledgeClaim):
            if PROFILE in item.attributes:
                verify_pins(root, item.attributes[PROFILE], target_ref)
            for owned_path in item.attributes.get("owned_paths", []):
                _source(root, tracked, owned_path)
                evidence.add(owned_path)
        if isinstance(item, KnowledgeClaim) and item.authority_kind in {"policy", "code", "test"}:
            _source(root, tracked, item.authority_ref)
            evidence.add(item.authority_ref)

    # This is a scoped draft preflight, not a prospective commit.
    # Only explicitly selected files and referenced, index-tracked evidence
    # use WORKTREE bytes; all other authored packs use committed HEAD bytes.
    candidate_ids = {item.id for item in claims}
    if len(candidate_ids) != len(claims):
        raise ValueError("duplicate authored claim ids")
    candidate_relation_ids = {item.id for item in relations}
    if len(candidate_relation_ids) != len(relations):
        raise ValueError("duplicate authored relation ids")

    known_ids = set(candidate_ids)
    path_only_ids: set[str] = set()
    external_kinds: dict[str, str] = {}
    external_attributes: dict[str, dict] = {}
    external_claim_origins: dict[str, str] = {}
    external_relation_origins: dict[str, str] = {}
    external_relations: list[tuple[str, int, dict]] = []
    external_rule_refs: list[tuple[str, str, str]] = []
    previous_ids: set[str] = set()

    for name in sorted(tracked):
        match = _ADR_PATH.fullmatch(name)
        if match:
            known_ids.add(f"adr:{match.group(1)}")
        file_id = stable_id("file", name)
        known_ids.add(file_id)
        path_only_ids.add(file_id)
        parts = Path(name).parts
        for depth in range(1, len(parts)):
            directory_id = stable_id("directory", Path(*parts[:depth]).as_posix())
            known_ids.add(directory_id)
            path_only_ids.add(directory_id)

    for name in sorted(committed):
        if not name.startswith(".sensemaking/knowledge/") or not name.endswith(".json"):
            continue
        other = _head_pack(root, target_ref, name)
        if name in selected_names:
            candidate = candidate_raw_by_pack[name]
            old_continuity_ids = {record["id"] for record in other["claims"]
                                  if isinstance(record, dict) and PROFILE in record.get("attributes", {})}
            for record in other["claims"]:
                if record.get("id") in old_continuity_ids and record not in candidate["claims"]:
                    raise ValueError(f"continuity history is append-only; retain {record['id']}")
            for record in other["relations"]:
                if (record.get("subject") in old_continuity_ids or record.get("object") in old_continuity_ids) and record not in candidate["relations"]:
                    raise ValueError(f"continuity relationship history is append-only; retain {record['id']}")
            previous_ids.update(
                record["id"] for record in other["claims"]
                if isinstance(record, dict) and isinstance(record.get("id"), str)
            )
            continue
        for record in other["claims"]:
            if not isinstance(record, dict) or not isinstance(record.get("id"), str):
                continue
            identifier = record["id"]
            known_ids.add(identifier)
            external_claim_origins.setdefault(identifier, name)
            if isinstance(record.get("kind"), str):
                external_kinds[identifier] = record["kind"]
            if isinstance(record.get("attributes"), dict):
                external_attributes[identifier] = record["attributes"]
                if record.get("kind") == "architecture_rule":
                    for key in ("allowed_targets", "forbidden_targets", "applies_to"):
                        values = record["attributes"].get(key, [])
                        if isinstance(values, list):
                            external_rule_refs.extend(
                                (name, identifier, value) for value in values
                                if isinstance(value, str)
                            )
        for record in other["relations"]:
            if not isinstance(record, dict):
                continue
            if isinstance(record.get("id"), str):
                external_relation_origins.setdefault(record["id"], name)
            external_relations.append((name, other["schema_version"], record))

    for item in claims:
        if item.id in external_claim_origins:
            raise ValueError(
                f"duplicate claim id across packs: {item.id} in {item.source_ref.removeprefix('file:')} "
                f"conflicts with committed {external_claim_origins[item.id]}"
            )
    for item in relations:
        if item.id in external_relation_origins:
            raise ValueError(
                f"duplicate relation id across packs: {item.id} in {item.source_ref.removeprefix('file:')} "
                f"conflicts with committed {external_relation_origins[item.id]}"
            )

    # Check incoming relationships whose meaning changes when this pack changes.
    # Do not validate unrelated HEAD packs wholesale: that is knowledge-build's job.
    affected_ids = previous_ids | candidate_ids
    incoming_relations = []
    for name, version, raw in external_relations:
        attrs = raw.get("attributes", {})
        carries = attrs.get("carries") if isinstance(attrs, dict) else None
        if any(value in affected_ids for value in (raw.get("subject"), raw.get("object"), carries)):
            incoming_relations.append(read_authored_relation(
                raw, source_ref=f"file:{name}", schema_version=version,
            ))

    checked_relations = [*relations, *incoming_relations]
    needed = {identifier for rel in checked_relations
              for identifier in (rel.subject, rel.object)}
    needed.update(
        rel.attributes["carries"] for rel in checked_relations
        if rel.predicate == "flows_to" and isinstance(rel.attributes.get("carries"), str)
    )
    for claim in claims:
        if claim.kind == "architecture_rule":
            needed.update(claim.attributes.get("allowed_targets", []) or [])
            needed.update(claim.attributes.get("forbidden_targets", []) or [])

    removed = previous_ids - candidate_ids
    broken_rule_refs = [
        f"{identifier} in {name} references {ref}"
        for name, identifier, ref in external_rule_refs if ref in removed
    ]
    if broken_rule_refs:
        raise ValueError("proposal removes claim referenced by a committed rule: "
                         + "; ".join(broken_rule_refs[:10]))
    missing = needed - known_ids
    if missing:
        raise ValueError(f"unresolved relationship endpoint(s): {', '.join(sorted(missing)[:15])}")

    # Placeholder endpoints are restricted to in-memory validation. They are
    # NEVER indexed, persisted, displayed as factual claims or marked verified.
    # Their identity and kind are checked; their own attributes and rule scope
    # are not, because the owning file is validated where it is read.
    external_ids = frozenset(needed - candidate_ids)
    placeholders = [
        KnowledgeClaim(
            id=identifier, kind=external_kinds.get(identifier, "hypothesis"),
            statement="External endpoint, source not semantically reviewed",
            epistemic_status="hypothetical", authority_kind="hypothesis",
            authority_ref="proposal-validation-only", source_ref="proposal-validation-only",
            evidence_refs=("proposal-validation-only",),
        )
        for identifier in sorted(external_ids)
    ]
    validate_snapshot(KnowledgeSnapshot(
        repository="proposal-validation-only", target_ref=target_ref,
        claims=tuple([*claims, *placeholders]), relations=tuple(checked_relations),
        source_scope=("proposed non-authoritative working records",),
        limits=("Uncommitted proposals and dirty source bytes are not authoritative.",),
    ), existence_only_ids=external_ids)
    # Reuse the exact build-side artifact-contract flow adapter for any flows
    # directly changed by this pack. Unrelated flows remain out of scope.
    flow_claims = [
        KnowledgeClaim(**{**item.__dict__, "attributes": external_attributes.get(item.id, {})})
        for item in placeholders
    ]
    _validate_authored_contract_flows(root, tracked, [*claims, *flow_claims], checked_relations)

    dirty_packs = set(filter(None, _git(
        root, "diff", "--name-only", "-z", target_ref, "--", ".sensemaking/knowledge",
    ).split(chr(0))))
    dirty_packs.update(filter(None, _git(
        root, "ls-files", "--others", "--exclude-standard", "-z", "--", ".sensemaking/knowledge",
    ).split(chr(0))))
    staged_packs = set(filter(None, _git(
        root, "diff", "--cached", "--name-only", "-z", target_ref, "--", ".sensemaking/knowledge",
    ).split(chr(0))))
    # The live overlay is not a transaction. Detect a changed selected draft,
    # tracked-path inventory or baseline before offering a positive receipt.
    for selected_path, selected_relative in selected:
        current, _ = _safe_proposal(root, selected_path, detached=destination is not None)
        raw = current.read_bytes()
        if (len(raw) > _MAX_PROPOSAL_BYTES
                or hashlib.sha256(raw).hexdigest() != proposal_digests[selected_relative]):
            raise ValueError(f"knowledge proposal changed during inspection: {selected_relative}; retry")
    if set(filter(None, _git(root, "ls-files", "-z").split("\0"))) != tracked:
        raise ValueError("Git tracked-path inventory changed during proposal inspection; retry")
    if resolve_workspace_commit(root, "HEAD", literal_objects=True) != target_ref:
        raise ValueError("Git HEAD changed during proposal inspection; retry")
    return {
        "code": ("SEMANTIC_KNOWLEDGE_PROPOSAL_SET_VALID" if joint
                 else "SEMANTIC_KNOWLEDGE_PROPOSAL_VALID"),
        "valid": True,
        **({"proposals": pack_records} if joint else {
            "proposal": source_relative, "proposal_sha256": proposal_digests[relative],
        }),
        **({
            "proposed_destination": relative,
            "destination_state": "ABSENT_AT_INSPECTION",
            "detached_draft": True,
        } if destination is not None else {}),
        "head_sha": target_ref,
        "worktree_clean": worktree_clean,
        "validation_scope": ("explicit_proposed_pack_set_against_HEAD_packs_and_worktree_evidence"
                             if joint else "single_proposed_pack_against_HEAD_packs_and_worktree_evidence"),
        "proposal_bytes_source": "working_file_not_staged_blob",
        "other_packs_source": "committed_HEAD_only",
        "staged_other_packs_ignored": sorted(staged_packs - selected_names),
        "dirty_other_packs_ignored": sorted(dirty_packs - selected_names),
        "affected_incoming_relations_checked": len(incoming_relations),
        "structural_path_endpoints_only": sorted(
            (needed - candidate_ids) & (path_only_ids - set(external_kinds))
        ),
        "build_equivalence_established": False,
        "build_modes_checked": [],
        "claims_checked": len(claims),
        "relations_checked": len(relations),
        "existing_endpoints_checked": len(needed - candidate_ids),
        "local_evidence_paths_checked": sorted(evidence),
        "semantic_truth_established": False,
        "authority_verified": False,
        "action_authorized": False,
        "limits": [
            *([
                "Detached draft bytes are checked as a new pack at the explicit destination; neither file is written, staged, moved or promoted.",
                "The digest identifies the checked draft bytes only; recheck current evidence, HEAD, destination and final pack before review.",
            ] if destination is not None else []),
            ("Explicit selected proposals and index-tracked cited evidence use CURRENT WORKTREE bytes, not staged content."
             if joint else "Selected proposal and index-tracked cited evidence use CURRENT WORKTREE bytes, not staged content."),
            "Other authored knowledge packs use the sampled literal HEAD commit; Git replacement objects and dirty, deleted or untracked other packs are ignored.",
            "Selected proposal digests, tracked-path inventory and HEAD are rechecked before success; this is not an atomic worktree snapshot or a check of all evidence bytes.",
            ("Only relationships referencing the selected pack set are checked across pack boundaries; unrelated pack defects are not assessed."
             if joint else "Only relationships referencing this pack are checked across pack boundaries; unrelated pack defects are not assessed."),
            "File/directory endpoint existence does not show that a chosen structural build indexes those records.",
            "No prospective commit, default/structural/import build configuration or SQLite persistence was validated.",
            "Schema/path checks are not semantic truth, owner intent or behavioral verification.",
            "Full semantic knowledge indexing requires an exact clean committed Git HEAD.",
        ],
    }
