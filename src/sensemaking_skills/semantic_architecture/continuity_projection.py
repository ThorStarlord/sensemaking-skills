"""Read-only Markdown projection of indexed, typed owner intent.

The Markdown is a derived view, not an authority surface or communication store.
Repository developmental states remain separate from owner-intent history.
"""
from __future__ import annotations

import re
from pathlib import Path

from .continuity import PENDING, PROFILE, SHA
from .knowledge_store import query_knowledge


def _text(value: str) -> str:
    """Render data literally; prevent Markdown structure and HTML injection."""
    value = value.replace("\r", r"\r").replace("\n", r"\n")
    return re.sub(r"([\\`*_{}\[\]<>#|!~&])", r"\\\1", value)


def _code(value: str) -> str:
    """A literal code span, including source paths containing backticks."""
    delimiter = "`" * (max((len(run) for run in re.findall(r"`+", value)), default=0) + 1)
    return f"{delimiter} {value} {delimiter}" if delimiter != "`" else f"`{value}`"


def render_owner_intent(payload: dict) -> str:
    """Project a complete continuity-context response, without new judgments."""
    if payload.get("operation") != "continuity-context" or payload.get("truncated") is not False:
        raise ValueError("owner intent projection requires a complete continuity-context query")
    claims = payload["claims"]
    by_id = {claim["id"]: claim for claim in claims}
    if len(by_id) != len(claims):
        raise ValueError("duplicate indexed continuity claim identity")
    current_ids = set(payload["continuity"]["current_ids"])
    if not current_ids <= by_id.keys():
        raise ValueError("continuity context omits current records")
    intents = {identifier: claim for identifier, claim in by_id.items()
               if claim["attributes"][PROFILE]["record_type"] == "owner_intent"}
    queue = payload["continuity"]["owner_ratification_queue"]
    questions = {item["id"]: item["question"] for item in queue}
    expected = {identifier: claim["attributes"][PROFILE]["ratification_question"]
                for identifier, claim in intents.items() if identifier in current_ids
                and claim["attributes"][PROFILE]["standing"] in PENDING}
    if len(questions) != len(queue) or questions != expected:
        raise ValueError("continuity ratification queue does not match current owner intent")

    lines = [
        "# Living owner intent", "",
        f"Repository: **{_text(payload['repository'])}**", "",
        "Generated from exact indexed typed continuity records. Do not edit this view.",
        "Update reviewed owner-intent records through the existing Steward lifecycle and regenerate.",
        "Original authority prevails; source attribution is not independent authentication,",
        "and no record, queue item or projection grants action authority.",
        "Missing records mean not assessed, not absent.", "",
        "Repository developmental states are deliberately excluded; they have a separate typed history.",
        "Record IDs, original pinned source revisions and content-addressed evidence identify this view's inputs;",
        "the rendering does not include its own enclosing commit ID.", "",
    ]

    def section(title, records):
        lines.extend([f"## {title}", ""])
        if not records:
            lines.extend(["No indexed records in this section.", ""])
        for identifier, claim in sorted(records.items(), key=lambda pair: (
            pair[1]["attributes"][PROFILE]["object_id"], pair[0],
        )):
            p = claim["attributes"][PROFILE]
            lines.extend([
                f"### {_text(p['object_id'])}", "",
                f"- Record: {_code(identifier)}",
                f"- Role: {_text(p['role'])}; standing: **{_text(p['standing'])}**",
                f"- Statement: {_text(claim['statement'])}",
                f"- Owner attribution: {_text(p['owner_attribution'])}",
                f"- Producer: {_text(p['producer'])}",
                f"- Revises: {_text(p['revises']) if p['revises'] else 'none'}",
                f"- Consumes: {', '.join(_text(i) for i in p['consumes']) or 'none'}",
                "- Pinned original sources:",
            ])
            for pin in p["sources"]:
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
            if p["ratification_question"]:
                lines.append(f"- Recorded question: {_text(p['ratification_question'])}")
            lines.append("")

    section("Current owner intent", {i: c for i, c in intents.items() if i in current_ids})
    lines.extend(["## Pending owner ratification", "",
                  "These questions require owner evidence; no answer is inferred here.", ""])
    if not questions:
        lines.extend(["No indexed pending questions.", ""])
    for identifier, question in sorted(questions.items()):
        lines.append(f"- {_code(identifier)}: {_text(question)}")
    lines.append("")
    section("Historical owner-intent records", {i: c for i, c in intents.items() if i not in current_ids})
    return "\n".join(lines).rstrip() + "\n"


def project_owner_intent(db_path: Path, *, repository: str, target_ref: str) -> str:
    if not SHA.fullmatch(target_ref):
        raise ValueError("owner intent projection requires an exact indexed Git revision")
    payload = query_knowledge(db_path, repository=repository, target_ref=target_ref,
                              operation="continuity-context", limit=250, complete=True)
    return render_owner_intent(payload)
