import json
from pathlib import Path

from host_agent import load_host_agent_request, validate_host_agent_response


def resume(request_path: Path, response_path: Path) -> str:
    """Check a saved exchange against the current request without modifying it."""
    try:
        request = load_host_agent_request(request_path)
        try:
            raw = response_path.read_text(encoding="utf-8")
        except FileNotFoundError:
            return "missing"
        validate_host_agent_response(request, json.loads(raw))
    except (OSError, ValueError, TypeError, AttributeError, RecursionError):
        return "invalid"
    return "ready"
