"""Deterministic inputs and Markdown projection for Adaptive Stage Selection.

The substrate exposes current typed records and triggers; it never chooses a
disposition, scores readiness or routes work. The acting controller interprets
the returned evidence under the Adaptive Stage-Selection contract.
"""
from __future__ import annotations

from pathlib import Path

from .continuity import PROFILE, SHA
from .continuity_projection import _code, _text
from .knowledge_store import query_knowledge

FORWARD_SEQUENCE = (
    "product-definition", "product-design", "product-architecture", "development-roadmap",
)
ALTERNATIVE_STANDING = {"deferred", "rejected"}


def _order(record):
    profile = record["attributes"][PROFILE]
    stage = profile.get("stage") or ""
    index = FORWARD_SEQUENCE.index(stage) if stage in FORWARD_SEQUENCE else len(FORWARD_SEQUENCE)
    return index, profile["object_id"], record["id"]


def adaptive_inputs(records: list, context: dict) -> dict:
    """Summarize the current typed inputs for a stage-selection decision."""
    current = set(context["current_ids"])
    current_records = sorted(
        (record for record in records if record["id"] in current), key=_order,
    )

    def of_type(record_type):
        return [record for record in current_records
                if record["attributes"][PROFILE]["record_type"] == record_type]

    def stage_entry(record):
        profile = record["attributes"][PROFILE]
        return {
            "id": record["id"], "object_id": profile["object_id"], "stage": profile["stage"],
            "standing": profile["standing"], "statement": record["statement"],
            "producer": profile["producer"], "consumes": list(profile["consumes"]),
        }

    forward = of_type("forward_stage")
    active = [record for record in forward
              if record["attributes"][PROFILE]["standing"] == "active"]
    alternatives = [record for record in forward
                    if record["attributes"][PROFILE]["standing"] in ALTERNATIVE_STANDING]
    active_stages = [stage_entry(record) for record in active]
    active_names = {record["attributes"][PROFILE]["stage"] for record in active}
    next_stage = next(
        (stage for stage in FORWARD_SEQUENCE if stage not in active_names), None,
    )
    return {
        "forward_sequence": list(FORWARD_SEQUENCE),
        "active_stages": active_stages,
        "next_forward_stage": next_stage,
        "deferred_alternatives": [
            {
                **stage_entry(record),
                "alternative_to": record["attributes"][PROFILE]["alternative_to"],
                "reconsider_when": record["attributes"][PROFILE]["reconsider_when"],
            }
            for record in alternatives
        ],
        "developmental_states": [
            {
                "id": record["id"],
                "object_id": record["attributes"][PROFILE]["object_id"],
                "dimension": record["attributes"][PROFILE]["dimension"],
                "stage": record["attributes"][PROFILE]["stage"],
                "standing": record["attributes"][PROFILE]["standing"],
                "statement": record["statement"],
                "producer": record["attributes"][PROFILE]["producer"],
                "consumes": list(record["attributes"][PROFILE]["consumes"]),
            }
            for record in of_type("developmental_state")
        ],
        "owner_intent": [
            {
                "id": record["id"],
                "object_id": record["attributes"][PROFILE]["object_id"],
                "role": record["attributes"][PROFILE]["role"],
                "standing": record["attributes"][PROFILE]["standing"],
                "statement": record["statement"],
            }
            for record in of_type("owner_intent")
        ],
        "pending_owner_questions": list(context["owner_ratification_queue"]),
        "current_selections": [
            {
                "id": record["id"],
                "object_id": record["attributes"][PROFILE]["object_id"],
                "standing": record["attributes"][PROFILE]["standing"],
                "disposition": record["attributes"][PROFILE]["disposition"],
                "target": record["attributes"][PROFILE]["target"],
                "alternative_ref": record["attributes"][PROFILE]["alternative_ref"],
                "statement": record["statement"],
                "reconsider_when": record["attributes"][PROFILE]["reconsider_when"],
                "previous_state": record["attributes"][PROFILE]["previous_state"],
            }
            for record in of_type("adaptive_selection")
        ],
    }


def _pins(profile):
    lines = []
    for pin in profile["sources"]:
        if "revision" in pin:
            source_label = f"revision `{pin['revision']}`"
            digest = pin["sha256"]
        else:
            source_label = "immutable file at target revision"
            digest = pin["content_sha256"]
        lines.extend([
            f"  - {_code(pin['path'])} line {pin['line']}, {source_label}",
            f"    (SHA-256: `{digest}`)",
            f"    — {_text(pin['quote'])}",
        ])
    return lines


