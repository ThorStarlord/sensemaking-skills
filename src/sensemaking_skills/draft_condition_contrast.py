"""Compare nominated authored condition roles without indexing or admitting designs."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .reentry_context import selected_committed_sources
from .semantic_architecture.knowledge import (
    AUTHORED_SCHEMA_VERSIONS, ID_PATTERN, EPISTEMIC_STATES,
    PREDICATES, V2_PREDICATES, read_authored_claim, read_authored_relation,
)


def _unique_object(pairs: list[tuple[str, Any]]) -> dict:
    result: dict = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key in draft")
        result[key] = value
    return result


def _id(value: Any) -> bool:
    return isinstance(value, str) and bool(ID_PATTERN.fullmatch(value))


def _read_pack(document: dict) -> tuple[dict, dict]:
    data = json.loads(document["text"], object_pairs_hook=_unique_object)
    json.dumps(data, allow_nan=False)
    if (not isinstance(data, dict) or set(data) != {"schema_version", "claims", "relations"}
            or type(data["schema_version"]) is not int
            or data["schema_version"] not in AUTHORED_SCHEMA_VERSIONS
            or not isinstance(data["claims"], list) or not 1 <= len(data["claims"]) <= 128
            or not isinstance(data["relations"], list) or len(data["relations"]) > 256):
        raise ValueError("draft requires a bounded authored pack (1..128 claims, 0..256 relations)")
    source = "file:" + document["path"]
    version = data["schema_version"]
    claims, relations = {}, {}
    for item in data["claims"]:
        record = read_authored_claim(item, source_ref=source, schema_version=version)
        if (not _id(record.id) or record.id in claims
                or record.epistemic_status not in EPISTEMIC_STATES
                or not isinstance(record.statement, str) or not record.statement.strip()):
            raise ValueError("invalid or duplicate draft claim")
        claims[record.id] = item
    for item in data["relations"]:
        relation = read_authored_relation(item, source_ref=source, schema_version=version)
        if (not all(_id(value) for value in (relation.id, relation.subject, relation.object))
                or relation.id in relations or relation.predicate not in PREDICATES | V2_PREDICATES
                or relation.epistemic_status not in EPISTEMIC_STATES):
            raise ValueError("invalid or duplicate draft relation")
        relations[relation.id] = item
    return claims, relations


def _role(edge: dict, candidate: str) -> str:
    if edge["subject"] != candidate:
        return "INCOMING_RELATION"
    predicate = edge["predicate"]
    if predicate == "derived_from":
        return "ORIGIN"
    if predicate == "references" and edge.get("attributes", {}).get("conceptual_relation") == "assumes":
        return "EXPLICIT_ASSUMPTION"
    if predicate == "requires_capability":
        return "REQUIRED_CAPABILITY"
    if predicate == "contradicts":
        return "CONTRADICTION"
    return "OTHER_OUTGOING_RELATION"


def contrast_draft_conditions(
    repo: Path, draft_a: str, candidate_a: str, draft_b: str, candidate_b: str,
    conditions: tuple[str, ...],
) -> dict[str, Any]:
    """Inspect two explicit provisional designs at their own literal commits."""
    if ((draft_a, candidate_a) == (draft_b, candidate_b)
            or not all(_id(value) for value in (candidate_a, candidate_b))):
        raise ValueError("nominate two distinct source/candidate operands")
    if (not 1 <= len(conditions) <= 8 or len(set(conditions)) != len(conditions)
            or any(not _id(value) or value in (candidate_a, candidate_b) for value in conditions)):
        raise ValueError("nominate 1..8 distinct condition IDs other than the candidates")
    addresses = tuple(dict.fromkeys((draft_a, draft_b)))
    for address in addresses:
        path = address.partition(":")[2]
        if not path.startswith("artifacts/history/") or not path.endswith(".json"):
            raise ValueError("draft must name COMMIT:artifacts/history/...json")
    capture = selected_committed_sources(repo.resolve(), addresses)
    documents = dict(zip(addresses, capture["documents"], strict=True))
    parsed = {address: _read_pack(document) for address, document in documents.items()}

    def side(address: str, candidate: str) -> dict:
        claims, relations = parsed[address]
        claim = claims.get(candidate)
        if (claim is None or claim["kind"] != "opportunity"
                or claim.get("epistemic_status") != "hypothetical"
                or claim["authority_kind"] != "hypothesis"):
            raise ValueError("candidate must be a hypothetical opportunity in its selected draft")
        rows = {}
        for condition in conditions:
            witnesses = [{"role": _role(edge, candidate), "relation": edge}
                         for _, edge in sorted(relations.items())
                         if {edge["subject"], edge["object"]} == {candidate, condition}]
            rows[condition] = {
                "condition_record": claims.get(condition),
                "endpoint_status": "PRESENT_IN_SELECTED_PACK" if condition in claims else "NOT_IN_SELECTED_PACK",
                "roles": sorted({row["role"] for row in witnesses}),
                "witnesses": witnesses,
            }
        return {"source": {key: value for key, value in documents[address].items() if key != "text"},
                "candidate": claim, "conditions": rows}

    a, b = side(draft_a, candidate_a), side(draft_b, candidate_b)
    rows = []
    for condition in conditions:
        x, y = a["conditions"][condition], b["conditions"][condition]
        left, right = x["condition_record"], y["condition_record"]
        rows.append({
            "condition_id": condition,
            "authored_role_comparison": ("NO_VISIBLE_ROLE_EITHER_SIDE" if not x["roles"] and not y["roles"]
                                         else "SAME_VISIBLE_ROLES" if x["roles"] == y["roles"]
                                         else "DIFFERENT_VISIBLE_ROLES"),
            "endpoint_record_comparison": ("NOT_ASSESSED" if left is None or right is None else
                                           "SAME_AUTHORED_FIELDS" if json.dumps(left, sort_keys=True) == json.dumps(right, sort_keys=True)
                                           else "DIFFERENT_AUTHORED_FIELDS"),
        })
    return {
        "code": "SEMANTIC_DRAFT_CONDITION_CONTRAST", "source_basis": capture["source_basis"],
        "candidate_a": a, "candidate_b": b, "condition_contrast": rows,
        "active_knowledge_admitted": False, "semantic_truth_established": False,
        "selection_performed": False, "action_authorized": False,
        "limits": [
            "Only explicitly nominated committed historical JSON packs, up to 128 KiB total; no working-tree or indexed knowledge reads, patch application or admission.",
            "Parses bounded authored records; does not preflight endpoints, verify evidence, establish standing/currentness or validate the complete knowledge graph.",
            "Compares direct authored links to the nominated IDs within each pack. Only outgoing references with conceptual_relation=assumes count as explicit assumptions; origins and other relations remain distinct. Relation roles describe authored labels, not assessed current or operative standing.",
            "An empty role list means no such authored link in this pack, not independence. Missing endpoint records and equal IDs or fields do not establish common meaning, applicability, feasibility or effect of negating a condition.",
        ],
    }


_MAX_DISCOVERY_PATHS = 32
_MAX_DISCOVERY_BYTES = 256 * 1024


def discover_draft_conditions(
    repo: Path, ref: str, condition: str, *, prefix: str = "",
) -> dict[str, Any]:
    """Find locally authored provisional opportunities linked to a nominated condition."""
    import hashlib
    import re

    from .semantic_architecture.source_access import (
        committed_file_entries, committed_tree_paths, read_committed_blob,
        require_unredirected_git_environment,
    )

    if not _id(condition):
        raise ValueError("condition requires an exact claim ID")
    if not re.fullmatch(r"[0-9a-f]{40}", ref):
        raise ValueError("draft discovery requires a full lowercase commit ID")
    if not re.fullmatch(r"[A-Za-z0-9_.-]{0,100}", prefix):
        raise ValueError("prefix must be a literal draft basename prefix (0..100 characters)")
    root = repo.resolve()
    require_unredirected_git_environment("committed draft discovery")
    paths = sorted(path for path in committed_tree_paths(root, ref)
                   if re.fullmatch(r"artifacts/history/[A-Za-z0-9_.-]+-DRAFT\.json", path)
                   and path.rsplit("/", 1)[1].startswith(prefix))
    if len(paths) > _MAX_DISCOVERY_PATHS:
        raise ValueError(f"draft discovery matched {len(paths)} paths; narrow --prefix to at most "
                         f"{_MAX_DISCOVERY_PATHS} paths")
    entries = committed_file_entries(root, ref, tuple(paths), literal_objects=True)
    inspected = []
    matches = []
    remaining = _MAX_DISCOVERY_BYTES
    for index, path in enumerate(paths):
        entry = entries[path]
        source = {"path": path, "source_ref": ref, "git_blob": entry["git_object"],
                  "mode": entry["mode"]}
        if entry["status"] != "REGULAR_FILE":
            inspected.append({**source, "status": "NOT_REGULAR_FILE"})
            continue
        try:
            raw = read_committed_blob(root, entry["git_object"], max_bytes=remaining)
        except (ValueError, OSError) as exc:
            inspected.append({**source, "status": "SOURCE_UNAVAILABLE_OR_OVER_BUDGET",
                              "reason": str(exc)[:400]})
            # Stop reading after an acquisition failure rather than infer coverage
            # or keep spending an unestablished read budget.
            for later in paths[index + 1:]:
                inspected.append({"path": later, "source_ref": ref,
                                  "git_blob": entries[later]["git_object"],
                                  "mode": entries[later]["mode"], "status": "NOT_READ_AFTER_SOURCE_FAILURE"})
            break
        remaining -= len(raw)
        source.update({"sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw)})
        try:
            claims, relations = _read_pack({**source, "text": raw.decode("utf-8", "strict")})
        except (ValueError, TypeError, KeyError, AttributeError, RecursionError) as exc:
            inspected.append({**source, "status": "INVALID_OR_UNSUPPORTED_PACK", "reason": str(exc)[:400]})
            continue
        inspected.append({**source, "status": "PARSED_AUTHORED_PACK"})
        for candidate, claim in sorted(claims.items()):
            if (candidate == condition or claim["kind"] != "opportunity"
                    or claim.get("epistemic_status") != "hypothetical"
                    or claim["authority_kind"] != "hypothesis"):
                continue
            witnesses = [{"role": _role(edge, candidate), "relation": edge}
                         for _, edge in sorted(relations.items())
                         if {edge["subject"], edge["object"]} == {candidate, condition}]
            if witnesses:
                matches.append({"source": source, "candidate": claim,
                                "condition_record": claims.get(condition),
                                "endpoint_status": ("PRESENT_IN_SELECTED_PACK" if condition in claims
                                                    else "NOT_IN_SELECTED_PACK"),
                                "roles": sorted({row["role"] for row in witnesses}),
                                "witnesses": witnesses})
    parsed_count = sum(row["status"] == "PARSED_AUTHORED_PACK" for row in inspected)
    return {
        "code": "SEMANTIC_DRAFT_CONDITION_DISCOVERY", "source_basis": "LITERAL_COMMITTED_BLOBS",
        "source_ref": ref, "condition_id": condition, "basename_prefix": prefix,
        "scope_status": ("PARTIAL" if parsed_count != len(paths) else
                         "NO_MATCHING_DRAFT_PATHS" if not paths else "ALL_NOMINATED_SCOPE_PACKS_PARSED"),
        "matched_path_count": len(paths), "parsed_pack_count": parsed_count,
        "unassessed_path_count": len(paths) - parsed_count,
        "source_bytes_read": _MAX_DISCOVERY_BYTES - remaining,
        "inspected_paths": inspected, "matches": matches,
        "active_knowledge_admitted": False, "semantic_truth_established": False,
        "selection_performed": False, "action_authorized": False,
        "limits": [
            "Only direct committed artifacts/history/*-DRAFT.json paths with supported literal names and the requested basename prefix; at most 32 paths and 256 KiB of accepted blob bytes. No active index, working-tree content, proposal admission or patch rehearsal.",
            "Matches only direct authored relations between the exact nominated condition ID and a hypothetical opportunity authored in the same parsed pack. No transitive search or cross-pack endpoint resolution. Same IDs in separate packs remain separate source witnesses.",
            "Roles describe authored labels, not applicability or dependence. An unassessed path, empty result or missing condition record does not establish global absence. No novelty, completeness of design alternatives, ranking or feasibility judgment.",
        ],
    }
