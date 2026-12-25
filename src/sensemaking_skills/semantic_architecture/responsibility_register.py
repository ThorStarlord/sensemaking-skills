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


def trace_feedback_impact(
    data: dict[str, Any],
    responsibility_id: str,
    *,
    repo_root: Path | None = None,
) -> dict[str, Any]:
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

    if repo_root is not None:
        for rel in ("docs/adaptive-stage-selection.md", "docs/forward/development-roadmap.md"):
            surface_path = repo_root / rel
            if not surface_path.exists():
                continue
            surface_text = surface_path.read_text(encoding="utf-8")
            rec_match = re.search(r"^- Record:\s*`([^`]+)`", surface_text, re.MULTILINE)
            stmt_match = re.search(r"^- Statement:\s*(.+)$", surface_text, re.MULTILINE)
            if rec_match and stmt_match and re.search(rf"\b{re.escape(responsibility_id)}\b", stmt_match.group(1)):
                rec_id = rec_match.group(1).strip()
                if _CONTINUITY_REF_RE.fullmatch(rec_id):
                    linked_refs.add(rec_id)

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


def build_starter_register(
    repository: str,
    *,
    program: str = "Initial development program",
    responsibility_id: str = "INIT-001",
    title: str = "Establish initial beneficiary outcome",
    intended_accomplishment: str = (
        "Define and validate the first concrete beneficiary outcome for this repository."
    ),
) -> dict[str, Any]:
    """Build and validate a minimal, schema-valid starter Responsibility Register.

    Starts the initial responsibility in ``proposed`` state with zero fabricated
    authority or transitions so an uncoached agent can adopt Sensemaking continuity
    in one step without hand-authoring the 15-field JSON schema.
    """
    data: dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "repository": repository.strip(),
        "program": program.strip(),
        "responsibilities": [
            {
                "id": responsibility_id.strip(),
                "title": title.strip(),
                "parent_program": program.strip(),
                "origin_authority": "Proposed during opt-in continuity initialization; no owner ratification implied.",
                "intended_accomplishment": intended_accomplishment.strip(),
                "rationale": "Provide a lightweight, falsifiable continuity anchor across development cycles.",
                "priority": "P0",
                "lifecycle_state": "proposed",
                "dependencies": [],
                "realization_strategy": "Record prediction, displaced rival, and falsification condition before advancing.",
                "fulfillment_criteria": "Observed real-world outcome satisfying the intended accomplishment.",
                "evidence_and_limits": "Initialized starter record only; no implementation or verification evidence yet.",
                "reconsideration_conditions": "Simplify, pivot, or retire if ordinary repository notes suffice or reality contradicts the premise.",
                "related_responsibilities": [],
                "transition_refs": [],
            }
        ],
        "transitions": [],
    }
    return validate_register(data)


def render_starter_development_brief(
    *,
    repository: str,
    program: str,
    responsibility_id: str,
    title: str,
    intended_accomplishment: str,
) -> str:
    """Render a minimal-ceremony Living Development Brief linked to the starter register."""
    lines = [
        f"# {repository} development brief",
        "",
        "<!-- sensemaking:continuation -->",
        "## Resume development",
        "",
        "Working assessment. No new authority.",
        "",
        f"**Program.** {program}",
        "",
        f"**Active starter responsibility.** `{responsibility_id}` — {title}",
        "",
        f"**Intended accomplishment.** {intended_accomplishment}",
        "",
        "**Prediction, rival, and falsification.** Record what you expect to improve, at least one displaced rival approach, and what real observation in the next cycle would falsify this direction.",
        "",
        "### Continuity surfaces",
        "",
        "- [.sensemaking/register/developmental-responsibilities.json](../.sensemaking/register/developmental-responsibilities.json)",
        "- [docs/developmental-responsibilities.md](developmental-responsibilities.md)",
        "- [docs/developmental-history.md](developmental-history.md)",
        "<!-- /sensemaking:continuation -->",
        "",
    ]
    return "\n".join(lines)


