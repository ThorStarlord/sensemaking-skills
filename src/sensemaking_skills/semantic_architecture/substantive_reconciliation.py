"""Read-only substantive reconciliation check across continuity surfaces (Wave 2: P0 #7-#8).

Detects semantic/substantive drift that file-hash checks miss, such as:
- Active Adaptive Selection or Forward Roadmap targeting already fulfilled/retired responsibilities
  (expiration by successful completion).
- Orphaned responsibility IDs referenced in active selections or Living Developmental Knowledge.
- Missing linkage between docs/development-brief.md and docs/developmental-knowledge.md.

This check is a read-only mechanical aid; it never mutates files, infers authority,
or establishes semantic truth.
"""

from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path
from typing import Any

from ..development_brief import BEGIN, split

RESP_ID_RE = re.compile(r"\b[A-Z][A-Z0-9]*-\d{3}\b")
ACTIVE_STATEMENT_RE = re.compile(r"^- Statement:\s*(.+)$", re.MULTILINE)
LESSON_STATUS_RE = re.compile(r"^- \*\*Status:\*\*\s*`([^`]+)`", re.MULTILINE)
EXPIRED_STATES = frozenset({"fulfilled", "retired"})


def _completed_merge(root: Path, brief: Path) -> str | None:
    """Check only an explicit next action against local first-parent history."""
    if not brief.is_file() or not (root / ".git").exists():
        return None
    text = brief.read_text(encoding="utf-8")
    if BEGIN in text:
        try:
            _, text, _ = split(text)
        except ValueError:
            return None  # Ambiguous boundaries belong to the brief checker.
    match = re.search(
        r"^\*\*Next use and recovery\.\*\* +Merge PR #(\d+)\b",
        text, re.MULTILINE | re.IGNORECASE,
    )
    if not match:
        return None
    number = match[1]
    try:
        subjects = subprocess.check_output(
            ["git", "-C", str(root), "log", "--first-parent", "-256", "--format=%s"],
            stderr=subprocess.DEVNULL, encoding="utf-8", errors="replace", timeout=5,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    pattern = rf"^Merge pull request #{number} from |\(#{number}\)$"
    return number if re.search(pattern, subjects, re.MULTILINE) else None


def _extract_first_statement(path: Path) -> str:
    if not path.exists():
        return ""
    text = path.read_text(encoding="utf-8")
    match = ACTIVE_STATEMENT_RE.search(text)
    return match.group(1).strip() if match else ""


def check_substantive_reconciliation(
    repo_root: Path,
    *,
    register_rel: str = ".sensemaking/register/developmental-responsibilities.json",
    adaptive_rel: str = "docs/adaptive-stage-selection.md",
    roadmap_rel: str = "docs/forward/development-roadmap.md",
    brief_rel: str = "docs/development-brief.md",
    knowledge_rel: str = "docs/developmental-knowledge.md",
) -> dict[str, Any]:
    """Run read-only substantive reconciliation checks across all continuity surfaces."""
    root = repo_root.resolve()
    register_path = root / register_rel
    adaptive_path = root / adaptive_rel
    roadmap_path = root / roadmap_rel
    brief_path = root / brief_rel
    knowledge_path = root / knowledge_rel

    if not register_path.exists():
        raise ValueError(f"Responsibility Register not found: {register_path}")

    reg_data = json.loads(register_path.read_text(encoding="utf-8"))
    resp_by_id: dict[str, dict[str, Any]] = {
        r["id"]: r for r in reg_data.get("responsibilities", []) if isinstance(r, dict) and "id" in r
    }
    trans_ids: set[str] = {
        t["id"] for t in reg_data.get("transitions", []) if isinstance(t, dict) and "id" in t
    }
    latest_tr_by_resp: dict[str, str] = {}
    for t in reg_data.get("transitions", []):
        if isinstance(t, dict) and "responsibility_id" in t and "id" in t:
            latest_tr_by_resp[t["responsibility_id"]] = t["id"]

    findings: list[dict[str, str]] = []
    advisories: list[dict[str, str]] = []

    # 1. Check active Adaptive Selection & Forward Roadmap statements against register states
    knowledge_dir = root / ".sensemaking" / "knowledge"
    has_knowledge_packs = knowledge_dir.is_dir() and any(knowledge_dir.glob("*.json"))
    for label, path in (("adaptive-stage-selection", adaptive_path), ("development-roadmap", roadmap_path)):
        if not path.exists():
            if has_knowledge_packs:
                findings.append({
                    "kind": "missing_surface",
                    "surface": label,
                    "message": f"Expected continuity projection not found: {path.relative_to(root)}",
                })
            else:
                advisories.append({
                    "kind": "optional_surface_absent",
                    "surface": label,
                    "message": f"Optional Forward/Adaptive projection not present on lightweight continuity-init repo: {path.relative_to(root)}",
                })
            continue
        statement = _extract_first_statement(path)
        for rid in sorted(set(RESP_ID_RE.findall(statement))):
            if rid in trans_ids:
                continue
            if rid not in resp_by_id:
                findings.append({
                    "kind": "orphaned_responsibility_id",
                    "surface": label,
                    "responsibility_id": rid,
                    "message": f"Active {label} statement references unknown responsibility ID {rid}.",
                })
            else:
                state = resp_by_id[rid].get("lifecycle_state", "")
                if state in EXPIRED_STATES:
                    findings.append({
                        "kind": "expiration_by_success",
                        "surface": label,
                        "responsibility_id": rid,
                        "lifecycle_state": state,
                        "message": (
                            f"Active {label} statement still targets {rid}, which is already '{state}' "
                            f"in the Responsibility Register (possible expiration by successful completion)."
                        ),
                    })
                elif state == "exercised":
                    advisories.append({
                        "kind": "active_target_already_exercised",
                        "surface": label,
                        "responsibility_id": rid,
                        "lifecycle_state": state,
                        "latest_transition": latest_tr_by_resp.get(rid, ""),
                        "message": (
                            f"Active {label} statement targets {rid}, which is already 'exercised' "
                            f"(latest: {latest_tr_by_resp.get(rid, 'none')}); verify whether a specific "
                            f"developmental move has already completed."
                        ),
                    })

    merged = _completed_merge(root, brief_path)
    if merged:
        advisories.append({
            "kind": "review_completed_merge",
            "surface": "development-brief",
            "message": f"PR #{merged} appears in local history. Recheck the next move and any revert.",
        })

    # 2. Check Living Developmental Knowledge presence, statuses, and orphaned IDs
    knowledge_summary: dict[str, Any] = {
        "exists": knowledge_path.exists(),
        "lesson_statuses": [],
    }
    if knowledge_path.exists():
        k_text = knowledge_path.read_text(encoding="utf-8")
        knowledge_summary["lesson_statuses"] = LESSON_STATUS_RE.findall(k_text)
        for rid in sorted(set(RESP_ID_RE.findall(k_text))):
            if rid not in resp_by_id and rid not in trans_ids:
                findings.append({
                    "kind": "orphaned_responsibility_id",
                    "surface": "developmental-knowledge",
                    "responsibility_id": rid,
                    "message": f"Living Developmental Knowledge references unknown responsibility ID {rid}.",
                })
        # Check that development-brief.md links to docs/developmental-knowledge.md
        if brief_path.exists():
            brief_text = brief_path.read_text(encoding="utf-8")
            if "developmental-knowledge.md" not in brief_text:
                findings.append({
                    "kind": "unlinked_developmental_knowledge",
                    "surface": "development-brief",
                    "message": "docs/development-brief.md does not link to docs/developmental-knowledge.md.",
                })

    return {
        "code": "SEMANTIC_SUBSTANTIVE_RECONCILIATION_CHECKED",
        "repo_root": str(root),
        "responsibility_count": len(resp_by_id),
        "knowledge_summary": knowledge_summary,
        "checked_scope": [
            "explicit responsibility ID references in active Adaptive/Roadmap statements",
            "expiration-by-success against fulfilled/retired register states",
            "non-blocking advisories when active targets are already in 'exercised' state",
            "orphaned IDs in active selections and Living Developmental Knowledge",
            "development-brief.md linkage to docs/developmental-knowledge.md",
        ],
        "unassessed_scope": [
            "merge advice beyond explicit next actions and 256 local first-parent subjects, including reverts",
            "natural-language references to completed work without explicit responsibility IDs (e.g. 3b0cae0 baseline)",
            "completed developmental moves within still-open responsibilities",
            "substantive semantic truth or strategic adequacy (requires agent judgment)",
        ],
        "findings": findings,
        "advisories": advisories,
        "clean": len(findings) == 0,
        "action_authorized": False,
        "semantic_truth_established": False,
    }
