"""Tests for the persistent developmental rehearsal prototype."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

REHEARSAL_DIR = (
    Path(__file__).resolve().parents[1]
    / "experiments"
    / "frontier-capability"
    / "decision-rehearsal"
)


def _load_revisit():
    if str(REHEARSAL_DIR) not in sys.path:
        sys.path.insert(0, str(REHEARSAL_DIR))
    spec = importlib.util.spec_from_file_location(
        "revisit", REHEARSAL_DIR / "revisit.py"
    )
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def test_read_only_default_does_not_create_state(tmp_path: Path) -> None:
    revisit = _load_revisit()
    state = tmp_path / "decision-state.json"
    rc = revisit.main(
        ["--state", str(state), "--daily-minutes", "2", "--audit-required", "false"]
    )
    assert rc == 0
    assert not state.exists()


def test_record_keep_reopen_and_ask_lifecycle(tmp_path: Path) -> None:
    revisit = _load_revisit()
    state = tmp_path / "decision-state.json"

    # Initial record: manual (2 min/day <= 4 min threshold)
    revisit.main(
        [
            "--state",
            str(state),
            "--daily-minutes",
            "2",
            "--audit-required",
            "false",
            "--source-hash",
            "aaaa1111bbbb2222",
            "--record",
        ]
    )
    prior = revisit.load_state(state)
    assert prior is not None and prior["choice"] == "manual"

    # Unchanged inputs + same hash -> keep
    keep = revisit.evaluate_revisit(
        revisit.Case("same", 2, False), prior, source_hash="aaaa1111bbbb2222"
    )
    assert keep.status == "keep"

    # Usage rises 2 -> 7 -> reopen (manual -> automate)
    flipped = revisit.evaluate_revisit(
        revisit.Case("rise", 7, False), prior, source_hash="aaaa1111bbbb2222"
    )
    assert flipped.status == "reopen"
    assert flipped.decision.startswith("automate:")

    # Safety override (audit_required=True) keeps manual choice but flags hash drift
    drift = revisit.evaluate_revisit(
        revisit.Case("audit", 7, True), prior, source_hash="cccc3333dddd4444"
    )
    assert drift.status == "reopen"
    assert any("source_hash changed" in r for r in drift.reasons)
    assert drift.decision.startswith("manual:")

    # Missing effort -> ask (never silently carry forward prior decision)
    missing = revisit.evaluate_revisit(
        revisit.Case("unknown", None, False), prior, source_hash="aaaa1111bbbb2222"
    )
    assert missing.status == "ask"
