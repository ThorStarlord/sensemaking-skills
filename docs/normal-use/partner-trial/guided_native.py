from pathlib import Path

from yaml import YAMLError

from auteur.beginner.chapter_planning import complete_chapter_plan


def resume(root: Path, command_id: str, payload: dict) -> str:
    """Resume the existing Chapter 2 request, leaving acceptance to the author."""
    try:
        result = complete_chapter_plan(
            root, 2, command_id=command_id, response_payload=payload
        )
    except (ValueError, YAMLError, FileNotFoundError):
        return "invalid"
    return "proposed" if result.status == "proposed" else "invalid"
