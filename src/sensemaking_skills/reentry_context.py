"""Read-only continuity inputs for the existing handoff.

Only explicitly selected receipts, committed pack claims and source documents are opened.
Inventories describe working-tree paths, not a committed snapshot, relevance,
authority or semantic adequacy.
Unselected detached proposals and historical JSON records are path hints only;
neither review nor pending work is inferred. Explicitly nominated historical
JSON is raw original source evidence, not validation or knowledge admission.
The canonical validator owns receipt validity. No implicit history-wide content scan.
"""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path
from typing import Any

import yaml

_MAX_PATHS = 40
_MAX_SELECTED = 5
_MAX_BYTES = 256 * 1024
_MAX_ITEMS = 12
_RECEIPT_NAME = re.compile(r"\d{4}-\d{2}-\d{2}-[a-z0-9][a-z0-9-]{0,63}\.session\.yaml")
_RECEIPT_DIR = ".sensemaking/receipts"
_GOVERNING = (
    ".sensemaking/intent.md", ".sensemaking/invariants.md",
    "artifacts/strategic_repository_analysis.md",
    "artifacts/strategic_reconciliation.md",
    "artifacts/sensemaking_decision.md",
    "artifacts/owner_decision_capsule.md",
    "docs/product-strategy.md", "STATUS.md",
)


def _contained(target: Path, path: Path) -> bool:
    """Exclude symlink aliases and external resolution, including parent paths."""
    try:
        return path.resolve() == path and path.is_relative_to(target) and not path.is_symlink()
    except (OSError, RuntimeError):
        return False


def _paths(
    target: Path, directory: str, suffixes: tuple[str, ...], *,
    include_tail: bool = False,
) -> dict[str, Any]:
    folder = target / directory
    if not _contained(target, folder) or not folder.is_dir():
        return {"paths": [], "total": 0, "truncated": False,
                "directory_status": "ABSENT_OR_NOT_INSPECTABLE"}
    try:
        paths = sorted(
            p.relative_to(target).as_posix()
            for p in folder.iterdir()
            if p.name.endswith(suffixes) and _contained(target, p) and p.is_file()
        )
    except OSError:
        return {"paths": [], "total": 0, "truncated": False,
                "directory_status": "NOT_INSPECTABLE"}
    truncated = len(paths) > _MAX_PATHS
    visible = paths[:_MAX_PATHS]
    if include_tail and truncated:
        # Date-prefixed history names otherwise hide later-named records once
        # the prefix fills. Keep both ends within the original path budget.
        # Filename order is neither update chronology nor semantic relevance.
        prefix_count = _MAX_PATHS // 2
        suffix_count = _MAX_PATHS - prefix_count
        visible = paths[:prefix_count] + paths[-suffix_count:]
    return {
        "paths": visible, "total": len(paths),
        "truncated": truncated, "directory_status": "OBSERVED",
        **({
            "path_selection": "LEXICOGRAPHIC_ENDS" if truncated else "ALL",
            "omitted_count": len(paths) - len(visible),
        } if include_tail else {}),
    }


def continuity_inventory(target: Path) -> dict[str, Any]:
    return {
        "basis": "WORKING_TREE_PATHS_ONLY",
        "knowledge_files": _paths(target, ".sensemaking/knowledge", (".json",)),
        "detached_proposal_files": _paths(target, ".sensemaking/proposals", (".json",)),
        "historical_json_records": _paths(target, "artifacts/history", (".json",)),
        "speculative_record_review_state": "NOT_ASSESSED",
        "receipt_files": _paths(
            target, _RECEIPT_DIR, (".session.yaml", ".query.yaml"), include_tail=True,
        ),
        "strategic_history": _paths(
            target, "artifacts/history", (".md",), include_tail=True,
        ),
        "governing_paths": [
            name for name in _GOVERNING
            if _contained(target, target / name) and (target / name).is_file()
        ],
        "semantic_adequacy_established": False,
        "relevance_established": False,
    }


