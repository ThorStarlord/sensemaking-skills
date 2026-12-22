"""Deterministic human-facing Owner Decision & Roadmap Brief.

The brief is a fifth projection of the same indexed continuity records that
back the Forward stage views and the Adaptive view. It reorganizes them for a
human owner: what each upstream stage decided, every explored option with its
consequences and revisit condition, the current roadmap, and the objections and
choice points the owner can act on. It adds no record, ranking or authority;
where a record does not state something, the brief says so instead of
inventing it.
"""
from __future__ import annotations

from pathlib import Path

from .adaptive_selection import adaptive_brief_lines
from .continuity import PENDING, PROFILE, SHA, enrichment_aliases
from .forward_projection import _text, completion_roadmap_lines
from .knowledge_store import query_knowledge

STAGE_TITLES = (
    ("product-definition", "Stage 2 - Product Definition", "What the product is"),
    ("product-design", "Stage 3 - Product Design", "How the product should be experienced"),
    ("product-architecture", "Stage 4 - Product Architecture", "How the product is built"),
    ("development-roadmap", "Stage 5 - Development Roadmap", "What to build next"),
)
_INTENT_STANDING = {
    "direct_owner_statement": "Stated directly by the owner",
    "recorded_ratification": "Recorded in repository documents as owner-ratified",
    "agent_inference": "Inferred by an agent - awaiting owner confirmation",
    "suspected_drift": "Suspected drift - awaiting owner confirmation",
    "unresolved": "Unresolved - awaiting owner confirmation",
}
_STANDING_WORDS = {
    "deferred": "Deferred (kept open)",
    "rejected": "Rejected (closed unless its revisit condition occurs)",
}
_OPEN_STATE = {"proposed", "blocked", "unassessed"}
_DISPOSITION_WORDS = {
    "advance-forward": "advance to the next Forward stage",
    "execute": "carry out construction or verification work",
    "reconsider-alternative": "reopen a previously deferred option",
    "return-upstream": "go back and revise an earlier stage",
    "owner-question": "stop and ask the owner",
}
_NOT_RECORDED = "_Not recorded in the typed records; treat as an open gap._"


def _p(claim: dict) -> dict:
    return claim["attributes"][PROFILE]


def _name(claim: dict) -> str:
    """A readable name from the stable object identity."""
    words = _p(claim)["object_id"].replace("-", " ").strip()
    return words[:1].upper() + words[1:]


def _trace(claim: dict) -> str:
    return f"<sub>Traceable record: `{claim['id']}` (identity only; read the text above).</sub>"


def _bullet(label: str, value: str | None) -> str:
    return f"- **{label}:** {_text(value) if value else _NOT_RECORDED}"


def _reasoning(claim: dict, *, chosen: bool) -> list[str]:
    """Plain-language rationale, when the record carries one (newer records)."""
    rationale = _p(claim).get("rationale")
    if not rationale:
        return []
    definition = _p(claim).get("stage") == "product-definition"
    return [
        _bullet("Fit with owner intent", rationale["intent_fit"]),
        _bullet("How this definition differs (identity, beneficiary or boundary)" if definition
                else "Fit with the Product Definition", rationale["definition_fit"]),
        _bullet("Verified codebase prerequisites and risks", rationale["prerequisites"]),
        _bullet("Why it wins" if chosen else "Why it lost", rationale["comparison"]),
    ]


def _current(payload: dict) -> dict[str, dict]:
    if payload.get("operation") != "continuity-context" or payload.get("truncated") is not False:
        raise ValueError("owner brief requires a complete continuity-context query")
    by_id = {claim["id"]: claim for claim in payload["claims"]}
    if len(by_id) != len(payload["claims"]):
        raise ValueError("duplicate indexed continuity claim identity")
    _LINEAGE.clear()
    _LINEAGE.update({i: (c["statement"], _p(c)) for i, c in by_id.items()})
    ids = set(payload["continuity"]["current_ids"])
    if not ids <= by_id.keys():
        raise ValueError("continuity context omits current records")
    return {i: by_id[i] for i in sorted(ids)}


def _of(current: dict, record_type: str) -> list[dict]:
    rows = [c for c in current.values() if _p(c)["record_type"] == record_type]
    return sorted(rows, key=lambda c: (_p(c)["object_id"], c["id"]))


