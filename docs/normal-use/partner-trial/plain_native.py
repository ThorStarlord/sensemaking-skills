from yaml import YAMLError

from auteur.beginner.chapter_planning import complete_chapter_plan


def resume(root, command_id, payload):
    """Submit the saved Chapter 2 planning request's response for review."""
    try:
        result = complete_chapter_plan(
            root, 2, command_id=command_id, response_payload=payload
        )
    except (ValueError, TypeError, FileNotFoundError, YAMLError):
        return "invalid"
    return "proposed" if result.status == "proposed" else "invalid"