def _canonical_validation(target: Path, path: Path) -> tuple[str, dict[str, Any]]:
    # Same trusted runtime resolution and canonical router as CLI validate.
    from .campaigns import ArtifactAdmissionService, ArtifactValidatorError

    try:
        root, validator = ArtifactAdmissionService._require_framework_root(None)
        completed = subprocess.run(
            [sys.executable, str(validator), str(path), "--repo-root", str(root),
             "--target-repo", str(target)],
            cwd=root, capture_output=True, text=True, timeout=120, check=False,
        )
        result = json.loads(completed.stdout)
        if not isinstance(result, dict) or not isinstance(result.get("valid"), bool):
            return "VALIDATOR_UNAVAILABLE", {}
        errors = result.get("errors")
        if not isinstance(errors, list):
            return "VALIDATOR_UNAVAILABLE", {}
        if any(isinstance(e, dict) and str(e.get("error_id", "")).endswith(
                ".validator.execution_error") for e in errors):
            return "VALIDATOR_UNAVAILABLE", {}
        if result["valid"]:
            if completed.returncode != 0:
                return "VALIDATOR_UNAVAILABLE", {}
            if result.get("artifact_id") != "sensemaking_session_receipt":
                return "NOT_SESSION_RECEIPT", result
            return "VALID", result
        return "INVALID", result
    except (ArtifactValidatorError, OSError, ValueError, subprocess.SubprocessError):
        return "VALIDATOR_UNAVAILABLE", {}


def _scalar(value: Any) -> Any:
    return value if value is None or isinstance(value, (str, bool, int)) else None


def _project(data: dict[str, Any]) -> dict[str, Any]:
    """Explicit bounded historical fields; omit unknown data and authority."""
    projection = {key: _scalar(data.get(key)) for key in (
        "session_ref", "state", "target_repository", "claim_ceiling",
    )}
    for key, fields in (
        ("source_identity", ("start_ref", "end_ref")),
        ("skill_identity", ("load_mode", "sensemaking_source_ref")),
        ("goal", ("statement", "source", "source_ref")),
        ("stop", ("disposition", "reason")),
        ("next", ("warranted_responsibility",)),
        ("continuity", ("resumes", "campaign_ref")),
    ):
        item = data.get(key) or {}
        projection[key] = {field: _scalar(item.get(field)) for field in fields}
    # Final successor receipts may explicitly name earlier questions they
    # answered. Retain the authored references, not a closure verdict.
    resolves = (data.get("continuity") or {}).get("resolves_questions") or []
    projection["continuity"]["resolves_questions"] = [_scalar(item) for item in resolves[:_MAX_ITEMS]]
    projection["continuity"]["resolves_questions_omitted"] = max(0, len(resolves) - _MAX_ITEMS)
    blocked = (data.get("next") or {}).get("blocked_on") or []
    projection["next"]["blocked_on"] = [_scalar(item) for item in blocked[:_MAX_ITEMS]]
    projection["next"]["blocked_on_omitted"] = max(0, len(blocked) - _MAX_ITEMS)
    for key, fields in (
        ("responsibilities", ("id", "responsibility", "capability", "status", "reason")),
        ("findings", ("id", "statement", "epistemic_status", "disposition")),
        ("open_questions", ("id", "question", "source", "blocking", "durable_ref")),
    ):
        items = data.get(key) or []
        projection[key] = [
            {field: _scalar(item.get(field)) for field in fields}
            for item in items[:_MAX_ITEMS]
        ]
        projection[key + "_omitted"] = max(0, len(items) - _MAX_ITEMS)
    for index, responsibility in enumerate((data.get("responsibilities") or [])[:_MAX_ITEMS]):
        refs = responsibility.get("artifact_refs") or []
        projection["responsibilities"][index]["artifact_refs"] = [
            _scalar(ref) for ref in refs[:_MAX_ITEMS]
        ]
        projection["responsibilities"][index]["artifact_refs_omitted"] = max(0, len(refs) - _MAX_ITEMS)
        # These are authored historical results, not checks performed by handoff.
        validation = responsibility.get("validation") or []
        projection["responsibilities"][index]["validation"] = [
            {field: _scalar(entry.get(field)) for field in ("command", "result")}
            for entry in validation[:_MAX_ITEMS]
        ]
        projection["responsibilities"][index]["validation_omitted"] = max(
            0, len(validation) - _MAX_ITEMS,
        )
    for index, finding in enumerate((data.get("findings") or [])[:_MAX_ITEMS]):
        refs = finding.get("evidence_refs") or []
        projection["findings"][index]["evidence_refs"] = [_scalar(ref) for ref in refs[:_MAX_ITEMS]]
        projection["findings"][index]["evidence_refs_omitted"] = max(0, len(refs) - _MAX_ITEMS)
    return projection


