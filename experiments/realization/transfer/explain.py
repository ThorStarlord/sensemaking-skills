"""Read-only source eligibility preview. No line or author claims."""

import json
import runpy
import sys

tool = runpy.run_path(".github/review-ownership/blame-production.py")
path = sys.argv[1]
print(json.dumps({"path": path, "eligible": tool["production_path"](path)}))