def init_continuity_workspace(
    repo_root: Path,
    *,
    repository: str | None = None,
    program: str = "Initial development program",
    responsibility_id: str = "INIT-001",
    title: str = "Establish initial beneficiary outcome",
    intended_accomplishment: str = (
        "Define and validate the first concrete beneficiary outcome for this repository."
    ),
    force: bool = False,
) -> dict[str, Any]:
    """Initialize lightweight opt-in Sensemaking continuity files in a repository.

    Writes a validated starter Responsibility Register, its two rendered Markdown
    projections, and a minimal Living Development Brief. Fails closed if any target
    file already exists unless ``force=True``.
    """
    resolved_root = repo_root.resolve()
    if not resolved_root.exists() or not resolved_root.is_dir():
        raise ValueError(f"repository root does not exist or is not a directory: {repo_root}")

    repo_label = (repository or resolved_root.name).strip()
    register_path = resolved_root / ".sensemaking" / "register" / "developmental-responsibilities.json"
    register_md_path = resolved_root / "docs" / "developmental-responsibilities.md"
    history_md_path = resolved_root / "docs" / "developmental-history.md"
    brief_path = resolved_root / "docs" / "development-brief.md"

    targets = (register_path, register_md_path, history_md_path, brief_path)
    existing = [str(p.relative_to(resolved_root)) for p in targets if p.exists()]
    if existing and not force:
        raise FileExistsError(
            f"continuity files already exist (pass --force to overwrite): {', '.join(existing)}"
        )

    data = build_starter_register(
        repo_label,
        program=program,
        responsibility_id=responsibility_id,
        title=title,
        intended_accomplishment=intended_accomplishment,
    )
    register_md = render_responsibility_register(data)
    history_md = render_responsibility_history(data)
    brief_md = render_starter_development_brief(
        repository=repo_label,
        program=data["program"],
        responsibility_id=data["responsibilities"][0]["id"],
        title=data["responsibilities"][0]["title"],
        intended_accomplishment=data["responsibilities"][0]["intended_accomplishment"],
    )

    register_path.parent.mkdir(parents=True, exist_ok=True)
    register_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    register_md_path.parent.mkdir(parents=True, exist_ok=True)
    register_md_path.write_text(register_md, encoding="utf-8")
    history_md_path.write_text(history_md, encoding="utf-8")
    brief_path.write_text(brief_md, encoding="utf-8")

    return {
        "code": "SEMANTIC_CONTINUITY_INITIALIZED",
        "repo_root": str(resolved_root),
        "repository": repo_label,
        "program": data["program"],
        "responsibility_id": data["responsibilities"][0]["id"],
        "created_files": [str(p.relative_to(resolved_root)) for p in targets],
        "action_authorized": False,
        "semantic_truth_established": False,
    }


_SEQ_TR_RE = re.compile(r"^TR-(\d+)$")


def _next_transition_id(transitions: list[dict[str, Any]]) -> str:
    """Return the next sequential TR-NNN identifier not yet present."""
    existing = {tr["id"] for tr in transitions}
    max_num = 0
    for tid in existing:
        match = _SEQ_TR_RE.fullmatch(tid)
        if match:
            max_num = max(max_num, int(match.group(1)))
    candidate_num = max_num + 1
    while f"TR-{candidate_num:03d}" in existing:
        candidate_num += 1
    return f"TR-{candidate_num:03d}"


def _write_register_and_projections(
    data: dict[str, Any],
    *,
    register_path: Path,
    output_path: Path,
    history_output_path: Path,
) -> None:
    """Validate register, render projections, and write all three files."""
    validate_register(data)
    register_md = render_responsibility_register(data)
    history_md = render_responsibility_history(data)
    register_path.parent.mkdir(parents=True, exist_ok=True)
    register_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(register_md, encoding="utf-8")
    history_output_path.parent.mkdir(parents=True, exist_ok=True)
    history_output_path.write_text(history_md, encoding="utf-8")