def selected_receipts(target: Path, names: tuple[str, ...]) -> list[dict[str, Any]]:
    if len(names) > _MAX_SELECTED or len(set(names)) != len(names):
        raise ValueError("select at most five distinct session receipts")
    records = []
    for name in names:
        filename = name.removeprefix(_RECEIPT_DIR + "/")
        if name == filename or not _RECEIPT_NAME.fullmatch(filename):
            raise ValueError("resume-from must name .sensemaking/receipts/<session>.session.yaml")
        path = target / _RECEIPT_DIR / filename
        if not _contained(target, path) or not path.is_file():
            raise ValueError(f"selected receipt is not a regular contained file: {name}")
        if path.stat().st_size > _MAX_BYTES:
            raise ValueError(f"selected receipt exceeds bounded handoff size: {name}")
        raw = path.read_bytes()
        if len(raw) > _MAX_BYTES:
            raise ValueError(f"selected receipt exceeds bounded handoff size: {name}")
        digest = hashlib.sha256(raw).hexdigest()
        status, result = _canonical_validation(target, path)
        # Refuse a projection if before/after bytes differ. Not a snapshot guarantee.
        if (not _contained(target, path) or not path.is_file()
                or path.stat().st_size > _MAX_BYTES
                or hashlib.sha256(path.read_bytes()).hexdigest() != digest):
            status, result = "CHANGED_DURING_READ", {}
        errors = result.get("errors", [])
        record: dict[str, Any] = {
            "path": name, "sha256": digest, "validation": status,
            "validation_basis": "CURRENT_TARGET_WORKING_TREE",
            "validator": result.get("validator"),
            "errors": [
                {"error_id": e.get("error_id"), "field": e.get("field")}
                for e in errors[:_MAX_ITEMS] if isinstance(e, dict)
            ],
            "errors_omitted": max(0, len(errors) - _MAX_ITEMS),
            "historical_projection": None,
            "projection_status": "NOT_PROJECTED",
            "relevance_established": False,
            "action_authorized": False,
        }
        if status == "VALID":
            try:
                data = yaml.safe_load(raw.decode("utf-8"))
                if isinstance(data, dict) and data.get("artifact_id") == "sensemaking_session_receipt":
                    record["historical_projection"] = _project(data)
                    record["projection_status"] = "AVAILABLE"
            except (UnicodeError, yaml.YAMLError, TypeError, ValueError, AttributeError):
                pass  # Original remains readable; no projection is claimed.
        records.append(record)
    return records


# Claim-directed continuation is separate from receipt validation and path
# inventory. It is deliberately a literal pack/claim address, not a locator
# or a second semantic index.
_MAX_CLAIM_PACK_BYTES = 512 * 1024
_MAX_CLAIM_BYTES = 32 * 1024
_MAX_SELECTED_RELATIONS = 16
_MAX_SELECTED_RELATION_BYTES = 32 * 1024
_PACK_PATH = re.compile(r"\.sensemaking/knowledge/[a-zA-Z0-9_.-]+\.json\Z")


