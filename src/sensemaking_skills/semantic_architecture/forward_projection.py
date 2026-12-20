"""Deterministic Markdown views of the Forward Logical-Causal stages.

The views project converged typed records, their consumed records and context,
linked developmental records and retained alternatives. They are derived from
the indexed store; they are not authority surfaces or a second knowledge source.
"""
from __future__ import annotations

import re
from pathlib import Path

from .continuity import PROFILE, SHA, enrichment_aliases
from .knowledge_store import query_knowledge

FORWARD_VIEWS = {
    "product-definition": ("Product definition", "product-definition"),
    "product-design": ("Product design and adequacy", "product-design"),
    "product-architecture": ("Product architecture and alignment", "product-architecture"),
    "development-roadmap": ("Development roadmap", "development-roadmap"),
}
_STAGE_RANK = {
    "product-definition": 2,
    "product-design": 3,
    "product-architecture": 4,
    "development-roadmap": 5,
}


def _text(value: str) -> str:
    """Render data literally; prevent Markdown structure and HTML injection."""
    value = value.replace("\r", r"\r").replace("\n", r"\n")
    return re.sub(r"([\\`*_{}\[\]<>#|!~&])", r"\\\1", value)


def _code(value: str) -> str:
    """A literal code span, including source paths containing backticks."""
    delimiter = "`" * (max((len(run) for run in re.findall(r"`+", value)), default=0) + 1)
    return f"{delimiter} {value} {delimiter}" if delimiter != "`" else f"`{value}`"


def _profile(claim: dict) -> dict:
    return claim["attributes"][PROFILE]


def _label(claim: dict) -> str:
    profile = _profile(claim)
    if profile["record_type"] == "owner_intent":
        return "Owner intent"
    if profile["record_type"] == "developmental_state":
        return f"Developmental state ({profile['dimension']}; {profile['stage']})"
    if profile["record_type"] == "adaptive_selection":
        return f"Adaptive selection ({profile['disposition']} -> {profile['target']})"
    return f"Forward stage: {profile['stage']}"


def _rank(claim: dict) -> tuple:
    profile = _profile(claim)
    if profile["record_type"] == "owner_intent":
        return (1, 0, profile["object_id"], claim["id"])
    if profile["record_type"] == "forward_stage":
        return (_STAGE_RANK[profile["stage"]], 0, profile["object_id"], claim["id"])
    if profile["record_type"] == "developmental_state":
        dimension_rank = {"adequacy": 3, "architecture": 4}.get(profile["dimension"], 6)
        return (dimension_rank, 1, profile["object_id"], claim["id"])
    if profile["record_type"] == "adaptive_selection":
        return (8, 2, profile["object_id"], claim["id"])
    return (9, 2, claim["id"], claim["id"])


def _pin_lines(pin: dict) -> list[str]:
    if "revision" in pin:
        source_label = f"revision `{pin['revision']}`"
        digest = pin["sha256"]
    else:
        source_label = "immutable file at target revision"
        digest = pin["content_sha256"]
    return [
        f"  - {_code(pin['path'])} line {pin['line']}, {source_label}",
        f"    (SHA-256: `{digest}`)",
        f"    — {_text(pin['quote'])}",
    ]


def _record_lines(claim: dict, *, include_sources: bool = True) -> list[str]:
    profile = _profile(claim)
    lines = [
        f"### {_text(profile['object_id'])}", "",
        f"- Record: {_code(claim['id'])}",
        f"- {_label(claim)}; standing: **{_text(profile['standing'])}**",
        f"- Statement: {_text(claim['statement'])}",
    ]
    if "role" in profile:
        lines.append(f"- Role: {_text(profile['role'])}")
    if "owner_attribution" in profile:
        lines.append(f"- Owner attribution: {_text(profile['owner_attribution'])}")
    if "effect" in profile:
        lines.append(f"- Effect: {_text(profile['effect'])}")
    if "claim_ceiling" in profile:
        lines.append(f"- Claim ceiling: {_text(profile['claim_ceiling'])}")
    if profile.get("previous_state"):
        lines.append(f"- Previous state: {_text(profile['previous_state'])}")
    if profile.get("alternative_to"):
        lines.append(f"- Alternative to: {_text(profile['alternative_to'])}")
    if profile.get("reconsider_when"):
        lines.append(f"- Reconsider when: {_text(profile['reconsider_when'])}")
    lines.append(f"- Consumes: {', '.join(_text(i) for i in profile['consumes']) or 'none'}")
    if include_sources:
        lines.append("- Pinned sources:")
        for pin in profile["sources"]:
            lines.extend(_pin_lines(pin))
    lines.append("")
    return lines


def _current_forward(current: dict[str, dict], stage: str, standing: str) -> list[dict]:
    rows = [
        claim for claim in current.values()
        if _profile(claim)["record_type"] == "forward_stage"
        and _profile(claim)["stage"] == stage
        and _profile(claim)["standing"] == standing
    ]
    return sorted(rows, key=lambda claim: (_profile(claim)["object_id"], claim["id"]))