def _forward(current: dict, stage: str, standings: set[str]) -> list[dict]:
    return [c for c in _of(current, "forward_stage")
            if _p(c)["stage"] == stage and _p(c)["standing"] in standings]


_LINEAGE: dict = {}


def _versions(record_id: str) -> set[str]:
    return enrichment_aliases(_LINEAGE, record_id) if _LINEAGE else {record_id}


def _findings(current: dict, record_id: str) -> list[dict]:
    ids = _versions(record_id)
    return [c for c in _of(current, "developmental_state") if ids & set(_p(c)["consumes"])]


def _divergence_note(current: dict, definition: dict) -> str:
    alternatives = [a for a in _forward(current, "product-definition", {"deferred", "rejected"})
                    if _p(a)["alternative_to"] in _versions(definition["id"])]
    reasoned = [a for a in alternatives if _p(a).get("rationale")]
    if len(reasoned) >= 2:
        return ("- **Divergent exploration:** the chosen definition was compared with distinct"
                " candidate definitions, each argued below in section 2.")
    if not alternatives:
        return ("- **Divergent exploration gap:** no alternative Product Definition is recorded. The"
                " Stage 2 contract asks for two or three genuinely distinct candidates.")
    return ("- **Divergent exploration gap:** fewer than two alternative definitions carry a full"
            " argued comparison. The Stage 2 contract asks for two or three distinct candidates,"
            " each evaluated against owner intent and the codebase.")


def _section_upstream(current: dict, queue: list) -> list[str]:
    lines = ["## 1. Upstream stage choices (Stages 1 -> 4)", "",
             "What each upstream stage actually decided, what it carries forward, what it"
             " deliberately does not claim, and what is still open.", "",
             "### Stage 1 - Owner Intent", ""]
    intents = _of(current, "owner_intent")
    if not intents:
        lines.extend(["No current owner intent is recorded. Every later stage lacks an owner anchor.", ""])
    for standing, heading in _INTENT_STANDING.items():
        rows = [c for c in intents if _p(c)["standing"] == standing]
        if not rows:
            continue
        lines.extend([f"**{heading}:**", ""])
        for claim in rows:
            lines.append(f"- {_text(claim['statement'])}")
            if standing in PENDING:
                lines.append(f"  - Question for the owner: {_text(_p(claim)['ratification_question'])}")
        lines.append("")
    if queue:
        lines.extend(["Open owner questions block treating the inferred items above as decided.", ""])
    for stage, title, question in STAGE_TITLES[:3]:
        lines.extend([f"### {title} - {question}", ""])
        active = _forward(current, stage, {"active"})
        if not active:
            lines.extend(["Not yet decided: no active record exists for this stage.", ""])
            continue
        claim = active[0]
        lines.extend([
            _bullet("Decision", claim["statement"]),
            _bullet("What it carries forward", _p(claim)["effect"]),
            _bullet("What it does not establish (governing assumption)", _p(claim)["claim_ceiling"]),
        ])
        lines.extend(_reasoning(claim, chosen=True))
        if stage == "product-definition":
            lines.append(_divergence_note(current, claim))
        gaps = [f for f in _findings(current, claim["id"]) if _p(f)["standing"] in _OPEN_STATE]
        if gaps:
            lines.append("- **Open gaps:**")
            lines.extend(f"  - {_text(f['statement'])}" for f in gaps)
        else:
            lines.append("- **Open gaps:** none recorded as proposed, blocked or unassessed for this stage.")
        lines.extend(["", _trace(claim), ""])
    return lines


def _changed_inputs(current, claim):
    """Compare only consumed Forward decisions. Enrichments preserve identity."""
    changes = []
    for old in _p(claim)["consumes"]:
        if not old.startswith("stage:"):
            continue
        if old not in _LINEAGE:
            changes.append(_bullet("Missing input", old))
            continue
        _, profile = _LINEAGE[old]
        if profile["standing"] != "active":
            continue
        heads = _forward(current, profile["stage"], {"active"})
        if len(heads) != 1:
            changes.append(_bullet("No unique active replacement", old))
            continue
        new = heads[0]
        if old in _versions(new["id"]):
            continue
        changes.extend([
            _bullet("Changed premise", profile["stage"]),
            _bullet("Current decision", new["statement"]),
            _bullet("Current limit", _p(new)["claim_ceiling"]),
            f"  - Compare `{old}` with `{new['id']}`.",
        ])
        if roadmap := _p(new).get("completion_roadmap"):
            steps = roadmap["horizons"][0]["steps"]
            changes.extend(["**Immediate steps in the revised roadmap**", "",
                            *[f"- {_text(step)}" for step in steps], ""])
    return changes