def selected_committed_claims(
    target: Path, revision: str, addresses: tuple[str, ...], *,
    include_relations: bool = False,
) -> list[dict[str, Any]]:
    """Read explicitly named claims and optional same-pack outgoing links at HEAD.

    Other pack identities, cross-pack relations and source truth are not
    checked. Do not open a worktree file, detached draft or derived cache.
    """
    from .semantic_architecture.knowledge import (
        AUTHORITY_KINDS, CLAIM_KINDS, EPISTEMIC_STATES, ID_PATTERN,
        V2_CLAIM_KINDS, read_authored_claim,
    )
    from .semantic_architecture.source_access import (
        committed_file_entries, read_committed_blob, require_unredirected_git_environment,
    )
    from .semantic_architecture.worktree_context import guarded_git_text

    require_unredirected_git_environment("committed claim continuation")
    if not 1 <= len(addresses) <= _MAX_SELECTED or len(set(addresses)) != len(addresses):
        raise ValueError("select 1..5 distinct committed pack#claim addresses")
    if not re.fullmatch(r"[0-9a-f]{40}", revision):
        raise ValueError("claim continuation requires an exact 40-character Git HEAD")
    if Path(guarded_git_text(target, "rev-parse", "--show-toplevel").strip()).resolve() != target:
        raise ValueError("claim continuation requires the target checkout root")
    parsed = []
    for address in addresses:
        path, sep, identifier = address.partition("#")
        if (not sep or not _PACK_PATH.fullmatch(path)
                or not ID_PATTERN.fullmatch(identifier)):
            raise ValueError("resume-claim must name .sensemaking/knowledge/PACK.json#CLAIM_ID")
        parsed.append((path, identifier))

    entries = committed_file_entries(
        target, revision, tuple(dict.fromkeys(path for path, _ in parsed)), literal_objects=True,
    )
    packs: dict[str, tuple[str, str | None, str | None, dict | None]] = {}
    result = []
    for path, identifier in parsed:
        if path not in packs:
            entry = entries[path]
            status = entry["status"]
            oid = digest = None
            data = None
            if status == "REGULAR_FILE":
                oid = entry["git_object"]
                if oid is None:
                    raise ValueError("cannot establish committed pack blob identity")
                size = int(guarded_git_text(target, "--no-replace-objects", "cat-file", "-s", oid).strip())
                if size > _MAX_CLAIM_PACK_BYTES:
                    status = "PACK_EXCEEDS_BOUND"
                else:
                    try:
                        raw = read_committed_blob(target, oid, max_bytes=_MAX_CLAIM_PACK_BYTES)
                        digest = hashlib.sha256(raw).hexdigest()
                        data = json.loads(raw.decode("utf-8", "strict"))
                        if (not isinstance(data, dict)
                                or set(data) != {"schema_version", "claims", "relations"}
                                or type(data["schema_version"]) is not int
                                or data["schema_version"] not in (1, 2)
                                or not isinstance(data["claims"], list)
                                or not isinstance(data["relations"], list)):
                            raise ValueError("invalid committed pack container")
                    except (ValueError, UnicodeError, TypeError, RecursionError):
                        status = "PACK_NOT_INSPECTABLE"
                        data = None
            packs[path] = status, oid, digest, data

        status, oid, digest, data = packs[path]
        record: dict[str, Any] = {
            "path": path, "claim_id": identifier, "target_ref": revision,
            "git_blob": oid, "sha256": digest,
            "source_basis": "EXACT_COMMITTED_PACK",
            "status": "NOT_ASSESSED", "reason": status,
            "claim": None, "relevance_established": False,
            "semantic_truth_established": False, "action_authorized": False,
        }
        if data is not None:
            matches = [c for c in data["claims"]
                       if isinstance(c, dict) and c.get("id") == identifier]
            if len(matches) != 1:
                record["reason"] = "CLAIM_NOT_FOUND" if not matches else "AMBIGUOUS_IN_PACK"
            else:
                try:
                    claim = matches[0]
                    parsed_claim = read_authored_claim(
                        claim, source_ref="file:" + path,
                        schema_version=data["schema_version"],
                    )
                    if (parsed_claim.kind not in CLAIM_KINDS | V2_CLAIM_KINDS
                            or parsed_claim.epistemic_status not in EPISTEMIC_STATES
                            or parsed_claim.authority_kind not in AUTHORITY_KINDS
                            or not isinstance(parsed_claim.statement, str)
                            or not parsed_claim.statement.strip()
                            or not isinstance(parsed_claim.authority_ref, str)
                            or not parsed_claim.authority_ref.strip()):
                        raise ValueError("invalid selected authored claim fields")
                    if len(json.dumps(claim, ensure_ascii=True, allow_nan=False).encode("utf-8")) > _MAX_CLAIM_BYTES:
                        record["reason"] = "CLAIM_EXCEEDS_BOUND"
                    else:
                        record.update(status="PROJECTED", reason=None, claim=claim)
                except (ValueError, TypeError, KeyError, RecursionError):
                    record["reason"] = "CLAIM_NOT_INSPECTABLE"
        result.append(record)
    if include_relations:
        for row in result:
            peers = [other for other in result if other["path"] == row["path"] and other is not row]
            if peers:
                row["selected_outgoing_relations"] = _selected_outgoing_relations(
                    row, peers, packs[row["path"]][3],
                )
    return result


