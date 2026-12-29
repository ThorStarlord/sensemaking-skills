"""A returning maintainer can see why one file qualifies without invoking Git blame."""

import json
import subprocess
import sys

for path, expected in [
    ("apps/desktop/src/client/WelcomePage.tsx", True),
    ("apps/desktop/src/client/WelcomePage.test.tsx", False),
]:
    result = json.loads(subprocess.check_output([sys.executable, "explain.py", path]))
    if result["eligible"] != expected or result["path"] != path:
        raise SystemExit("incorrect path eligibility")
