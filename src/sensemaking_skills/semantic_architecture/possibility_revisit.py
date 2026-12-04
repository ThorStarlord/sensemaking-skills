"""Evaluate authored possibility revisit conditions during a committed review.

A ``revisit_when`` value may embed explicit references:

- ``file:path/to/file``
- ``claim:kind:identifier``
- ``symbol:path/to/file.py#name``

This module evaluates only those explicit references. It does not interpret the
surrounding prose, infer semantic consequence, rank possibilities, revive a
candidate or authorize work. A fired reference is a reconsideration prompt.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Iterable

from .source_relationships import build_committed_definition_comparison
from .worktree_context import guarded_git_text

_MAX_REFS = 8
_MAX_LIMIT = 50
_REF = re.compile(r"(?<![A-Za-z0-9_])(?P<kind>claim|file|symbol):(?P<value>[^\s,;)\]\}]+)")
_CLAIM = re.compile(r"[a-z][a-z0-9_-]*:[A-Za-z0-9._-]+\Z")
_SYMBOL = re.compile(r"[A-Za-z_][A-Za-z0-9_]*\Z")
_LINE_SUFFIX = re.compile(r":line:\d+\Z")
_LIMITS = (
    "Only explicit file:, claim: and symbol: references inside revisit_when are evaluated; surrounding prose is NOT INTERPRETED.",
    "A fired reference is a reconsideration prompt, not evidence that the possibility is stale, invalid or selected again.",
    "Claim comparison is a normalized record diff at the two revisions plus authority/evidence path changes; it does not establish semantic consequence.",
    "Symbol comparison uses the existing source-level behavior surface on literal committed Git blob bytes, not checkout-filtered source, runtime behavior, test evidence or semantic equivalence.",
    "A named definition comparison requires one visible definition on each side with complete reported behavior fields, in UTF-8 regular blobs of at most 512 KiB each. Wider file, caller and guard inventories are NOT_REQUESTED, not assessed as complete.",
    "An unchanged named definition does not assess changes to helpers, imports, bindings or other dependencies. Unchanged file paths skip symbol inspection.",
    "Claim and symbol comparison read committed BASE/TARGET knowledge and source; uncommitted knowledge changes are NOT ASSESSED.",
    "Conditions with no structured reference, missing claims, unsupported symbol paths or unavailable comparisons remain NOT_ASSESSED.",
    "This surface does not rank possibilities, revive candidates, update records or authorize work.",
)


def structured_coverage_status(*, structured_incomplete: bool) -> str:
    """Structured-reference coverage only. Prose never affects this label."""
    return "PARTIAL" if structured_incomplete else "COMPLETE_FOR_STRUCTURED_REFS"


def condition_coverage_status(*, structured_incomplete: bool, uninterpreted_text: bool) -> str:
    """Whole-condition disclosure: structured gaps first, then prose that was never read."""
    if structured_incomplete:
        return "STRUCTURED_REFERENCES_INCOMPLETE"
    if uninterpreted_text:
        return "UNINTERPRETED_TEXT_REMAINS"
    return "COMPLETE"


def _normalized_path(value: str) -> str | None:
    value = _LINE_SUFFIX.sub("", value).rstrip(".")
    value = value.removeprefix("./")
    if (
        not value
        or value.startswith(("/", "\\", "-"))
        or ":" in value
        or "\\" in value
    ):
        return None
    parts = value.split("/")
    if any(part in ("", ".", "..") for part in parts):
        return None
    return value


def parse_revisit_condition(condition: str) -> dict[str, Any]:
    """Return explicit references and the surrounding text for one condition."""

    refs: list[dict[str, str]] = []
    seen: set[tuple[str, str]] = set()
    unparsed: list[str] = []
    over_limit: list[str] = []
    for match in _REF.finditer(condition):
        kind = match.group("kind")
        raw = match.group("value").rstrip(".")
        value: str | None = None
        if kind == "file":
            # A '#' belongs to a symbol reference. Accepting it as a path would
            # compare a non-existent path and report a false NO_MATCH.
            value = None if "#" in raw else _normalized_path(raw)
        elif kind == "claim":
            value = raw if _CLAIM.fullmatch(raw) else None
        elif kind == "symbol":
            path, separator, name = raw.partition("#")
            if separator and _SYMBOL.fullmatch(name):
                normalized = _normalized_path(path)
                if normalized is not None and normalized.endswith(".py"):
                    value = f"{normalized}#{name}"
        if value is None:
            unparsed.append(match.group(0))
            continue
        key = (kind, value)
        if key in seen:
            continue
        seen.add(key)
        if len(refs) < _MAX_REFS:
            refs.append({"kind": kind, "value": value, "raw": match.group(0)})
        else:
            # A valid reference beyond the cap is not assessed, so it stays in unparsed_refs
            # for consumers. It is also reported separately as over_limit, which is truncation,
            # not a malformed token.
            over_limit.append(match.group(0))
            unparsed.append(match.group(0))
    stripped = _REF.sub("", condition).strip()
    return {
        "refs": refs,
        "unparsed_refs": unparsed,
        "over_limit_refs": over_limit,
        "unstructured_text": stripped or None,
        "truncated": bool(over_limit),
    }


def _claims_at_commit(
    root: Path, sha: str, *,
    pack_cache: dict[tuple[str, str], Any] | None = None,
) -> dict[str, dict[str, Any]]:
    entries = guarded_git_text(
        root, "ls-tree", "-r", "-z", sha, "--", ".sensemaking/knowledge"
    ).split("\x00")
    claims: dict[str, dict[str, Any]] = {}
    for entry in filter(None, entries):
        metadata, separator, name = entry.partition("\t")
        if not separator:
            raise ValueError(f"invalid committed knowledge tree entry at {sha}")
        if not name.endswith(".json"):
            continue
        # Reuse only an exact regular-file blob at the same literal path in
        # this comparison. Unusual tree entries keep the original read path.
        # Neither a changed-path list nor a matching claim ID proves identity.
        key = (name, metadata)
        reusable = pack_cache is not None and re.fullmatch(
            r"100(?:644|755) blob (?:[0-9a-f]{40}|[0-9a-f]{64})", metadata,
        ) is not None
        if reusable and pack_cache is not None and key in pack_cache:
            records = pack_cache[key]
        else:
            raw = guarded_git_text(root, "show", f"{sha}:{name}")
            try:
                data = json.loads(raw)
            except json.JSONDecodeError as exc:
                raise ValueError(f"knowledge file is not valid JSON at {sha}: {name}") from exc
            if not isinstance(data, dict):
                # A non-object root would otherwise enumerate as zero claims, which a
                # review could read as a complete empty opportunity set.
                raise ValueError(f"knowledge file root is not an object at {sha}: {name}")
            records = data.get("claims", [])
            if not isinstance(records, list):
                raise ValueError(f"knowledge file claims is not a list at {sha}: {name}")
            if reusable and pack_cache is not None:
                pack_cache[key] = records
        # Always reconstruct and check the full claim inventory per revision.
        # The cached decoded records are read-only operands, never admissions.
        for record in records:
            if not isinstance(record, dict):
                # A non-object record would raise an unrelated AttributeError mid-enumeration.
                raise ValueError(f"knowledge claim record is not an object at {sha}: {name}")
            attributes = record.get("attributes")
            if attributes is not None and not isinstance(attributes, dict):
                raise ValueError(f"knowledge claim attributes is not an object at {sha}: {name}")
            identifier = record.get("id")
            if not isinstance(identifier, str) or not identifier:
                raise ValueError(f"knowledge file has an invalid claim id at {sha}: {name}")
            if identifier in claims:
                raise ValueError(f"duplicate authored claim id at {sha}: {identifier}")
            claims[identifier] = record
    return claims


def _claim_file_refs(claim: dict[str, Any]) -> set[str]:
    refs: set[str] = set()
    authority = claim.get("authority_ref")
    if isinstance(authority, str) and not authority.startswith(("http:", "https:")):
        path = _normalized_path(authority)
        if path is not None:
            refs.add(path)
    for item in claim.get("evidence_refs", []) or []:
        if isinstance(item, str) and item.startswith("file:"):
            path = _normalized_path(item[5:])
            if path is not None:
                refs.add(path)
    return refs


def _normalized_claim(claim: dict[str, Any] | None) -> str | None:
    if claim is None:
        return None
    return json.dumps(claim, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def _evaluate_ref(
    ref: dict[str, str], *, root: Path, base_sha: str, target_sha: str,
    changed_paths: frozenset[str], base_claims: dict[str, dict[str, Any]],
    target_claims: dict[str, dict[str, Any]], symbol_cache: dict[tuple[str, str], dict[str, Any]],
    explicit_paths: frozenset[str] | None = None,
    unavailable_paths: frozenset[str] = frozenset(),
    working_changed_paths: frozenset[str] = frozenset(),
) -> dict[str, Any]:
    kind = ref["kind"]
    value = ref["value"]
    result: dict[str, Any] = {
        "kind": kind,
        "value": value,
        "status": "NOT_ASSESSED",
        "reason": None,
        "evidence_refs": [],
        "detail": None,
    }
    if explicit_paths is not None:
        # A path-scoped diff cannot establish whole-claim changes. Do not read
        # TARGET packs or infer absence from unrelated, uninspected paths.
        if kind == "claim":
            result["reason"] = "CLAIM_COMPARISON_OUT_OF_SCOPE"
            result["evidence_refs"] = [f"claim:{value}"]
            return result
        path = value.split("#", 1)[0] if kind == "symbol" else value
        if path not in explicit_paths or path in unavailable_paths:
            result["reason"] = (
                "REFERENCE_OUT_OF_SCOPE" if path not in explicit_paths
                else "REFERENCE_PATH_UNAVAILABLE"
            )
            result["evidence_refs"] = [f"{kind}:{value}"]
            return result
    if kind == "file":
        path = _normalized_path(value.removeprefix("file:"))
        if path is None:
            result["reason"] = "INVALID_FILE_REF"
            return result
        result["evidence_refs"] = [f"file:{path}"]
        if path in changed_paths:
            result["status"] = "FIRED"
            result["reason"] = "CHANGED_PATH"
        else:
            result["status"] = "NO_MATCH"
            result["reason"] = "PATH_UNCHANGED"
        return result
    if kind == "claim":
        value = value.removeprefix("claim:")
        base = base_claims.get(value)
        target = target_claims.get(value)
        result["value"] = value
        result["evidence_refs"] = [f"claim:{value}"]
        if base is None and target is None:
            result["reason"] = "CLAIM_MISSING"
            return result
        if _normalized_claim(base) != _normalized_claim(target):
            result["status"] = "FIRED"
            result["reason"] = "CLAIM_CHANGED"
            return result
        files = _claim_file_refs(base or {}) | _claim_file_refs(target or {})
        matched = sorted(files & changed_paths)
        if matched:
            result["status"] = "FIRED"
            result["reason"] = "CLAIM_EVIDENCE_CHANGED"
            result["evidence_refs"] = [f"file:{path}" for path in matched[:8]]
            return result
        result["status"] = "NO_MATCH"
        result["reason"] = "CLAIM_UNCHANGED"
        return result
    if kind == "symbol":
        path, _, name = value.removeprefix("symbol:").partition("#")
        if not path.endswith(".py") or not _SYMBOL.fullmatch(name):
            result["reason"] = "UNSUPPORTED_SYMBOL_REF"
            return result
        result["evidence_refs"] = [f"file:{path}", f"symbol:{path}#{name}"]
        if path not in changed_paths:
            result["status"] = "NO_MATCH"
            result["reason"] = "PATH_UNCHANGED"
            return result
        key = (path, name)
        if key not in symbol_cache:
            try:
                symbol_cache[key] = build_committed_definition_comparison(
                    root, base_sha, target_sha, path, limit=25, symbol=name,
                )
            except (ValueError, OSError, UnicodeError) as exc:
                symbol_cache[key] = {"_error": str(exc)}
        comparison = symbol_cache[key]
        if "_error" in comparison:
            result["reason"] = "COMPARISON_UNAVAILABLE"
            result["detail"] = str(comparison["_error"])[:300]
            return result
        behavior = comparison.get("symbol_behavior_comparison") or {}
        if behavior.get("presence") != "BOTH":
            result["reason"] = "SYMBOL_NOT_VISIBLE_BOTH"
            return result
        behavior_status = behavior.get("comparison_status")
        if behavior_status not in {"COMPLETE_FOR_REPORTED_BEHAVIOR", "PARTIAL"}:
            result["reason"] = "COMPARISON_PARTIAL"
            result["detail"] = behavior_status
            return result
        # Qualify the selected definition only. Wider context is deliberately
        # not acquired; a truncated local behavior surface is still insufficient.
        definitions = []
        for side_name in ("base", "target"):
            side = comparison.get(side_name) or {}
            if (side.get("status") != "REGULAR_FILE"
                    or side.get("definitions_total") != 1):
                result["reason"] = "COMPARISON_PARTIAL"
                return result
            surface = behavior.get(side_name)
            if (not isinstance(surface, dict)
                    or surface != side.get("behavior")
                    or surface.get("truncated") is not False):
                result["reason"] = "COMPARISON_TRUNCATED"
                return result
            digest = surface.get("source_sha256")
            if not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest):
                result["reason"] = "COMPARISON_PARTIAL"
                return result
            definitions.append(digest)
        changed_fields = behavior.get("changed_fields")
        source_changed = behavior.get("source_changed")
        if (not isinstance(changed_fields, list)
                or not all(isinstance(field, str) for field in changed_fields)
                or not isinstance(source_changed, bool)
                or source_changed != (definitions[0] != definitions[1])):
            result["reason"] = "COMPARISON_PARTIAL"
            return result
        result["detail"] = {
            "comparison_scope": "UNIQUE_REPORTED_DEFINITION",
            "changed_fields": changed_fields,
            "source_changed": source_changed,
            "base_source_sha256": definitions[0],
            "target_source_sha256": definitions[1],
            "symbol_context_comparison_status": behavior_status,
            "source_basis": comparison["source_basis"],
            "base_git_object": comparison["base"]["git_object"],
            "target_git_object": comparison["target"]["git_object"],
            "wider_context_status": "NOT_REQUESTED",
            "wider_context_truncated": None,
        }
        if changed_fields or source_changed:
            result["status"] = "FIRED"
            result["reason"] = "SYMBOL_BEHAVIOR_CHANGED"
            return result
        if path in working_changed_paths:
            result["reason"] = "WORKTREE_SYMBOL_UNASSESSED"
            return result
        result["status"] = "NO_MATCH"
        result["reason"] = "SYMBOL_UNCHANGED"
        return result
    result["reason"] = "UNSUPPORTED_REF"
    return result


def build_candidate_reconsiderations(
    root: Path, base_sha: str, target_sha: str, changed_paths: Iterable[str],
    *, limit: int = 25, explicit_paths: frozenset[str] | None = None,
    unavailable_paths: frozenset[str] = frozenset(),
    working_changed_paths: frozenset[str] = frozenset(),
) -> dict[str, Any]:
    """Evaluate structured revisit conditions for authored opportunities."""

    if not 1 <= limit <= 100:
        raise ValueError("candidate reconsideration limit must be 1..100")
    effective_limit = min(limit, _MAX_LIMIT)
    changed = frozenset(
        path for path in (_normalized_path(str(item)) for item in changed_paths)
        if path is not None
    )
    if base_sha == target_sha or explicit_paths is not None:
        base_claims = target_claims = _claims_at_commit(root, base_sha)
    else:
        # A comparison-local cache avoids repeat Git reads and JSON decoding
        # of immutable shared pack operands, without sharing revision indexes.
        pack_cache: dict[tuple[str, str], Any] = {}
        base_claims = _claims_at_commit(root, base_sha, pack_cache=pack_cache)
        target_claims = _claims_at_commit(root, target_sha, pack_cache=pack_cache)
    symbol_cache: dict[tuple[str, str], dict[str, Any]] = {}
    evaluations: list[dict[str, Any]] = []
    unconditioned = 0
    for claim_id in sorted(base_claims):
        claim = base_claims[claim_id]
        if claim.get("kind") != "opportunity":
            continue
        attributes = claim.get("attributes") or {}
        condition = attributes.get("revisit_when")
        if not isinstance(condition, str) or not condition.strip():
            unconditioned += 1
            continue
        parsed = parse_revisit_condition(condition)
        refs = [
            _evaluate_ref(
                ref, root=root, base_sha=base_sha, target_sha=target_sha,
                changed_paths=changed, base_claims=base_claims,
                target_claims=target_claims, symbol_cache=symbol_cache,
                explicit_paths=explicit_paths, unavailable_paths=unavailable_paths,
                working_changed_paths=working_changed_paths,
            )
            for ref in parsed["refs"]
        ]
        fired = [ref for ref in refs if ref["status"] == "FIRED"]
        not_assessed = [ref for ref in refs if ref["status"] == "NOT_ASSESSED"]
        if fired:
            assessment = "FIRED"
        elif not_assessed or not refs or parsed["unparsed_refs"]:
            assessment = "NOT_ASSESSED"
        else:
            assessment = "NO_MATCH"
        # Structured coverage is independent of prose and of whether a reference fired.
        structured_incomplete = bool(not_assessed or not refs or parsed["unparsed_refs"])
        realization = ((attributes.get("dimensions") or {}).get("realization") or {}).get("value")
        evaluations.append({
            "claim_id": claim_id,
            "statement": str(claim.get("statement", ""))[:500],
            "epistemic_status": claim.get("epistemic_status"),
            "realization": realization,
            "value_hypothesis": attributes.get("value_hypothesis"),
            "revisit_when": condition,
            "structured_refs": refs,
            "unstructured_text": parsed["unstructured_text"],
            "unparsed_refs": parsed["unparsed_refs"],
            "over_limit_refs": parsed["over_limit_refs"],
            "assessment": assessment,
            "coverage_status": structured_coverage_status(structured_incomplete=structured_incomplete),
            "condition_coverage": condition_coverage_status(
                structured_incomplete=structured_incomplete,
                uninterpreted_text=parsed["unstructured_text"] is not None,
            ),
            "reasons": sorted({
                *(ref["reason"] for ref in refs if ref.get("reason")),
                *(["UNPARSED_REFERENCE"] if [
                    token for token in parsed["unparsed_refs"]
                    if token not in parsed["over_limit_refs"]
                ] else []),
                *(["REFERENCE_LIMIT_EXCEEDED"] if parsed["over_limit_refs"] else []),
            }),
            "consumer_note": (
                "A fired reference is a reconsideration prompt; inspect the changed "
                "evidence and the authored condition before updating the possibility."
            ),
            "truncated": parsed["truncated"],
        })
    order = {"FIRED": 0, "NO_MATCH": 1, "NOT_ASSESSED": 2}
    evaluations.sort(key=lambda item: (order[item["assessment"]], item["claim_id"]))
    returned = evaluations[:effective_limit]
    omitted = evaluations[effective_limit:]
    counts = {
        "opportunities_total": sum(1 for claim in base_claims.values() if claim.get("kind") == "opportunity"),
        "with_condition": len(evaluations),
        "unconditioned": unconditioned,
        "fired": sum(1 for item in evaluations if item["assessment"] == "FIRED"),
        "no_match": sum(1 for item in evaluations if item["assessment"] == "NO_MATCH"),
        "not_assessed": sum(1 for item in evaluations if item["assessment"] == "NOT_ASSESSED"),
        "conditions_with_unassessed_refs": sum(
            1 for item in evaluations
            if item["unparsed_refs"] or any(
                ref["status"] == "NOT_ASSESSED" for ref in item["structured_refs"]
            )
        ),
        "returned": len(returned),
        "omitted": len(omitted),
        "omitted_fired": sum(1 for item in omitted if item["assessment"] == "FIRED"),
        "structured_incomplete": sum(1 for item in evaluations if item["coverage_status"] == "PARTIAL"),
        "with_uninterpreted_text": sum(1 for item in evaluations if item["unstructured_text"] is not None),
    }
    truncated = bool(omitted) or any(item["truncated"] for item in returned)
    structured_incomplete_total = truncated or counts["structured_incomplete"] > 0
    return {
        "scope": "all authored opportunity claims with a revisit_when at BASE",
        "reference_scope": ("explicit_paths_only" if explicit_paths is not None else "whole_change"),
        "change_paths_total": len(changed),
        "candidates": returned,
        "counts": counts,
        "selection_order": ["FIRED", "NO_MATCH", "NOT_ASSESSED"],
        "coverage_status": structured_coverage_status(structured_incomplete=structured_incomplete_total),
        "condition_coverage": condition_coverage_status(
            structured_incomplete=structured_incomplete_total,
            uninterpreted_text=counts["with_uninterpreted_text"] > 0,
        ),
        "semantic_satisfaction": "NOT_ASSESSED",
        "reconsideration_established": False,
        "semantic_truth_established": False,
        "truncated": truncated,
        "explicit_limits": [*list(_LIMITS),
            "coverage_status is structured-reference coverage. Prose never makes it PARTIAL; condition_coverage discloses uninterpreted text separately.",
            "Explicit path review leaves excluded/unavailable file and symbol refs and whole-claim comparison NOT_ASSESSED.",
            "An unchanged committed symbol with working-tree changes remains NOT_ASSESSED; committed FIRED results do not assess working bytes.",
        ],
    }