def _selected_outgoing_relations(row: dict[str, Any], peers: list[dict[str, Any]],
                                 data: dict | None) -> dict[str, Any]:
    """Project bounded authored rows between explicitly selected distinct claims.

    This is a literal local reading, not cross-pack admission or a graph query.
    """
    from .semantic_architecture.knowledge import (
        EPISTEMIC_STATES, ID_PATTERN, PREDICATES, V2_PREDICATES, read_authored_relation,
    )

    nominated = {peer["claim_id"] for peer in peers}
    unavailable = sorted(peer["claim_id"] for peer in peers if peer["status"] != "PROJECTED")
    view: dict[str, Any] = {
        "scope": "OUTGOING_TO_DISTINCT_NOMINATED_SAME_PACK_CLAIMS",
        "peer_claim_ids": sorted(nominated), "unavailable_peer_ids": unavailable,
        "status": "NOT_ASSESSED", "relations": [], "matching_row_count": None,
        "omitted_count": None, "cross_pack_coverage_established": False,
        "semantic_truth_established": False, "action_authorized": False,
    }
    if data is None or row["status"] != "PROJECTED":
        return view
    ids = Counter(edge["id"] for edge in data["relations"]
                  if isinstance(edge, dict) and isinstance(edge.get("id"), str))
    remaining = _MAX_SELECTED_RELATION_BYTES
    matches = 0
    for edge in data["relations"]:
        if (not isinstance(edge, dict) or edge.get("subject") != row["claim_id"]
                or not isinstance(edge.get("object"), str) or edge["object"] not in nominated):
            continue
        matches += 1
        if edge["object"] in unavailable or len(view["relations"]) >= _MAX_SELECTED_RELATIONS:
            continue
        try:
            relation = read_authored_relation(edge, source_ref="file:" + row["path"],
                                              schema_version=data["schema_version"])
            if (not isinstance(relation.id, str) or not ID_PATTERN.fullmatch(relation.id)
                    or ids[relation.id] != 1 or relation.predicate not in PREDICATES | V2_PREDICATES
                    or relation.epistemic_status not in EPISTEMIC_STATES
                    or not relation.evidence_refs or any(not ref.strip() for ref in relation.evidence_refs)):
                continue
            size = len(json.dumps(edge, ensure_ascii=True, allow_nan=False).encode("utf-8"))
        except (ValueError, TypeError, KeyError, RecursionError):
            continue
        if size > remaining:
            continue
        remaining -= size
        view["relations"].append(edge)
    omitted = matches - len(view["relations"])
    view.update(status="PARTIAL" if unavailable or omitted else "PROJECTED",
                matching_row_count=matches, omitted_count=omitted)
    return view