def _opening(current: dict, queue: list) -> list[str]:
    """Surface the recorded choice without ranking selections or inferring readiness."""
    selections = _of(current, "adaptive_selection")
    if not selections:
        return []
    lines = ["**What to decide next**", ""]
    if queue:
        lines.extend(["Owner questions remain open. Check section 4 before relying on inferred intent.", ""])
    for claim in selections:
        profile = _p(claim)
        changes = _changed_inputs(current, claim)
        if changes:
            lines.extend(["**Review changed premises before reusing this selection.**", "",
                          *changes, "", "Which parts of the prior move still serve the current decision?", ""])
        diagnostic = profile.get("diagnostics")
        if diagnostic:
            winner = diagnostic["competing_moves"][0]
            guard = diagnostic["guardrail"]
            lines.extend([
                _bullet("Recorded recommendation", winner["move"]),
                _bullet("Recorded reason", winner["rationale"]["comparison"]),
                _bullet("Outcome observations recorded", str(diagnostic["outcome_evidence"]["real_outcome_observations"])),
                "- **Immediate alternatives compared for this decision**",
                *[f"  - {_text(move['move'])}" for move in diagnostic["competing_moves"][1:]],
                _bullet("Stop when", guard["condition"]),
                _bullet("Then", guard["response"]),
            ])
        else:
            lines.append(_bullet("Recorded selection", claim["statement"]))
        lines.append(_bullet("Reconsider when", profile["reconsider_when"]))
        lines.append(_bullet("Limit", profile["claim_ceiling"]))
        source = profile["sources"][0]
        revision = source.get("revision")
        location = f"{source['path']} line {source['line']}" + (f" at {revision}" if revision else "")
        lines.extend([_bullet("First cited source", location), ""])
    lines.extend(["Section 2 also compares longer-term roadmap options. See section 4 for objections and section 5 for evidence.", ""])
    return lines


def _section_options(current: dict) -> list[str]:
    lines = ["## 2. All explored options (divergent exploration review)", "",
             "For every decision fork: the chosen option, then every option that was set aside, what"
             " each would have meant, why it is not current, and the plain condition that would"
             " reopen it.", ""]
    for stage, title, question in STAGE_TITLES:
        active = _forward(current, stage, {"active"})
        alternatives = _forward(current, stage, {"deferred", "rejected"})
        lines.extend([f"### {title} - {question}", ""])
        if not active:
            lines.extend(["No chosen option is recorded for this fork.", ""])
            continue
        chosen = active[0]
        lines.extend([
            f"**Chosen: {_text(_name(chosen))}**", "",
            _bullet("What it is", chosen["statement"]),
            _bullet("What you gain", _p(chosen)["effect"]),
            _bullet("What it leaves unproven", _p(chosen)["claim_ceiling"]),
            *_reasoning(chosen, chosen=True),
            "", _trace(chosen), "",
        ])
        if not alternatives:
            lines.extend(["No alternative was recorded for this fork. A single-option fork was not"
                          " explored divergently; treat that as a review gap.", ""])
        for alt in alternatives:
            lines.extend([
                f"**{_STANDING_WORDS[_p(alt)['standing']]}: {_text(_name(alt))}**", "",
                _bullet("What it is", alt["statement"]),
                _bullet("What it would give you", _p(alt)["effect"]),
                _bullet("Current standing", _p(alt)["claim_ceiling"]),
                *_reasoning(alt, chosen=False),
                _bullet("Revisit when", _p(alt)["reconsider_when"]),
                "", _trace(alt), "",
            ])
    selections = _of(current, "adaptive_selection")
    lines.extend(["### Adaptive stage selection - what to do next", ""])
    if not selections:
        lines.extend(["No current Adaptive selection is recorded.", ""])
    for claim in selections:
        profile = _p(claim)
        lines.extend([
            ("**Prior selection under changed premises: " if _changed_inputs(current, claim)
             else "**Chosen: ") + f"{_text(_DISPOSITION_WORDS[profile['disposition']])}"
            f" (target: {_text(profile['target'])})**", "",
            _bullet("Reasoning", claim["statement"]),
            _bullet("What it does", profile["effect"]),
        ])
        if diagnostic := profile.get("diagnostics"):
            for rival in diagnostic["competing_moves"][1:]:
                lines.append(_bullet("Other move considered", rival["move"]))
        else:
            lines.append("- No comparison of competing moves is recorded in the diagnostics.")
        lines.extend([
            _bullet("Revisit when", profile["reconsider_when"]),
            "", _trace(claim), "",
        ])
    return lines