def add_responsibility(
    register_path: Path,
    *,
    responsibility_id: str,
    title: str,
    intended_accomplishment: str,
    priority: str = "P2",
    parent_program: str | None = None,
    origin_authority: str = "Proposed via semantic responsibility-add; no owner ratification implied.",
    rationale: str = "Track a consequential developmental commitment across cycles.",
    realization_strategy: str = "Record prediction, displaced rival, and falsification condition before advancing.",
    fulfillment_criteria: str = "Observed real-world outcome satisfying the intended accomplishment.",
    evidence_and_limits: str = "Proposed responsibility only; no implementation or verification evidence yet.",
    reconsideration_conditions: str = "Simplify, pivot, or retire if reality contradicts the premise.",
    dependencies: tuple[str, ...] = (),
    related_responsibilities: tuple[str, ...] = (),
    output_path: Path = Path("docs/developmental-responsibilities.md"),
    history_output_path: Path = Path("docs/developmental-history.md"),
) -> dict[str, Any]:
    """Append a schema-validated responsibility in ``proposed`` state and re-render projections.

    Never fabricates owner ratification or advances lifecycle state beyond ``proposed``.
    Fails closed without modifying any file if validation fails.
    """
    data = load_register(register_path)
    entry: dict[str, Any] = {
        "id": responsibility_id.strip(),
        "title": title.strip(),
        "parent_program": (parent_program or data["program"]).strip(),
        "origin_authority": origin_authority.strip(),
        "intended_accomplishment": intended_accomplishment.strip(),
        "rationale": rationale.strip(),
        "priority": priority.strip(),
        "lifecycle_state": "proposed",
        "dependencies": [d.strip() for d in dependencies if d.strip()],
        "realization_strategy": realization_strategy.strip(),
        "fulfillment_criteria": fulfillment_criteria.strip(),
        "evidence_and_limits": evidence_and_limits.strip(),
        "reconsideration_conditions": reconsideration_conditions.strip(),
        "related_responsibilities": [r.strip() for r in related_responsibilities if r.strip()],
        "transition_refs": [],
    }
    data["responsibilities"].append(entry)
    _write_register_and_projections(
        data,
        register_path=register_path,
        output_path=output_path,
        history_output_path=history_output_path,
    )
    return {
        "code": "SEMANTIC_RESPONSIBILITY_ADDED",
        "repository": data["repository"],
        "responsibility_id": entry["id"],
        "priority": entry["priority"],
        "lifecycle_state": entry["lifecycle_state"],
        "register": str(register_path),
        "output": str(output_path),
        "history_output": str(history_output_path),
        "responsibility_count": len(data["responsibilities"]),
        "action_authorized": False,
        "semantic_truth_established": False,
    }


def record_transition(
    register_path: Path,
    *,
    responsibility_id: str,
    resulting_state: str,
    reason: str,
    evidence: str,
    authority: str,
    transition_id: str | None = None,
    successor_links: tuple[str, ...] = (),
    evidence_and_limits: str | None = None,
    output_path: Path = Path("docs/developmental-responsibilities.md"),
    history_output_path: Path = Path("docs/developmental-history.md"),
) -> dict[str, Any]:
    """Append a schema-validated lifecycle transition and re-render projections.

    Requires explicit reason, evidence, and authority (zero fabricated authority).
    Derives prior_state from the responsibility's current validated state and fails
    closed without writing any file if the ID, state, or fields are invalid.
    """
    data = load_register(register_path)
    resp_by_id = {entry["id"]: entry for entry in data["responsibilities"]}
    rid = responsibility_id.strip()
    if rid not in resp_by_id:
        raise ValueError(f"unknown responsibility_id: {rid!r}")

    entry = resp_by_id[rid]
    prior_state = entry["lifecycle_state"]
    tid = transition_id.strip() if transition_id is not None else _next_transition_id(data["transitions"])
    transition: dict[str, Any] = {
        "id": tid,
        "responsibility_id": rid,
        "prior_state": prior_state,
        "resulting_state": resulting_state.strip(),
        "reason": reason.strip(),
        "evidence": evidence.strip(),
        "authority": authority.strip(),
        "successor_links": [link.strip() for link in successor_links if link.strip()],
    }
    data["transitions"].append(transition)
    entry["transition_refs"].append(tid)
    entry["lifecycle_state"] = transition["resulting_state"]
    if evidence_and_limits is not None:
        entry["evidence_and_limits"] = evidence_and_limits.strip()

    _write_register_and_projections(
        data,
        register_path=register_path,
        output_path=output_path,
        history_output_path=history_output_path,
    )
    return {
        "code": "SEMANTIC_RESPONSIBILITY_TRANSITION_RECORDED",
        "repository": data["repository"],
        "transition_id": tid,
        "responsibility_id": rid,
        "prior_state": prior_state,
        "resulting_state": transition["resulting_state"],
        "register": str(register_path),
        "output": str(output_path),
        "history_output": str(history_output_path),
        "transition_count": len(data["transitions"]),
        "action_authorized": False,
        "semantic_truth_established": False,
    }

