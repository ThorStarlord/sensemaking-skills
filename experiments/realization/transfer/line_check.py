"""Verify the original classifier against real shipped code."""

from pathlib import Path
import runpy

tool = runpy.run_path(".github/review-ownership/blame-production.py")
path = Path("apps/desktop/src/client/WelcomePage.tsx")
if not tool["production_path"](str(path)) or not tool["code_lines"](
    str(path), path.read_text()
):
    raise SystemExit("no production lines detected")
