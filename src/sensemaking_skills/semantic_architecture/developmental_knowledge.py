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