def _active(current: dict[str, dict], stage: str) -> dict:
    rows = _current_forward(current, stage, "active")
    if len(rows) != 1:
        raise ValueError(f"forward view requires exactly one active {stage} record")
    return rows[0]


def _linked_findings(
    current: dict[str, dict], record_id, dimension: str | None = None,
    producer: str | None = None,
) -> list[dict]:
    ids = {record_id} if isinstance(record_id, str) else set(record_id)
    rows = []
    for claim in current.values():
        profile = _profile(claim)
        if profile["record_type"] != "developmental_state" or not ids & set(profile["consumes"]):
            continue
        if dimension is not None and profile["dimension"] != dimension:
            continue
        if producer is not None and profile["producer"] != producer:
            continue
        rows.append(claim)
    return sorted(rows, key=_rank)


DOWNSTREAM_STAGES = {"build", "verification"}


def _handoff_findings(current: dict[str, dict], record_id) -> list[dict]:
    """Findings the next Forward stage must consume.

    Build and verification records that cite a Forward stage report downstream
    work against it; they are not unresolved upstream findings, so they must
    not force the next stage to consume them or to be superseded.
    """
    return [claim for claim in _linked_findings(current, record_id)
            if _profile(claim)["stage"] not in DOWNSTREAM_STAGES]


def _ancestors(claims: dict[str, dict], active: dict) -> list[dict]:
    seen: set[str] = set()
    pending = list(_profile(active)["consumes"])
    while pending:
        identifier = pending.pop()
        if identifier in seen or identifier == active["id"] or identifier not in claims:
            continue
        seen.add(identifier)
        pending.extend(_profile(claims[identifier])["consumes"])
    return sorted((claims[identifier] for identifier in seen), key=_rank)


HORIZON_TITLES = {
    "horizon-1": "Horizon 1 - immediate core",
    "horizon-2": "Horizon 2 - empirical adequacy and user validation",
    "completion": "Completion horizon - a genuinely complete, usable product",
}
ROADMAP_GAP = ("This roadmap record predates the multi-horizon completion contract: it names a"
               " next step but records no horizons to a complete product, no compared multi-step"
               " trajectories and no architectural-ceiling / throwaway-adapter check. Treat that"
               " as an open gap; the next Stage 5 revision must add them.")


def completion_roadmap_lines(profile: dict, heading: str = "##") -> list[str]:
    """Plain-language multi-horizon roadmap, or the gap for an older record."""
    lines = [f"{heading} Multi-horizon completion roadmap", ""]
    roadmap = profile.get("completion_roadmap")
    if not roadmap:
        return lines + [ROADMAP_GAP, ""]
    for horizon in roadmap["horizons"]:
        lines.extend([
            f"**{HORIZON_TITLES[horizon['horizon']]}**", "",
            f"- Outcome: {_text(horizon['outcome'])}",
            "- Steps:",
            *[f"  {n}. {_text(step)}" for n, step in enumerate(horizon["steps"], 1)],
            f"- How it builds toward completion: {_text(horizon['builds_toward'])}", "",
        ])
    lines.extend([f"{heading}# Trajectories to completion compared", ""])
    for trajectory in roadmap["trajectories"]:
        chosen = trajectory["name"] == roadmap["selected_trajectory"]
        rationale, ceiling = trajectory["rationale"], trajectory["ceiling"]
        lines.extend([
            f"**{'Selected' if chosen else 'Not selected'}: {_text(trajectory['name'])}**", "",
            "- Steps:",
            *[f"  {n}. {_text(step)}" for n, step in enumerate(trajectory["steps"], 1)],
            f"- Fit with owner intent: {_text(rationale['intent_fit'])}",
            f"- Fit with the Product Definition: {_text(rationale['definition_fit'])}",
            f"- Verified codebase prerequisites and risks: {_text(rationale['prerequisites'])}",
            f"- {'Why it wins' if chosen else 'Why it lost'}: {_text(rationale['comparison'])}",
            f"- Throwaway-adapter / hard-gains risk: {_text(ceiling['adapter_debt_risk'])}",
            f"- What gets harder in Horizons 2-3 if taken now: {_text(ceiling['harder_later'])}",
            f"- Condition that forces pivoting to the foundational refactor: {_text(ceiling['pivot_condition'])}",
            "",
        ])
    return lines