def _section_roadmap(current: dict) -> list[str]:
    lines = ["## 3. Final development roadmap (Stage 5)", ""]
    active = _forward(current, "development-roadmap", {"active"})
    if not active:
        return lines + ["No active roadmap is recorded.", ""]
    roadmap = active[0]
    rejected = _forward(current, "development-roadmap", {"deferred", "rejected"})
    upstream = [c for stage, _, _ in STAGE_TITLES[:3] for c in _forward(current, stage, {"active"})]
    lines.extend([
        _bullet("Next milestone", roadmap["statement"]),
        _bullet("What it unlocks", _p(roadmap)["effect"]),
        "- **Depends on:** " + ("; ".join(_text(_name(c)) for c in upstream
                                          if _versions(c["id"]) & set(_p(roadmap)["consumes"]))
                                or _NOT_RECORDED),
        "- **Explicit non-goals:**",
    ])
    lines.append(f"  - {_text(_p(roadmap)['claim_ceiling'])}")
    lines.extend(f"  - Not: {_text(c['statement'])}" for c in rejected)
    evidence = [c for c in _of(current, "developmental_state")
                if _p(c)["stage"] == "verification" and _p(c)["standing"] in {"observed", "verified"}]
    lines.extend([
        "- **Verification results and limits across the project**",
        "  Passing checks alone cannot establish user benefit. See section 5 for "
        "outcome observations when recorded.",
    ])
    if evidence:
        lines.extend(f"  - {_text(c['statement'])} _Limit:_ {_text(_p(c)['claim_ceiling'])}"
                     for c in evidence)
    else:
        lines.append(f"  - {_NOT_RECORDED}")
    findings = [c for c in _findings(current, roadmap["id"]) if _p(c)["stage"] in {"build", "verification"}]
    lines.append("- **Downstream build and verification results recorded against this roadmap:**")
    if findings:
        lines.extend(f"  - {_text(c['statement'])}" for c in findings)
    else:
        lines.append("  - None yet. Success has not been demonstrated on the milestone itself.")
    lines.extend(["", _trace(roadmap), ""])
    lines.extend(completion_roadmap_lines(_p(roadmap), heading="###"))
    lines.extend(_recommendation(current, roadmap))
    return lines


def _recommendation(current: dict, roadmap: dict) -> list[str]:
    lines = ["### The #1 recommendation right now", ""]
    reasoned = [c for c in _of(current, "adaptive_selection") if _p(c).get("rationale")]
    source = reasoned[0] if reasoned else (roadmap if _p(roadmap).get("rationale") else None)
    if source is None:
        return lines + ["No reasoned recommendation is recorded. The records name a next step but do"
                        " not argue it against owner intent, the Product Definition and the codebase;"
                        " treat that as a gap.", ""]
    if reasoned and _changed_inputs(current, source):
        lines = ["### Prior recommendation pending reassessment", "",
                 "Compare the changed inputs in the opening before adopting this proposal.", ""]
    rationale = _p(source)["rationale"]
    lines.extend([
        _bullet("Recommendation", source["statement"]),
        _bullet("Why it serves owner intent", rationale["intent_fit"]),
        _bullet("How it advances the Product Definition", rationale["definition_fit"]),
        _bullet("What the codebase requires first, and the risks", rationale["prerequisites"]),
        _bullet("Why it beats the other paths", rationale["comparison"]),
        _bullet("What would change this recommendation", _p(source).get("reconsider_when")),
        "",
        ("Record which premises still hold and which require a different move."
         if reasoned and _changed_inputs(current, source)
         else "Approve it, or redirect by choosing any path in section 2."),
        "", _trace(source), "",
    ])
    return lines