VERDICT_WORDS = {
    "compounding": "Compounding - recent cycles build toward product completion.",
    "hard-gains": "Hard gains - recent cycles show local-maximum or adapter-debt symptoms.",
    "mixed": "Mixed - some cycles compound, others pile on local or throwaway work.",
}
STATUS_WORDS = {
    "held": "held", "strained": "strained", "broken": "BROKEN", "fired": "FIRED",
    "unverified": "unverified",
}
DIAGNOSTICS_GAP = ("This selection predates the diagnostic contract: it records no hard-gains"
                   " health check, no empirical outcome audit, no upstream assumption and"
                   " reconsider_when audit, no compared stage moves and no stop/pivot guardrail."
                   " Treat the routing as unexamined; the next Adaptive selection must add them.")


def adaptive_brief_lines(profile: dict, heading: str = "####") -> list[str]:
    """Plain-English Adaptive Assessment & Stage-Routing Brief for one selection."""
    diagnostics = profile.get("diagnostics")
    lines = [f"{heading} Adaptive Assessment & Stage-Routing Brief", ""]
    if not diagnostics:
        return lines + [DIAGNOSTICS_GAP, ""]
    reality = diagnostics["reality_check"]
    outcome = diagnostics["outcome_evidence"]
    count = outcome["real_outcome_observations"]
    lines.extend([
        "**1. Reality and hard-gains health check**", "",
        f"- Verdict: {VERDICT_WORDS[reality['verdict']]}",
        *[f"- Evidence: {_text(item)}" for item in reality["evidence"]], "",
        "**2. Empirical outcome evidence audit**", "",
        f"- Code and unit-test verification (not outcome evidence): {_text(outcome['code_verification'])}",
        f"- Real user, beneficiary or external-evaluator outcome data: {_text(outcome['real_outcome_data'])}",
        (f"- Real outcome observations recorded: {count}." if count else
         "- WARNING: zero real user or outcome observations across recent build cycles."
         " Passing tests do not show that the product works for anyone."), "",
        "**3. Upstream assumption and reconsider_when audit**", "",
    ])
    for item in diagnostics["assumption_audit"]:
        kind = "upstream assumption" if item["check"] == "assumption" else "revisit trigger"
        lines.append(f"- {_code(item['subject'])} ({kind}): **{STATUS_WORDS[item['status']]}** -"
                     f" {_text(item['evidence'])}")
    lines.extend(["", "**4. Competing stage moves**", ""])
    for rank, move in enumerate(diagnostics["competing_moves"], 1):
        rationale = move["rationale"]
        label = "#1 selected" if rank == 1 else f"Alternative {rank}"
        lines.extend([
            f"- **{label}: {_text(move['disposition'])} -> {_text(move['target'])}** - {_text(move['move'])}",
            f"  - Fit with owner intent: {_text(rationale['intent_fit'])}",
            f"  - Fit with the Product Definition: {_text(rationale['definition_fit'])}",
            f"  - Verified codebase prerequisites and risks: {_text(rationale['prerequisites'])}",
            f"  - {'Why it wins' if rank == 1 else 'Why it lost'}: {_text(rationale['comparison'])}",
        ])
    guardrail = diagnostics["guardrail"]
    lines.extend([
        "", "**5. Next-cycle stop / pivot guardrail**", "",
        f"- Stop when: {_text(guardrail['condition'])}",
        f"- Then: {_text(guardrail['response'])}", "",
    ])
    return lines


