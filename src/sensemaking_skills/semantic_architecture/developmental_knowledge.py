"""Lightweight, fail-closed helpers for Living Developmental Knowledge (docs/developmental-knowledge.md)."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

LESSON_STATUSES = frozenset({"active", "revised", "superseded", "delayed_observation"})
LESSON_HEADING_RE = re.compile(r"^##\s+Lesson\s+(\d+)\s+—\s+", re.MULTILINE)

DEFAULT_HEADER = """# Living Developmental Knowledge

*What we have learned through developing this repository that a subsequent agent needs to understand in order to develop it intelligently.*

This is a **low-churn causal-lesson log**, not a status tracker or changelog.
"""


def _require_nonempty(value: str, field: str) -> str:
    cleaned = value.strip()
    if not cleaned:
        raise ValueError(f"developmental knowledge lesson requires non-empty {field}")
    return cleaned


def next_lesson_number(text: str) -> int:
    numbers = [int(m.group(1)) for m in LESSON_HEADING_RE.finditer(text)]
    return (max(numbers) + 1) if numbers else 1


def format_lesson_entry(
    *,
    number: int,
    title: str,
    status: str,
    prior_understanding: str,
    observed_surprise: str,
    causal_explanation: str,
    newly_enabled: str,
    transferable_insight: str,
    open_question: str,
    related_records: str,
) -> str:
    if status not in LESSON_STATUSES:
        raise ValueError(
            f"invalid lesson status {status!r}; expected one of {sorted(LESSON_STATUSES)}"
        )
    title_c = _require_nonempty(title, "title")
    prior_c = _require_nonempty(prior_understanding, "prior_understanding")
    obs_c = _require_nonempty(observed_surprise, "observed_surprise")
    causal_c = _require_nonempty(causal_explanation, "causal_explanation")
    enabled_c = _require_nonempty(newly_enabled, "newly_enabled")
    transfer_c = _require_nonempty(transferable_insight, "transferable_insight")
    open_c = _require_nonempty(open_question, "open_question")
    related_c = _require_nonempty(related_records, "related_records")

    return (
        f"\n---\n\n"
        f"## Lesson {number} — {title_c}\n\n"
        f"- **Status:** `{status}`\n"
        f"- **Prior understanding:** {prior_c}\n"
        f"- **Observed surprise:** {obs_c}\n"
        f"- **Causal explanation:** {causal_c}\n"
        f"- **Product consequence & newly enabled possibility:** {enabled_c}\n"
        f"- **Transferable insight:** {transfer_c}\n"
        f"- **Open question:** {open_c}\n"
        f"- **Related records:** {related_c}\n"
    )


def append_knowledge_lesson(
    knowledge_path: Path,
    *,
    title: str,
    status: str = "active",
    prior_understanding: str,
    observed_surprise: str,
    causal_explanation: str,
    newly_enabled: str,
    transferable_insight: str,
    open_question: str,
    related_records: str,
) -> dict[str, Any]:
    """Validate and append a structured causal lesson to docs/developmental-knowledge.md."""
    existing = (
        knowledge_path.read_text(encoding="utf-8")
        if knowledge_path.exists()
        else DEFAULT_HEADER
    )
    number = next_lesson_number(existing)
    entry = format_lesson_entry(
        number=number,
        title=title,
        status=status,
        prior_understanding=prior_understanding,
        observed_surprise=observed_surprise,
        causal_explanation=causal_explanation,
        newly_enabled=newly_enabled,
        transferable_insight=transferable_insight,
        open_question=open_question,
        related_records=related_records,
    )
    knowledge_path.parent.mkdir(parents=True, exist_ok=True)
    updated = existing.rstrip() + "\n" + entry
    knowledge_path.write_text(updated, encoding="utf-8")
    return {
        "code": "SEMANTIC_KNOWLEDGE_LESSON_ADDED",
        "path": str(knowledge_path),
        "lesson_number": number,
        "title": title.strip(),
        "status": status,
        "action_authorized": False,
        "semantic_truth_established": False,
    }


def revise_knowledge_lesson(
    knowledge_path: Path,
    *,
    lesson_number: int,
    status: str = "revised",
    revision_note: str,
    causal_explanation: str | None = None,
    newly_enabled: str | None = None,
    open_question: str | None = None,
) -> dict[str, Any]:
    """Revise an existing lesson's status and fields in place while preserving Prior understanding."""
    if not knowledge_path.exists():
        raise ValueError(f"developmental knowledge file not found: {knowledge_path}")
    if status not in LESSON_STATUSES:
        raise ValueError(
            f"invalid lesson status {status!r}; expected one of {sorted(LESSON_STATUSES)}"
        )
    note_c = _require_nonempty(revision_note, "revision_note")

    text = knowledge_path.read_text(encoding="utf-8")
    pattern = re.compile(
        rf"(^##\s+Lesson\s+{lesson_number}\s+—\s+.*?)(?=^---\s*$|^##\s+Lesson\s+\d+\s+—|\Z)",
        re.MULTILINE | re.DOTALL,
    )
    match = pattern.search(text)
    if not match:
        raise ValueError(f"Lesson {lesson_number} not found in {knowledge_path}")

    block = match.group(1)
    if re.search(r"^- \*\*Status:\*\*\s*`[^`]+`", block, re.MULTILINE):
        block = re.sub(
            r"^- \*\*Status:\*\*\s*`[^`]+`",
            f"- **Status:** `{status}`",
            block,
            count=1,
            flags=re.MULTILINE,
        )
    else:
        block = re.sub(
            r"(^##\s+Lesson\s+\d+\s+—\s+[^\n]+\n\n?)",
            rf"\1- **Status:** `{status}`\n",
            block,
            count=1,
            flags=re.MULTILINE,
        )

    if causal_explanation is not None:
        c_val = _require_nonempty(causal_explanation, "causal_explanation")
        block = re.sub(
            r"^- \*\*Causal explanation:\*\*.*$",
            f"- **Causal explanation:** {c_val}",
            block,
            count=1,
            flags=re.MULTILINE,
        )
    if newly_enabled is not None:
        e_val = _require_nonempty(newly_enabled, "newly_enabled")
        block = re.sub(
            r"^- \*\*Product consequence & newly enabled possibility:\*\*.*$",
            f"- **Product consequence & newly enabled possibility:** {e_val}",
            block,
            count=1,
            flags=re.MULTILINE,
        )
    if open_question is not None:
        q_val = _require_nonempty(open_question, "open_question")
        block = re.sub(
            r"^- \*\*Open question:\*\*.*$",
            f"- **Open question:** {q_val}",
            block,
            count=1,
            flags=re.MULTILINE,
        )

    block = block.rstrip() + f"\n- **Revision note:** {note_c}\n\n"
    updated = text[: match.start(1)] + block + text[match.end(1) :]
    knowledge_path.write_text(updated, encoding="utf-8")

    return {
        "code": "SEMANTIC_KNOWLEDGE_LESSON_REVISED",
        "path": str(knowledge_path),
        "lesson_number": lesson_number,
        "status": status,
        "revision_note": note_c,
        "action_authorized": False,
        "semantic_truth_established": False,
    }


