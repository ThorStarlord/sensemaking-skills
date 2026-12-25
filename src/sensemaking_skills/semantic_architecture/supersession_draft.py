"""Read-only helper to draft a schema-valid superseding Adaptive Selection findings payload.

Eliminates manual JSON key guesswork (verdict, move, intent_fit, guardrail, consumes)
when superseding an active adaptive_selection record after expiration by success or pivot.
"""

from __future__ import annotations

import copy
import json
from pathlib import Path
from typing import Any


def find_latest_adaptive_claim(knowledge_dir: Path) -> tuple[str, dict[str, Any]]:
    """Locate the most recent adaptive_selection claim across .sensemaking/knowledge/*.json."""
    if not knowledge_dir.exists():
        raise ValueError(f"knowledge directory not found: {knowledge_dir}")

    claims_by_id: dict[str, dict[str, Any]] = {}
    superseded_ids: set[str] = set()
    for pack_path in sorted(knowledge_dir.glob("*.json")):
        pack = json.loads(pack_path.read_text(encoding="utf-8"))
        for claim in pack.get("claims", []):
            profile = claim.get("attributes", {}).get("continuity_v1", {})
            if profile.get("record_type") == "adaptive_selection":
                cid = claim["id"]
                claims_by_id[cid] = copy.deepcopy(profile)
                prev = profile.get("previous_state")
                if isinstance(prev, str) and prev:
                    superseded_ids.add(prev)

    active_ids = sorted(set(claims_by_id) - superseded_ids)
    if not active_ids:
        raise ValueError(f"no active adaptive_selection record found in {knowledge_dir}")
    active_id = active_ids[-1]
    return active_id, claims_by_id[active_id]


def build_adaptive_supersession_draft(
    repo_root: Path,
    *,
    statement: str,
    effect: str,
    reconsider_when: str,
    move: str,
    evidence_path: str,
    evidence_quotes: list[str] | None = None,
    verdict: str = "compounding",
) -> dict[str, Any]:
    """Compile a ready-to-review findings array for `semantic continuity-prepare`."""
    root = repo_root.resolve()
    if verdict not in {"compounding", "hard-gains", "mixed"}:
        raise ValueError(f"invalid reality_check verdict {verdict!r}; expected compounding, hard-gains, or mixed")

    ev_file = root / evidence_path
    if not ev_file.exists():
        raise ValueError(f"evidence file not found: {ev_file}")
    if evidence_quotes:
        quotes = [q.strip() for q in evidence_quotes if q.strip()]
    else:
        lines = [ln.strip() for ln in ev_file.read_text(encoding="utf-8").splitlines() if ln.strip() and not ln.strip().startswith("#")]
        quotes = lines[:2]
    if not quotes:
        raise ValueError(f"no non-heading evidence lines found in {ev_file}")

    active_id, draft = find_latest_adaptive_claim(root / ".sensemaking" / "knowledge")
    draft["previous_state"] = active_id
    draft["statement"] = statement.strip()
    draft["effect"] = effect.strip()
    draft["reconsider_when"] = reconsider_when.strip()
    draft["sources"] = [{"path": evidence_path, "quote": q, "pin_kind": "file"} for q in quotes]
    draft["diagnostics"]["reality_check"]["verdict"] = verdict
    if draft["diagnostics"].get("competing_moves"):
        draft["diagnostics"]["competing_moves"][0]["move"] = move.strip()

    return {
        "code": "SEMANTIC_ADAPTIVE_SUPERSESSION_DRAFTED",
        "previous_adaptive_id": active_id,
        "findings": [draft],
        "action_authorized": False,
        "semantic_truth_established": False,
    }
