"""Read-only CLI surface map classifying semantic subcommands by role (Subsystem 2).

Solves CLI discoverability across ~55 flat commands without breaking backward compatibility
or hiding existing commands.
"""

from __future__ import annotations

from typing import Any

CORE_CONTINUITY_COMMANDS = frozenset({
    "continuity-init",
    "continuity-reconcile-check",
    "responsibility-render",
    "responsibility-query",
    "responsibility-impact",
    "responsibility-add",
    "responsibility-transition",
    "knowledge-lesson-add",
    "knowledge-lesson-revise",
    "knowledge-lesson-audit",
    "adaptive-supersede-draft",
    "cli-map",
    "continuity-status",
})

STEWARD_AND_PROJECTION_COMMANDS = frozenset({
    "knowledge-build",
    "knowledge-orient",
    "knowledge-query",
    "knowledge-recheck",
    "knowledge-audit",
    "continuity-prepare",
    "continuity-compact",
    "continuity-render",
    "forward-render",
    "adaptive-render",
    "owner-brief-render",
    "workspace-query",
    "workspace-changes",
})


def build_cli_surface_map(
    command_names: list[str],
    command_help: dict[str, str] | None = None,
) -> dict[str, Any]:
    """Classify registered semantic CLI commands into Core, Steward/Projections, and Specialized."""
    core: list[str] = []
    steward: list[str] = []
    specialized: list[str] = []

    unique_names = sorted(set(command_names))
    for name in unique_names:
        if name in CORE_CONTINUITY_COMMANDS:
            core.append(name)
        elif name in STEWARD_AND_PROJECTION_COMMANDS:
            steward.append(name)
        else:
            specialized.append(name)

    payload: dict[str, Any] = {
        "code": "SEMANTIC_CLI_SURFACE_MAPPED",
        "total_commands": len(core) + len(steward) + len(specialized),
        "tiers": {
            "core_continuity": core,
            "steward_and_projections": steward,
            "specialized_or_domain": specialized,
        },
        "action_authorized": False,
        "semantic_truth_established": False,
    }
    if command_help is not None:
        payload["descriptions"] = {
            name: command_help.get(name, "").strip()
            for name in unique_names
        }
    return payload

