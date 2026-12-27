"""Run with the target python/sdk/src on PYTHONPATH."""

from deepseek_harness.continuity import SessionCheckpoint
from replay import CASES
from supervise import review


def test_round_trip():
    for name, windows in CASES.items():
        inputs = [SessionCheckpoint.from_dict(data).to_dict() for data in windows]
        if name == "conflict":
            try:
                review(inputs)
            except ValueError as error:
                assert "conflicting" in str(error)
                continue
            raise AssertionError(name)
        result = review(inputs)
        assert bool(result["review"] or result["coverage_gaps"]) == (
            name not in ("complete", "prefix")
        ), name
        if name == "mixed":
            first, second = result["review"][0]
            assert first["starts"] == [[0, 0]] and second["finishes"] == [[2, 0]]
        if name == "abnormal":
            assert "max-tokens" in result["review"][0][0]["issues"]


def test_handoff():
    from replay import window, start, end

    windows = [
        window("A", start),
        window("A", start),
        window("B", end),
        *CASES["abnormal"],
        window("z", start, end),
    ]
    report = review([SessionCheckpoint.from_dict(w).to_dict() for w in windows])
    assert [row["receipt_id"] for group in report["review"] for row in group] == [
        "A",
        "B",
        "a",
    ]
    assert [row["receipt_id"] for row in report["unflagged"]] == ["z"]


def test_later_healthy_window_preserves_prior_alert():
    from deepseek_harness.continuity import RecoveryRecord
    from replay import window, start, end

    initial = SessionCheckpoint.from_dict(window("first", start, end))
    initial.recoveries.append(RecoveryRecord("tool", "PRIVATE_TOOL", "detached"))
    report = review([initial.to_dict(), window("second", start, end)])
    assert report["root_alerts"] == [
        dict(root="root", input=0, issues=["dependency detached"])
    ]
    assert "PRIVATE_TOOL" not in str(report)


if __name__ == "__main__":
    test_round_trip()
    test_handoff()
    test_later_healthy_window_preserves_prior_alert()
    print(f"{len(CASES)} SDK round trips checked")
