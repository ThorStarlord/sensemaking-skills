"""Persistent developmental rehearsal: revisit a recorded decision across sessions.

Reuses Case and partner() from decision.py with a single plain JSON state file.
Read-only by default; pass --record to explicitly persist the updated decision.
Synthetic demonstration; establishes no product advantage over ordinary notes.
"""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from decision import Case, partner


@dataclass(frozen=True)
class RevisitResult:
    status: str  # "keep" | "reopen" | "ask"
    decision: str
    reasons: tuple[str, ...]


def _choice_label(verdict: str) -> str:
    return verdict.split(":", 1)[0].strip()


def evaluate_revisit(
    case: Case,
    prior: dict[str, Any] | None = None,
    *,
    source_hash: str | None = None,
) -> RevisitResult:
    """Compare current observations against an optional prior persisted state."""
    verdict = partner(case)
    current_choice = _choice_label(verdict)
    reasons: list[str] = []

    if current_choice == "ask":
        reasons.append("missing required input (daily_minutes or audit_required)")
        return RevisitResult(status="ask", decision=verdict, reasons=tuple(reasons))

    if prior is None:
        return RevisitResult(
            status="reopen",
            decision=verdict,
            reasons=("no prior decision state recorded",),
        )

    prior_choice = prior.get("choice")
    prior_hash = prior.get("source_hash")
    if prior_hash is not None and source_hash is not None and prior_hash != source_hash:
        reasons.append(f"source_hash changed ({prior_hash[:12]} -> {source_hash[:12]})")

    if prior_choice != current_choice:
        reasons.append(f"choice flipped ({prior_choice} -> {current_choice})")

    if reasons:
        return RevisitResult(status="reopen", decision=verdict, reasons=tuple(reasons))

    return RevisitResult(
        status="keep",
        decision=verdict,
        reasons=("prior choice and source hash still hold",),
    )


def load_state(path: Path) -> dict[str, Any] | None:
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def save_state(
    path: Path,
    case: Case,
    result: RevisitResult,
    *,
    source_hash: str | None = None,
) -> None:
    payload: dict[str, Any] = {
        "name": case.name,
        "choice": _choice_label(result.decision),
        "decision": result.decision,
        "assumptions": {
            "daily_minutes": case.daily_minutes,
            "audit_required": case.audit_required,
            "duration_days": case.duration_days,
            "setup_minutes": case.setup_minutes,
        },
        "source_hash": source_hash,
        "last_status": result.status,
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Revisit a persisted decision.")
    parser.add_argument("--state", type=Path, required=True)
    parser.add_argument("--name", default="revisit")
    parser.add_argument("--daily-minutes", type=float, default=None)
    parser.add_argument("--audit-required", choices=["true", "false", "unknown"], default="unknown")
    parser.add_argument("--source-hash", default=None)
    parser.add_argument("--record", action="store_true", help="Write updated state.")
    args = parser.parse_args(argv)

    audit = None if args.audit_required == "unknown" else args.audit_required == "true"
    case = Case(name=args.name, daily_minutes=args.daily_minutes, audit_required=audit)
    prior = load_state(args.state)
    result = evaluate_revisit(case, prior, source_hash=args.source_hash)

    print(f"{result.status.upper()}: {result.decision}")
    for reason in result.reasons:
        print(f"  - {reason}")

    if args.record:
        save_state(args.state, case, result, source_hash=args.source_hash)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