def render_forward_view(payload: dict, view: str) -> str:
    """Project one Forward stage from a complete continuity-context response."""
    if view not in FORWARD_VIEWS:
        raise ValueError(f"unknown forward view: {view}")
    if payload.get("operation") != "continuity-context" or payload.get("truncated") is not False:
        raise ValueError("forward projection requires a complete continuity-context query")
    claims = payload["claims"]
    by_id = {claim["id"]: claim for claim in claims}
    if len(by_id) != len(claims):
        raise ValueError("duplicate indexed continuity claim identity")
    current_ids = set(payload["continuity"]["current_ids"])
    if not current_ids <= by_id.keys():
        raise ValueError("continuity context omits current records")
    current = {identifier: by_id[identifier] for identifier in current_ids}
    title, stage = FORWARD_VIEWS[view]
    active = _active(current, stage)
    active_profile = _profile(active)
    lineage = {i: (c["statement"], _profile(c)) for i, c in by_id.items()}
    consumed = set(active_profile["consumes"])

    def upstream(previous_stage):
        """The active upstream record, matched through enrichment-only successors.

        A downstream record that consumed a predecessor which was later only
        enriched (rationale or reasoning added, decision unchanged) stays valid;
        it must consume the findings against the version it actually consumed.
        """
        previous = _active(current, previous_stage)
        versions = enrichment_aliases(lineage, previous["id"]) & consumed
        if not versions:
            raise ValueError(f"{stage} must consume the active {previous_stage} record")
        for finding in _handoff_findings(current, versions):
            if finding["id"] not in consumed:
                raise ValueError(f"{stage} must consume all current findings for the {previous_stage} stage")
        return enrichment_aliases(lineage, previous["id"])

    if stage == "product-definition":
        owner_ids = {
            identifier for identifier, claim in current.items()
            if _profile(claim)["record_type"] == "owner_intent"
        }
        if not any(identifier in owner_ids for identifier in active_profile["consumes"]):
            raise ValueError("product-definition must consume at least one current owner-intent record")
    elif stage == "product-design":
        upstream("product-definition")
        if not _linked_findings(
            current, enrichment_aliases(lineage, active["id"]), dimension="adequacy",
            producer="product-design-adequacy-assessment",
        ):
            raise ValueError("product-design view requires an adequacy finding")
    elif stage == "product-architecture":
        design = upstream("product-design")
        if not _linked_findings(
            current, design, dimension="adequacy",
            producer="product-design-adequacy-assessment",
        ):
            raise ValueError("product-architecture view requires linked adequacy findings")
        if not _linked_findings(
            current, enrichment_aliases(lineage, active["id"]), dimension="architecture",
            producer="product-architecture-alignment-review",
        ):
            raise ValueError("product-architecture view requires an alignment finding")
    elif stage == "development-roadmap":
        architecture = upstream("product-architecture")
        if not _linked_findings(
            current, architecture, dimension="architecture",
            producer="product-architecture-alignment-review",
        ):
            raise ValueError("development-roadmap view requires linked architecture-alignment findings")

    alternatives = [
        claim for claim in current.values()
        if _profile(claim)["record_type"] == "forward_stage"
        and _profile(claim)["stage"] == stage
        and _profile(claim)["standing"] in {"deferred", "rejected"}
    ]
    alternatives.sort(key=_rank)
    active_versions = enrichment_aliases(lineage, active["id"])
    for alternative in alternatives:
        if _profile(alternative)["alternative_to"] not in active_versions:
            raise ValueError("forward stage alternative is not linked to the active record")
    findings = _linked_findings(current, active_versions)
    predecessors = _ancestors(current, active)
    queue = payload["continuity"]["owner_ratification_queue"]

    lines = [
        f"# Forward development — {_text(title)}", "",
        f"Repository: **{_text(payload['repository'])}**", "",
        "Generated from exact indexed typed continuity records. Do not edit this view.",
        "Update reviewed records through the existing Steward lifecycle and regenerate.",
        "Original authority prevails; source attribution is not independent authentication,",
        "and no record, issue or projection grants action authority.",
        "Missing records mean not assessed, not absent.", "",
        "Owner-ratification queue: " + (
            "empty." if not queue
            else f"{len(queue)} pending question(s); do not treat pending intent as converged."
        ), "",
        "This view includes the active layer record, its consumed records and context, linked developmental records and retained alternatives.",
        "Record IDs, original pinned source revisions and content-addressed evidence identify this view's inputs;",
        "the rendering does not include its own enclosing commit ID.", "",
        f"## Active {stage} record", "",
    ]
    lines.extend(_record_lines(active))
    if stage == "development-roadmap":
        lines.extend(completion_roadmap_lines(active_profile))
    lines.extend(["## Consumed records and context", ""])
    if not predecessors:
        lines.extend(["No indexed causal predecessors.", ""])
    for claim in predecessors:
        lines.extend(_record_lines(claim, include_sources=False))
    lines.extend(["## Linked developmental records", ""])
    if not findings:
        lines.extend(["No indexed findings or reviews consume this active record.", ""])
    for claim in findings:
        lines.extend(_record_lines(claim))
    lines.extend(["## Deferred or rejected alternatives", ""])
    if not alternatives:
        lines.extend(["No indexed deferred or rejected alternatives for this active record.", ""])
    for claim in alternatives:
        lines.extend(_record_lines(claim))
    return "\n".join(lines).rstrip() + "\n"


def project_forward_view(db_path: Path, *, repository: str, target_ref: str, view: str) -> str:
    if not SHA.fullmatch(target_ref):
        raise ValueError("forward projection requires an exact indexed Git revision")
    if view not in FORWARD_VIEWS:
        raise ValueError(f"unknown forward view: {view}")
    payload = query_knowledge(db_path, repository=repository, target_ref=target_ref,
                              operation="continuity-context", limit=250, complete=True)
    return render_forward_view(payload, view)
