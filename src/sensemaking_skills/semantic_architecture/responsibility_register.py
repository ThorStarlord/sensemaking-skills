"""Living Developmental Responsibility Register: typed validation and projections.

Tracks consequential developmental commitments (e.g. GDA-001 through GDA-015)
separately from speculative possibilities, with append-only lifecycle transitions
and deterministic Markdown projections. Mechanical validation never infers
semantic fulfillment, authority, or owner ratification.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

SCHEMA_VERSION = 1
ID_RE = re.compile(r"^[A-Z][A-Z0-9-]{1,30}$")
TRANSITION_ID_RE = re.compile(r"^[A-Z0-9][A-Z0-9_-]{2,40}$")

PRIORITIES = ("P0", "P1", "P2")
LIFECYCLE_STATES = frozenset({
    "proposed",
    "authorized",
    "in_progress",
    "exercised",
    "evaluated",
    "fulfilled",
    "deferred",
    "blocked",
    "reopened",
    "superseded",
    "transformed",
    "retired",
    "rejected",
})

REQUIRED_RESPONSIBILITY_FIELDS = frozenset({
    "id",
    "title",
    "parent_program",
    "origin_authority",
    "intended_accomplishment",
    "rationale",
    "priority",
    "lifecycle_state",
    "dependencies",
    "realization_strategy",
    "fulfillment_criteria",
    "evidence_and_limits",
    "reconsideration_conditions",
    "related_responsibilities",
    "transition_refs",
})

REQUIRED_TRANSITION_FIELDS = frozenset({
    "id",
    "responsibility_id",
    "prior_state",
    "resulting_state",
    "reason",
    "evidence",
    "authority",
    "successor_links",
})


def _nonempty_str(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _str_list(value: Any) -> bool:
    return isinstance(value, list) and all(_nonempty_str(item) for item in value)


def _escape_md(value: str) -> str:
    value = value.replace("\r", r"\r").replace("\n", " ")
    return re.sub(r"([\\`*_{}\[\]<>#|!~&])", r"\\\1", value)


def validate_register(data: Any) -> dict[str, Any]:
    """Fail-closed structural and lifecycle-chain validation of a register."""
    if not isinstance(data, dict):
        raise ValueError("responsibility register must be a JSON object")
    if data.get("schema_version") != SCHEMA_VERSION:
        raise ValueError(f"unsupported responsibility register schema_version: {data.get('schema_version')!r}")
    if not _nonempty_str(data.get("repository")):
        raise ValueError("responsibility register requires a non-empty repository")
    if not _nonempty_str(data.get("program")):
        raise ValueError("responsibility register requires a non-empty program")

    responsibilities = data.get("responsibilities")
    transitions = data.get("transitions")
    if not isinstance(responsibilities, list) or not responsibilities:
        raise ValueError("responsibility register requires a non-empty responsibilities list")
    if not isinstance(transitions, list):
        raise ValueError("responsibility register requires a transitions list")

    resp_by_id: dict[str, dict[str, Any]] = {}
    for entry in responsibilities:
        if not isinstance(entry, dict):
            raise ValueError("each responsibility must be a JSON object")
        missing = REQUIRED_RESPONSIBILITY_FIELDS - set(entry)
        if missing:
            raise ValueError(f"responsibility missing required fields {sorted(missing)}: {entry.get('id')!r}")
        rid = entry["id"]
        if not isinstance(rid, str) or not ID_RE.fullmatch(rid):
            raise ValueError(f"invalid responsibility id: {rid!r}")
        if rid in resp_by_id:
            raise ValueError(f"duplicate responsibility id: {rid}")
        if entry["priority"] not in PRIORITIES:
            raise ValueError(f"invalid priority {entry['priority']!r} for {rid}")
        if entry["lifecycle_state"] not in LIFECYCLE_STATES:
            raise ValueError(f"invalid lifecycle_state {entry['lifecycle_state']!r} for {rid}")
        for field in (
            "title",
            "parent_program",
            "origin_authority",
            "intended_accomplishment",
            "rationale",
            "realization_strategy",
            "fulfillment_criteria",
            "evidence_and_limits",
            "reconsideration_conditions",
        ):
            if not _nonempty_str(entry[field]):
                raise ValueError(f"responsibility {rid} requires non-empty string field {field}")
        for list_field in ("dependencies", "related_responsibilities", "transition_refs"):
            if not _str_list(entry[list_field]):
                raise ValueError(f"responsibility {rid} requires string list field {list_field}")
        resp_by_id[rid] = entry

    trans_by_id: dict[str, dict[str, Any]] = {}
    trans_by_resp: dict[str, list[dict[str, Any]]] = {rid: [] for rid in resp_by_id}
    for tr in transitions:
        if not isinstance(tr, dict):
            raise ValueError("each transition must be a JSON object")
        missing = REQUIRED_TRANSITION_FIELDS - set(tr)
        if missing:
            raise ValueError(f"transition missing required fields {sorted(missing)}: {tr.get('id')!r}")
        tid = tr["id"]
        if not isinstance(tid, str) or not TRANSITION_ID_RE.fullmatch(tid):
            raise ValueError(f"invalid transition id: {tid!r}")
        if tid in trans_by_id:
            raise ValueError(f"duplicate transition id: {tid}")
        rid = tr["responsibility_id"]
        if rid not in resp_by_id:
            raise ValueError(f"transition {tid} references unknown responsibility_id: {rid!r}")
        prior = tr["prior_state"]
        if prior is not None and prior not in LIFECYCLE_STATES:
            raise ValueError(f"transition {tid} has invalid prior_state: {prior!r}")
        resulting = tr["resulting_state"]
        if resulting not in LIFECYCLE_STATES:
            raise ValueError(f"transition {tid} has invalid resulting_state: {resulting!r}")
        for field in ("reason", "evidence", "authority"):
            if not _nonempty_str(tr[field]):
                raise ValueError(f"transition {tid} requires non-empty string field {field}")
        if not _str_list(tr["successor_links"]):
            raise ValueError(f"transition {tid} requires string list field successor_links")
        trans_by_id[tid] = tr
        trans_by_resp[rid].append(tr)

    for rid, entry in resp_by_id.items():
        refs = entry["transition_refs"]
        if len(set(refs)) != len(refs):
            raise ValueError(f"responsibility {rid} has duplicate transition_refs")
        expected_tids = {tr["id"] for tr in trans_by_resp[rid]}
        orphans = sorted(expected_tids - set(refs))
        if orphans:
            raise ValueError(f"responsibility {rid} has unreferenced orphan transitions: {orphans}")
        chain = []
        for tid in refs:
            if tid not in trans_by_id:
                raise ValueError(f"responsibility {rid} references unknown transition {tid!r}")
            tr = trans_by_id[tid]
            if tr["responsibility_id"] != rid:
                raise ValueError(f"transition {tid} belongs to {tr['responsibility_id']}, not {rid}")
            chain.append(tr)
        if chain:
            for prev, curr in zip(chain, chain[1:]):
                if curr["prior_state"] != prev["resulting_state"]:
                    raise ValueError(
                        f"broken transition chain for {rid}: {prev['id']} ended in "
                        f"{prev['resulting_state']!r}, but {curr['id']} starts from {curr['prior_state']!r}"
                    )
            if chain[-1]["resulting_state"] != entry["lifecycle_state"]:
                raise ValueError(
                    f"lifecycle_state mismatch for {rid}: current is {entry['lifecycle_state']!r}, "
                    f"last transition {chain[-1]['id']} resulted in {chain[-1]['resulting_state']!r}"
                )
        elif entry["lifecycle_state"] == "fulfilled":
            raise ValueError(f"responsibility {rid} cannot be fulfilled without a recorded transition")

    return data


def load_register(path: Path) -> dict[str, Any]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    return validate_register(raw)


def render_responsibility_register(data: dict[str, Any]) -> str:
    """Render deterministic current-state Markdown projection."""
    validate_register(data)
    lines = [
        "# Living Developmental Responsibility Register",
        "",
        f"Repository: **{_escape_md(data['repository'])}**  ",
        f"Program: **{_escape_md(data['program'])}**",
        "",
        "Generated from typed register records in `.sensemaking/register/developmental-responsibilities.json`.",
        "Do not edit this view by hand; update the typed register and regenerate with",
        "`sensemaking-skills semantic responsibility-render`.",
        "Registration does not advance lifecycle status, grant action authority, or establish fulfillment.",
        "",
        "## Summary",
        "",
        "| ID | Priority | State | Title |",
        "| --- | --- | --- | --- |",
    ]
    for entry in data["responsibilities"]:
        lines.append(
            f"| `{entry['id']}` | {entry['priority']} | **{entry['lifecycle_state']}** "
            f"| {_escape_md(entry['title'])} |"
        )
    lines.append("")

    for prio in PRIORITIES:
        group = [e for e in data["responsibilities"] if e["priority"] == prio]
        if not group:
            continue
        lines.extend([f"## {prio}", ""])
        for entry in group:
            deps = ", ".join(f"`{d}`" for d in entry["dependencies"]) or "none"
            rels = ", ".join(f"`{r}`" for r in entry["related_responsibilities"]) or "none"
            trefs = ", ".join(f"`{t}`" for t in entry["transition_refs"]) or "none"
            lines.extend([
                f"### `{entry['id']}` — {_escape_md(entry['title'])}",
                "",
                f"- **Lifecycle state:** `{entry['lifecycle_state']}`",
                f"- **Parent program:** {_escape_md(entry['parent_program'])}",
                f"- **Origin & authority:** {_escape_md(entry['origin_authority'])}",
                f"- **Intended accomplishment:** {_escape_md(entry['intended_accomplishment'])}",
                f"- **Rationale:** {_escape_md(entry['rationale'])}",
                f"- **Realization strategy:** {_escape_md(entry['realization_strategy'])}",
                f"- **Fulfillment criteria:** {_escape_md(entry['fulfillment_criteria'])}",
                f"- **Evidence & limits:** {_escape_md(entry['evidence_and_limits'])}",
                f"- **Reconsideration conditions:** {_escape_md(entry['reconsideration_conditions'])}",
                f"- **Dependencies:** {deps}",
                f"- **Related responsibilities:** {rels}",
                f"- **Transition references:** {trefs}",
                "",
            ])
    return "\n".join(lines).rstrip() + "\n"


def render_responsibility_history(data: dict[str, Any]) -> str:
    """Render deterministic append-oriented transition history Markdown projection."""
    validate_register(data)
    lines = [
        "# Developmental Responsibility Transition History",
        "",
        f"Repository: **{_escape_md(data['repository'])}**  ",
        f"Program: **{_escape_md(data['program'])}**",
        "",
        "Generated from typed register transitions in `.sensemaking/register/developmental-responsibilities.json`.",
        "Do not edit this view by hand; append transitions to the typed register and regenerate.",
        "",
    ]
    transitions = data["transitions"]
    if not transitions:
        lines.extend(["No recorded lifecycle transitions.", ""])
        return "\n".join(lines)

    for tr in transitions:
        prior = f"`{tr['prior_state']}`" if tr["prior_state"] is not None else "`initial`"
        succ = ", ".join(f"`{s}`" for s in tr["successor_links"]) or "none"
        lines.extend([
            f"## `{tr['id']}` — `{tr['responsibility_id']}` ({prior} -> `{tr['resulting_state']}`)",
            "",
            f"- **Reason:** {_escape_md(tr['reason'])}",
            f"- **Evidence:** {_escape_md(tr['evidence'])}",
            f"- **Authority:** {_escape_md(tr['authority'])}",
            f"- **Successor links:** {succ}",
            "",
        ])
    return "\n".join(lines).rstrip() + "\n"


def query_register(
    data: dict[str, Any],
    *,
    states: tuple[str, ...] = (),
    priorities: tuple[str, ...] = (),
) -> dict[str, Any]:
    """Read-only mechanical filter over validated register entries; no ranking."""
    validate_register(data)
    invalid_states = [s for s in states if s not in LIFECYCLE_STATES]
    if invalid_states:
        raise ValueError(f"invalid lifecycle_state filter(s): {invalid_states}")
    invalid_priorities = [p for p in priorities if p not in PRIORITIES]
    if invalid_priorities:
        raise ValueError(f"invalid priority filter(s): {invalid_priorities}")

    state_set = set(states)
    prio_set = set(priorities)
    matches = [
        entry
        for entry in data["responsibilities"]
        if (not state_set or entry["lifecycle_state"] in state_set)
        and (not prio_set or entry["priority"] in prio_set)
    ]
    return {
        "code": "SEMANTIC_RESPONSIBILITY_QUERIED",
        "repository": data["repository"],
        "program": data["program"],
        "total_count": len(data["responsibilities"]),
        "matched_count": len(matches),
        "filters": {
            "states": list(states),
            "priorities": list(priorities),
        },
        "responsibilities": matches,
        "action_authorized": False,
        "semantic_truth_established": False,
    }


_CONTINUITY_REF_RE = re.compile(r"\b(?:intent|stage|adaptive|devstate):[0-9a-f]{24}\b")


def trace_feedback_impact(data: dict[str, Any], responsibility_id: str) -> dict[str, Any]:
    """Read-only mechanical backward/forward dependency trace for a responsibility.

    Returns upstream dependencies, downstream dependents, related responsibilities,
    transition history, and linked continuity record IDs so the active agent can
    locate the earliest affected premise. Never decides semantic truth or reopens
    any record automatically.
    """
    validate_register(data)
    resp_by_id = {entry["id"]: entry for entry in data["responsibilities"]}
    if responsibility_id not in resp_by_id:
        raise ValueError(f"unknown responsibility_id: {responsibility_id!r}")

    target = resp_by_id[responsibility_id]
    trans_by_id = {tr["id"]: tr for tr in data["transitions"]}
    history = [trans_by_id[tid] for tid in target["transition_refs"]]

    upstream = [
        {
            "id": dep_id,
            "lifecycle_state": resp_by_id[dep_id]["lifecycle_state"] if dep_id in resp_by_id else "external",
            "title": resp_by_id[dep_id]["title"] if dep_id in resp_by_id else dep_id,
        }
        for dep_id in target["dependencies"]
    ]
    downstream = [
        {
            "id": entry["id"],
            "priority": entry["priority"],
            "lifecycle_state": entry["lifecycle_state"],
            "title": entry["title"],
            "relation": "depends_on" if responsibility_id in entry["dependencies"] else "related",
        }
        for entry in data["responsibilities"]
        if entry["id"] != responsibility_id
        and (
            responsibility_id in entry["dependencies"]
            or responsibility_id in entry["related_responsibilities"]
        )
    ]

    linked_refs: set[str] = set(_CONTINUITY_REF_RE.findall(target["origin_authority"]))
    for tr in history:
        for link in tr["successor_links"]:
            if _CONTINUITY_REF_RE.fullmatch(link):
                linked_refs.add(link)

    return {
        "code": "SEMANTIC_RESPONSIBILITY_IMPACT_TRACED",
        "repository": data["repository"],
        "responsibility": target,
        "transition_history": history,
        "upstream_dependencies": upstream,
        "downstream_dependents": downstream,
        "linked_continuity_records": sorted(linked_refs),
        "action_authorized": False,
        "semantic_truth_established": False,
    }