def render_adaptive_view(payload: dict) -> str:
    """Render the current Adaptive routing records and their typed inputs."""
    if payload.get("operation") != "adaptive-context" or payload.get("truncated") is not False:
        raise ValueError("adaptive projection requires a complete adaptive-context query")
    records = payload["claims"]
    by_id = {claim["id"]: claim for claim in records}
    if len(by_id) != len(records):
        raise ValueError("duplicate indexed continuity claim identity")
    inputs = adaptive_inputs(records, payload["continuity"])
    if inputs != payload["adaptive"]:
        raise ValueError("adaptive inputs do not match the indexed continuity records")
    current = set(payload["continuity"]["current_ids"])

    lines = [
        "# Adaptive stage selection", "",
        f"Repository: **{_text(payload['repository'])}**", "",
        "Generated from exact indexed typed continuity records. Do not edit this view.",
        "The agent interprets these inputs under the Adaptive Stage-Selection contract;",
        "this view selects no disposition, scores no readiness and routes no work.",
        "Original authority prevails; source attribution is not independent authentication,",
        "and no record, selection or projection grants action authority or implementation.",
        "Missing records mean not assessed, not absent.", "",
        "Record IDs, original pinned source revisions and content-addressed evidence identify this view's inputs;",
        "the rendering does not include its own enclosing commit ID.", "",
    ]

    def selection_section(title, claims):
        lines.extend([f"## {title}", ""])
        if not claims:
            lines.extend(["No indexed adaptive selections in this section.", ""])
        for claim in claims:
            profile = claim["attributes"][PROFILE]
            lines.extend([
                f"### {_text(profile['object_id'])}", "",
                f"- Record: {_code(claim['id'])}",
                f"- Disposition: **{_text(profile['disposition'])}**; target: "
                f"**{_text(profile['target'])}**; standing: **{_text(profile['standing'])}**",
                f"- Statement: {_text(claim['statement'])}",
                f"- Alternative: {_text(profile['alternative_ref']) if profile['alternative_ref'] else 'none'}",
                f"- Consumes: {', '.join(_text(i) for i in profile['consumes']) or 'none'}",
                f"- Reconsider when: {_text(profile['reconsider_when'])}",
                f"- Previous: {_text(profile['previous_state']) if profile['previous_state'] else 'none'}",
                "- Pinned sources:",
                *_pins(profile),
                "",
            ])
            if claim["id"] in current:
                lines.extend(adaptive_brief_lines(profile))

    selections = [claim for claim in records
                  if claim["attributes"][PROFILE]["record_type"] == "adaptive_selection"]
    selection_section("Current adaptive selections",
                      sorted((claim for claim in selections if claim["id"] in current),
                             key=_order))
    lines.extend(["## Selection inputs", ""])

    lines.extend(["### Active Forward stages", ""])
    if not inputs["active_stages"]:
        lines.extend(["No active Forward stage is recorded.", ""])
    for entry in inputs["active_stages"]:
        lines.append(
            f"- **{_text(entry['stage'])}** {_code(entry['id'])}: {_text(entry['statement'])}"
        )
    if inputs["active_stages"]:
        lines.append("")

    lines.extend(["### Current developmental states", ""])
    if not inputs["developmental_states"]:
        lines.extend(["No current developmental state is recorded.", ""])
    for entry in inputs["developmental_states"]:
        lines.append(
            f"- {_code(entry['id'])} — {_text(entry['dimension'])}/"
            f"{_text(entry['standing'])} at {_text(entry['stage'])}: {_text(entry['statement'])}"
        )
    if inputs["developmental_states"]:
        lines.append("")

    lines.extend(["### Deferred or rejected alternatives", ""])
    if not inputs["deferred_alternatives"]:
        lines.extend(["No current deferred or rejected alternative is recorded.", ""])
    for entry in inputs["deferred_alternatives"]:
        lines.extend([
            f"- {_code(entry['id'])} — {_text(entry['stage'])}/{_text(entry['standing'])}: "
            f"{_text(entry['statement'])}",
            f"  - Targets: {_text(entry['alternative_to'])}",
            f"  - Reconsider when: {_text(entry['reconsider_when'])}",
        ])
    if inputs["deferred_alternatives"]:
        lines.append("")

    lines.extend(["### Pending owner questions", ""])
    if not inputs["pending_owner_questions"]:
        lines.extend(["No indexed pending owner question.", ""])
    for item in inputs["pending_owner_questions"]:
        lines.append(f"- {_code(item['id'])}: {_text(item['question'])}")
    if inputs["pending_owner_questions"]:
        lines.append("")

    selection_section("Historical adaptive selections",
                      sorted((claim for claim in selections if claim["id"] not in current),
                             key=_order))
    return "\n".join(lines).rstrip() + "\n"


def project_adaptive_view(db_path: Path, *, repository: str, target_ref: str) -> str:
    if not SHA.fullmatch(target_ref):
        raise ValueError("adaptive projection requires an exact indexed Git revision")
    payload = query_knowledge(db_path, repository=repository, target_ref=target_ref,
                              operation="adaptive-context", limit=250, complete=True)
    return render_adaptive_view(payload)