# Original document transport is distinct from reviewed claims and receipts.
_MAX_SOURCE_DOCUMENT_BYTES = 128 * 1024


def selected_committed_sources(target: Path, addresses: tuple[str, ...]) -> dict[str, Any]:
    """Capture nominated original Markdown or historical JSON at literal commits.

    No working-tree source, checkout conversion, automatic retrieval, semantic
    validation or authority. Refuse an incomplete requested capture.
    """
    from .semantic_architecture.source_access import (
        committed_file_entries, read_committed_blob, require_unredirected_git_environment,
    )
    from .semantic_architecture.worktree_context import guarded_git_text

    require_unredirected_git_environment("committed source continuation")
    if not 1 <= len(addresses) <= _MAX_SELECTED or len(set(addresses)) != len(addresses):
        raise ValueError("select 1..5 distinct committed source COMMIT:PATH addresses")
    if Path(guarded_git_text(target, "rev-parse", "--show-toplevel").strip()).resolve() != target:
        raise ValueError("source continuation requires the target checkout root")

    nominations: list[tuple[str, str]] = []
    for address in addresses:
        revision, sep, path = address.partition(":")
        # Historical JSON is original authored material, not a selected or
        # admitted knowledge record. Do not parse or infer standing from it.
        supported_path = path.endswith(".md") or (
            path.startswith("artifacts/history/") and path.endswith(".json")
        )
        if (not sep or not re.fullmatch(r"[0-9a-f]{40}", revision)
                or not supported_path or len(path) > 240
                or any(part in (".", "..") or not re.fullmatch(r"[A-Za-z0-9_.-]+", part)
                       for part in path.split("/"))):
            raise ValueError("resume-source must name a full lowercase commit ID and literal relative Markdown path or artifacts/history JSON path")
        nominations.append((revision, path))

    documents: list[dict[str, Any]] = []
    remaining = _MAX_SOURCE_DOCUMENT_BYTES
    for revision, path in nominations:
        entry = committed_file_entries(target, revision, (path,), literal_objects=True)[path]
        if entry["status"] != "REGULAR_FILE" or not entry["git_object"]:
            raise ValueError(f"selected source is not a regular committed file: {revision}:{path}")
        try:
            raw = read_committed_blob(target, entry["git_object"], max_bytes=remaining)
            if b"\0" in raw:
                raise ValueError("selected source contains NUL")
            source_text = raw.decode("utf-8", "strict")
        except (ValueError, UnicodeError) as exc:
            raise ValueError(f"cannot capture selected source {revision}:{path}: {exc}") from exc
        remaining -= len(raw)
        documents.append({
            "path": path, "source_ref": revision, "git_blob": entry["git_object"],
            "mode": entry["mode"], "sha256": hashlib.sha256(raw).hexdigest(),
            "bytes": len(raw), "text": source_text,
        })
    return {
        "status": "CAPTURED_SELECTED_COMMITTED_SOURCE",
        "documents": documents, "total_bytes": _MAX_SOURCE_DOCUMENT_BYTES - remaining,
        "byte_limit": _MAX_SOURCE_DOCUMENT_BYTES,
        "source_basis": "LITERAL_COMMITTED_BLOBS",
        "relevance_established": False, "semantic_truth_established": False,
        "action_authorized": False,
        "limits": [
            "Only explicitly nominated regular committed Markdown or artifacts/history JSON blobs are included; no working-tree bytes, checkout conversion, ancestry/currentness or dependency closure.",
            "Captured text is original evidence, not a governing instruction or a verified claim. A historical source can be wrong, incomplete or superseded.",
            "Historical JSON is unparsed source text, not validated JSON, selected knowledge, or knowledge admission.",
            "Read relevant omitted and current sources before relying on a decision. Keep the output local unless the selected content is authorized for sharing.",
        ],
    }
