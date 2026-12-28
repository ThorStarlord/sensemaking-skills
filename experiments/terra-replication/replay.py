"""Print observations only, without manuscript content."""

import json
import sys
from pathlib import Path

from receive import receive


def replay(story):
    summary = {}
    for arm in ["arm01", "arm02", "arm03", "revision"]:
        program = Path(__file__).resolve().parent / arm / "main.py"
        reports = receive(
            program,
            story,
            [] if arm == "arm01" else ["--term", "ledger"],
            arm == "revision",
        )
        if any(r["exit"] or not r["unchanged"] for r in reports.values()):
            raise RuntimeError(f"{arm} failed or altered its disposable target")
        if reports["baseline"] != reports["restored"]:
            raise RuntimeError(f"{arm} did not recover baseline")
        summary[arm] = {}
        for case, r in reports.items():
            output = r["output"]
            row = dict(
                changed_path_visible="chapter_01/scene_03/expression.md" in output,
                characters=len(output),
            )
            if arm == "revision":
                parsed = json.loads(output)
                row.update(
                    changes=len(parsed["changed_files"]),
                    queued=len(parsed["later_scene_review"]),
                )
            summary[arm][case] = row
    return summary


if __name__ == "__main__":
    print(json.dumps(replay(Path(sys.argv[1]).resolve()), indent=2))