def summarize_knowledge_lessons(knowledge_path: Path) -> dict[str, Any]:
    """Audit Living Developmental Knowledge: counts by status, open questions, and delayed observations."""
    if not knowledge_path.exists():
        raise ValueError(f"developmental knowledge file not found: {knowledge_path}")

    text = knowledge_path.read_text(encoding="utf-8")
    sections = re.split(r"(?=^##\s+Lesson\s+\d+\s+—\s+)", text, flags=re.MULTILINE)
    lessons: list[dict[str, Any]] = []
    counts_by_status: dict[str, int] = {}
    delayed_observations: list[dict[str, Any]] = []

    for sec in sections:
        h_match = re.match(r"^##\s+Lesson\s+(\d+)\s+—\s+(.+)$", sec, re.MULTILINE)
        if not h_match:
            continue
        num = int(h_match.group(1))
        title = h_match.group(2).strip()
        s_match = re.search(r"^- \*\*Status:\*\*\s*`([^`]+)`", sec, re.MULTILINE)
        status = s_match.group(1).strip() if s_match else "untagged"
        q_match = re.search(r"^- \*\*Open question:\*\*\s*(.+)$", sec, re.MULTILINE)
        open_q = q_match.group(1).strip() if q_match else ""

        counts_by_status[status] = counts_by_status.get(status, 0) + 1
        entry = {
            "lesson_number": num,
            "title": title,
            "status": status,
            "open_question": open_q,
        }
        lessons.append(entry)
        if status == "delayed_observation":
            delayed_observations.append(entry)

    non_superseded_count = sum(v for k, v in counts_by_status.items() if k != "superseded")
    return {
        "code": "SEMANTIC_KNOWLEDGE_LESSONS_AUDITED",
        "path": str(knowledge_path),
        "total_lessons": len(lessons),
        "counts_by_status": counts_by_status,
        "delayed_observations": delayed_observations,
        "lessons": lessons,
        "compression_advised": non_superseded_count >= 10,
        "action_authorized": False,
        "semantic_truth_established": False,
    }


