"""Keep the received supervisor behavior testable without a second checkout."""
import runpy
from pathlib import Path

import pytest

EXPERIMENT = Path(__file__).resolve().parents[1] / "experiments" / "forward-comparison"
review = runpy.run_path(str(EXPERIMENT / "supervise.py"))["review"]
cases = runpy.run_path(str(EXPERIMENT / "replay.py"))["CASES"]


@pytest.mark.parametrize("name", cases)
def test_review_boundaries(name):
    if name == "conflict":
        with pytest.raises(ValueError, match="conflicting"):
            review(cases[name])
        return
    report = review(cases[name])
    attention = report["review"] or report["coverage_gaps"] or report["root_alerts"]
    assert bool(attention) == (name not in ("complete", "prefix"))


def test_safe_receipt_cannot_erase_unresolved_or_disclose_messages():
    earlier, later = cases["later"]
    control = dict(cases["complete"][0], receipt_id="c", final_response="PRIVATE")
    report = review([earlier, earlier, later, control])
    assert "PRIVATE" not in str(report)
    assert [row["receipt_id"] for row in report["review"][0]] == ["a", "b"]
    assert [row["receipt_id"] for row in report["unflagged"]] == ["c"]


def test_same_receipt_cannot_conceal_reversal_or_disagreement():
    first, complete = cases["prefix"]
    with pytest.raises(ValueError, match="regressed"):
        review([complete, first])
    with pytest.raises(ValueError, match="conflicting completed outcomes"):
        review([complete, dict(complete, final_response="different")])


def test_later_progress_resolves_only_its_own_coverage_gap():
    first, complete = cases["prefix"]
    pending = dict(first, notifications=[], status="in_progress")
    assert review([pending, complete])["coverage_gaps"] == []
    assert review([dict(pending, receipt_id="other"), complete])["coverage_gaps"]