def _section_critic(current: dict, queue: list) -> list[str]:
    lines = ["## 4. Independent critic objections and owner choice points", ""]
    reviews = [c for c in _of(current, "developmental_state")
               if _p(c)["stage"] == "review" and "review" in _p(c)["producer"].lower()
               and _p(c)["dimension"] in {"evidence", "adequacy", "architecture", "risk"}]
    lines.extend(["### What independent review found", ""])
    if not reviews:
        lines.append(f"- {_NOT_RECORDED}")
    for claim in reviews:
        lines.append(f"- {_text(claim['statement'])} _Limit:_ {_text(_p(claim)['claim_ceiling'])}")
    lines.extend(["", "### Claims that remain unproven", ""])
    for stage, title, _ in STAGE_TITLES:
        for claim in _forward(current, stage, {"active"}):
            lines.append(f"- {title}: {_text(_p(claim)['claim_ceiling'])}")
    lines.extend(["", "### Decisions you can make", "",
                  "Each line is a plain choice. Saying nothing keeps the current choice.", ""])
    for stage, title, question in STAGE_TITLES:
        active = _forward(current, stage, {"active"})
        if not active:
            continue
        lines.append(f"- **{title} ({question.lower()}):** Keep \"{_text(_name(active[0]))}\"")
        for alt in _forward(current, stage, {"deferred", "rejected"}):
            lines.append(f"  - or Swap Option to \"{_text(_name(alt))}\""
                         f" - sensible if: {_text(_p(alt)['reconsider_when'])}")
        if stage == "development-roadmap":
            lines.append("  - or Adjust Priority: name a different next milestone or reorder the"
                         " roadmap; the agent records it as a new roadmap decision.")
    if queue:
        lines.extend(["", "### Questions waiting for you", ""])
        lines.extend(f"- {_text(item['question'])}" for item in queue)
    else:
        lines.extend(["", "No owner question is currently pending in the records."])
    return lines


def _section_adaptive(current: dict) -> list[str]:
    lines = ["## 5. Adaptive Assessment & Stage-Routing Brief", "",
             "Whether the recent work is compounding toward a complete product, what real"
             " outcome evidence exists, which upstream assumptions and revisit triggers hold, the"
             " stage moves compared, and the condition that stops the next cycle.", ""]
    selections = _of(current, "adaptive_selection")
    if not selections:
        return lines + ["No current Adaptive selection is recorded.", ""]
    for claim in selections:
        profile = _p(claim)
        lines.extend([
            ("**Prior selection under changed premises: " if _changed_inputs(current, claim)
             else "**Selected: ") + f"{_text(_DISPOSITION_WORDS[profile['disposition']])}"
            f" (target: {_text(profile['target'])})**", "",
            _bullet("Selection", claim["statement"]), "",
        ])
        lines.extend(adaptive_brief_lines(profile, heading="###")[2:])
        lines.extend([_trace(claim), ""])
    return lines


def render_owner_brief(payload: dict) -> str:
    current = _current(payload)
    queue = payload["continuity"]["owner_ratification_queue"]
    lines = [
        "# Owner Decision & Roadmap Brief", "",
        f"Repository: **{_text(payload['repository'])}**", "",
        "Generated from the same indexed typed records as the Forward stage views. Do not edit;",
        "regenerate with `sensemaking-skills semantic owner-brief-render`. Where a record does not",
        "state something, this brief says so instead of filling the gap. Nothing here grants",
        "action authority or establishes semantic truth.", "",
        "For sustained work, compare this recorded recommendation with the latest living",
        "development brief and subsequent evidence before acting.", "",
    ]
    lines += _opening(current, queue)
    lines += _section_upstream(current, queue)
    lines += _section_options(current)
    lines += _section_roadmap(current)
    lines += _section_critic(current, queue)
    lines += [""] + _section_adaptive(current)
    return "\n".join(lines).rstrip() + "\n"


def project_owner_brief(db_path: Path, *, repository: str, target_ref: str) -> str:
    if not SHA.fullmatch(target_ref):
        raise ValueError("owner brief requires an exact indexed Git revision")
    payload = query_knowledge(db_path, repository=repository, target_ref=target_ref,
                              operation="continuity-context", limit=250, complete=True)
    return render_owner_brief(payload)
