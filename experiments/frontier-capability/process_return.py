"""Cross-process control on disposable campaign data only. Run with PYTHONPATH=src."""

from pathlib import Path
import subprocess
import sys
from unittest.mock import patch

from closure_check import CallerTest, CampaignService, preflight


def resume(root):
    case = CallerTest()
    case.root = root
    finding = preflight(root, "CMP-RETURN")
    if "evidence prepared" not in finding:
        raise RuntimeError(finding)
    # Deliberately ignore the warning on this throwaway control only.
    result = case.invoke("external_blocker")
    if result.exit_code:
        raise RuntimeError(result.output) from result.exception
    snapshot = CampaignService(root).resume_for_transition()
    print(finding, snapshot.transitions[0].id, snapshot.state.terminal_state.value)


def trial():
    case = CallerTest()
    case.setUp()
    try:
        with patch.object(
            CampaignService, "record_transition", side_effect=TimeoutError
        ):
            first = case.invoke("qualified_pr_ready")
        if not isinstance(first.exception, TimeoutError):
            raise RuntimeError(first.output)
        child = subprocess.check_output(
            [
                sys.executable,
                "-c",
                "from process_return import resume; "
                "from pathlib import Path; import sys; resume(Path(sys.argv[1]))",
                str(case.root),
            ],
            env=child_env(),
            text=True,
        )
        if "TR-AUTO-0001 external_blocker" not in child:
            raise RuntimeError(child)
        print(child.strip())
    finally:
        case.doCleanups()


def child_env():
    import os

    return dict(
        os.environ,
        PYTHONPATH=os.pathsep.join(
            [
                str(Path(__file__).resolve().parent),
                str(Path(__file__).resolve().parents[2] / "src"),
            ]
        ),
    )


if __name__ == "__main__":
    trial()
