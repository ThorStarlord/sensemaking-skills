#!/usr/bin/env python3
"""
Sensemaking Skills CLI: repository diagnosis utilities and durable campaigns.

The CLI preserves the agent-native architecture. Campaign commands expose
mechanically validated durable state; they do not diagnose repositories, choose
responsibilities, rank capabilities, or decide what work should happen next.
"""

from __future__ import annotations

import codecs
import contextlib
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import click

from . import __version__
from .campaign_capability_cli import register_campaign_capability_commands
from .campaign_decision_cli import register_campaign_decision_commands
from .campaign_observability_cli import register_campaign_observability_commands
from .campaign_semantics import CampaignState, ContractError, canonicalize
from .campaigns import (
    ArtifactAdmissionService,
    ArtifactValidationRejectedError,
    ArtifactValidatorError,
    CampaignAlreadyExistsError,
    CampaignIdentityError,
    CampaignIntegrityError,
    CampaignNotInitializedError,
    CampaignService,
    CampaignSnapshot,
    CampaignTransactionError,
    CampaignWorkspaceError,
)
from .semantic_cli import register_semantic_commands
from .organization_cli import register_organization_commands
from .release_cli import register_release_commands
from .strategy_cli import register_strategy_commands
from .decision_journey_cli import register_decision_journey_commands
from .setup_skills import setup_skill_profile as run_setup_skill_profile
from .first_use import prepare_handoff
from .harness_adapters import CANONICAL_HARNESS_TARGETS

CAMPAIGN_INVALID_EXIT = 3
CAMPAIGN_WORKSPACE_EXIT = 4
ARTIFACT_INVALID_EXIT = 5
ARTIFACT_VALIDATOR_EXIT = 6


def _print_version(ctx: click.Context, _param: click.Parameter, value: bool) -> None:
    """Print the version and the executing code's location and commit.

    The version string alone is shared by many commits, so it cannot show
    whether this process runs the code of the checkout being worked on.
    """
    if not value or ctx.resilient_parsing:
        return
    from .code_provenance import code_provenance_lines

    click.echo(f"{ctx.find_root().info_name}, version {__version__}")
    for line in code_provenance_lines():
        click.echo(line)
    ctx.exit()


@click.group()
@click.option(
    "--version", is_flag=True, expose_value=False, is_eager=True, callback=_print_version,
    help="Show the version and the executing code's location and commit, then exit.",
)
def cli():
    """
    Sensemaking Skills: Agent-native repository diagnosis.

    This CLI provides validation, testing, setup, and durable campaign
    operations. For full repository diagnosis, use the agent-native skills in
    skills/.
    """
    pass


def _enum_value(value: Any) -> Any:
    return value.value if value is not None and hasattr(value, "value") else value


def _json_echo(payload: dict[str, Any]) -> None:
    click.echo(json.dumps(payload, sort_keys=True, ensure_ascii=False))


def _campaign_error_code(exc: Exception) -> str:
    if isinstance(exc, ArtifactValidationRejectedError):
        return "ARTIFACT_VALIDATION_REJECTED"
    if isinstance(exc, ArtifactValidatorError):
        return "ARTIFACT_VALIDATOR_ERROR"
    if isinstance(exc, CampaignIntegrityError):
        return "CAMPAIGN_INTEGRITY_ERROR"
    if isinstance(exc, ContractError):
        return "CAMPAIGN_INTEGRITY_ERROR"
    if isinstance(exc, CampaignAlreadyExistsError):
        return "CAMPAIGN_ALREADY_EXISTS"
    if isinstance(exc, CampaignNotInitializedError):
        return "CAMPAIGN_NOT_INITIALIZED"
    if isinstance(exc, CampaignIdentityError):
        return "CAMPAIGN_IDENTITY_ERROR"
    if isinstance(exc, CampaignTransactionError):
        return "CAMPAIGN_TRANSACTION_ERROR"
    return "CAMPAIGN_WORKSPACE_ERROR"


def _campaign_error_exit(exc: Exception) -> int:
    if isinstance(exc, ArtifactValidationRejectedError):
        return ARTIFACT_INVALID_EXIT
    if isinstance(exc, ArtifactValidatorError):
        return ARTIFACT_VALIDATOR_EXIT
    if isinstance(exc, (CampaignIntegrityError, ContractError)):
        return CAMPAIGN_INVALID_EXIT
    return CAMPAIGN_WORKSPACE_EXIT


def _campaign_error_diagnostics(exc: Exception) -> list[str]:
    if isinstance(exc, CampaignIntegrityError):
        return list(exc.diagnostic_codes)
    return []


def _emit_campaign_error(exc: Exception, *, output_json: bool) -> None:
    code = _campaign_error_code(exc)
    diagnostics = _campaign_error_diagnostics(exc)
    payload: dict[str, Any] = {
        "ok": False,
        "code": code,
        "message": str(exc),
        "diagnostics": diagnostics,
    }
    if isinstance(exc, ArtifactValidationRejectedError):
        payload["validation_result"] = exc.validation_result
    if output_json:
        _json_echo(payload)
    else:
        click.echo(f"{code}: {exc}", err=True)
        for diagnostic in diagnostics:
            click.echo(f"  - {diagnostic}", err=True)
        if isinstance(exc, ArtifactValidationRejectedError):
            for error in exc.validation_result.get("errors", []):
                if isinstance(error, dict):
                    error_id = error.get("error_id", "validation_error")
                    message = error.get("message", str(error))
                    click.echo(f"  - {error_id}: {message}", err=True)
    raise click.exceptions.Exit(_campaign_error_exit(exc))


def _status_payload(snapshot: CampaignSnapshot) -> dict[str, Any]:
    state = snapshot.state
    return {
        "ok": True,
        "campaign_id": state.campaign_id,
        "mission": state.mission,
        "schema_version": state.schema_version,
        "status": state.status,
        "current_state": state.current_state,
        "authority": _enum_value(state.authority),
        "terminal_state": _enum_value(state.terminal_state),
        "active_responsibility": (
            canonicalize(state.active_responsibility)
            if state.active_responsibility is not None
            else None
        ),
        "active_uncertainty": (
            canonicalize(state.active_uncertainty)
            if state.active_uncertainty is not None
            else None
        ),
        "transition_count": len(snapshot.transitions),
        "evidence_count": len(snapshot.evidence_refs),
        "evidence_refs": list(snapshot.evidence_refs),
        "has_policy": snapshot.policy is not None,
        "has_handoff": snapshot.handoff is not None,
    }


def _echo_campaign_status(snapshot: CampaignSnapshot, *, heading: str) -> None:
    state = snapshot.state
    click.echo(heading)
    click.echo(f"Campaign: {state.campaign_id}")
    click.echo(f"Mission: {state.mission}")
    click.echo(f"Status: {state.status}")
    click.echo(f"Current state: {state.current_state}")
    click.echo(f"Authority: {_enum_value(state.authority) or 'none'}")
    click.echo(f"Terminal state: {_enum_value(state.terminal_state) or 'none'}")
    if state.active_responsibility is None:
        click.echo("Active responsibility: none")
    else:
        click.echo(
            "Active responsibility: "
            f"{state.active_responsibility.id} - {state.active_responsibility.statement}"
        )
    click.echo(f"Transitions: {len(snapshot.transitions)}")
    click.echo(f"Evidence records: {len(snapshot.evidence_refs)}")
    click.echo(f"Policy: {'present' if snapshot.policy is not None else 'none'}")
    click.echo(f"Handoff: {'present' if snapshot.handoff is not None else 'none'}")


def _history_payload(snapshot: CampaignSnapshot) -> dict[str, Any]:
    return {
        "ok": True,
        "campaign_id": snapshot.state.campaign_id,
        "initial_state": snapshot.trace.initial_state,
        "current_state": snapshot.state.current_state,
        "transition_count": len(snapshot.transitions),
        "transitions": [canonicalize(transition) for transition in snapshot.transitions],
    }


@cli.command()
@click.option(
    "--repo",
    required=True,
    type=click.Path(exists=True, file_okay=False, path_type=Path),
    help="Path to the target repository",
)
@click.option(
    "--output",
    type=click.Path(path_type=Path),
    default=Path("artifacts/sensemaking-handoff"),
    show_default=True,
    help="Output directory for the handoff files",
)
@click.option("--question", default=None, help="Optional first question for the agent")
@click.option(
    "--harness",
    type=click.Choice(CANONICAL_HARNESS_TARGETS),
    default=None,
    help="Restrict installed-Skill discovery to one harness",
)
@click.option(
    "--scope",
    type=click.Choice(["any", "user", "project"]),
    default="any",
    show_default=True,
    help="Restrict installed-Skill discovery by scope",
)
@click.option(
    "--skill-path",
    type=click.Path(path_type=Path),
    default=None,
    help="Explicit installed using-sensemaking Skill directory or SKILL.md",
)
@click.option("--package-skill", is_flag=True, help="Explicitly use the executing package's Skill source without harness installation")
@click.option("--expected-source-ref", default=None, help="Intended full Git commit ID for the Skill")
@click.option("--companion-skill", "companion_skills", multiple=True, help="Inspect an explicitly nominated sibling Skill tree in the selected root (up to five)")
@click.option("--include-skill-source", "portable_skill_source_paths", multiple=True, help="Capture 1..8 explicit Skill Markdown paths in package-mode handoff (128 KiB total)")
@click.option("--resume-from", multiple=True, help="Select a target-relative session receipt (repeat up to five times)")
@click.option("--resume-claim", "resume_claims", multiple=True, help="Select an exact committed .sensemaking/knowledge/PACK.json#CLAIM_ID (up to five)")
@click.option("--resume-source", "resume_sources", multiple=True, help="Capture original committed Markdown or artifacts/history JSON as COMMIT:PATH (up to five, 128 KiB total)")
@click.option("--compare-resume", is_flag=True, help="Compare selected receipt end revisions with sampled target HEAD")
@click.option("--compare-resume-knowledge", is_flag=True, help="Also compare indexed direct neighborhoods of nominated claims")
@click.option("--resume-goal-opportunity-focus", default=None, help="Compare opportunity membership and retained capability routes for one explicitly nominated goal (requires --compare-resume-knowledge)")
@click.option("--resume-capability-opportunity-focus", default=None, help="Compare opportunity origin and prerequisite roles for one explicitly nominated capability (requires --compare-resume-knowledge)")
@click.option("--json", "output_json", is_flag=True)
def handoff(repo, output, question, harness, scope, skill_path, expected_source_ref, companion_skills, resume_from, resume_claims, output_json, package_skill, compare_resume, compare_resume_knowledge, resume_goal_opportunity_focus, resume_capability_opportunity_focus, portable_skill_source_paths, resume_sources):
    """Prepare a first-use or returning handoff to the installed using-sensemaking Skill.

    The command verifies the installed entrypoint Skill, inventories the target
    repository and writes handoff.json and handoff.md. It does not analyze the
    repository or select work; the active agent invokes the Skill.
    """
    try:
        payload = prepare_handoff(
            repo,
            output,
            question=question,
            harness=harness,
            scope=scope,
            skill_path=skill_path,
            expected_source_ref=expected_source_ref,
            companion_skills=companion_skills,
            resume_from=resume_from,
            resume_claims=resume_claims,
            package_skill=package_skill,
            compare_resume=compare_resume,
            compare_resume_knowledge=compare_resume_knowledge,
            resume_goal_opportunity_focus=resume_goal_opportunity_focus,
            resume_capability_opportunity_focus=resume_capability_opportunity_focus,
            portable_skill_source_paths=portable_skill_source_paths,
            resume_sources=resume_sources,
        )
    except (ValueError, OSError) as exc:
        raise click.ClickException(str(exc)) from exc
    if output_json:
        click.echo(json.dumps(payload, sort_keys=True))
        return
    skill = payload["installed_skill"]
    click.echo(f"Handoff: {payload['output']['markdown']}")
    click.echo(f"JSON: {payload['output']['json']}")
    label = "Explicit package Skill source" if package_skill else "Installed Skill"
    click.echo(f"{label}: {skill['skill_dir']} ({skill['currency']})")
    if portable_skill_source_paths:
        click.echo("Next: give handoff.md and/or handoff.json to the receiving agent with target-source access.")
    else:
        click.echo("Next: give the prompt in handoff.md to a coding agent that can load the Skill.")


@cli.command()
@click.option(
    "--repo",
    type=click.Path(exists=True, file_okay=False, path_type=Path),
    help="Path to the target repository",
)
@click.option(
    "--output",
    type=click.Path(path_type=Path),
    default=Path("artifacts/sensemaking-handoff"),
    show_default=True,
    help="Output directory for the handoff files",
)
@click.option("--question", default=None, help="Optional first question for the agent")
@click.option(
    "--harness",
    type=click.Choice(CANONICAL_HARNESS_TARGETS),
    default=None,
    help="Restrict installed-Skill discovery to one harness",
)
@click.option(
    "--scope",
    type=click.Choice(["any", "user", "project"]),
    default="any",
    show_default=True,
    help="Restrict installed-Skill discovery by scope",
)
@click.option(
    "--skill-path",
    type=click.Path(path_type=Path),
    default=None,
    help="Explicit installed using-sensemaking Skill directory or SKILL.md",
)
@click.option("--package-skill", is_flag=True, help="Explicitly use the executing package's Skill source without harness installation")
@click.option("--expected-source-ref", default=None, help="Intended full Git commit ID for the Skill")
@click.option("--companion-skill", "companion_skills", multiple=True, help="Inspect an explicitly nominated sibling Skill tree in the selected root (up to five)")
@click.option("--include-skill-source", "portable_skill_source_paths", multiple=True, help="Capture 1..8 explicit Skill Markdown paths in package-mode handoff (128 KiB total)")
@click.option("--resume-from", multiple=True, help="Select a target-relative session receipt (repeat up to five times)")
@click.option("--resume-claim", "resume_claims", multiple=True, help="Select an exact committed .sensemaking/knowledge/PACK.json#CLAIM_ID (up to five)")
@click.option("--resume-source", "resume_sources", multiple=True, help="Capture original committed Markdown or artifacts/history JSON as COMMIT:PATH (up to five, 128 KiB total)")
@click.option("--compare-resume", is_flag=True, help="Compare selected receipt end revisions with sampled target HEAD")
@click.option("--compare-resume-knowledge", is_flag=True, help="Also compare indexed direct neighborhoods of nominated claims")
@click.option("--resume-goal-opportunity-focus", default=None, help="Compare opportunity membership and retained capability routes for one explicitly nominated goal (requires --compare-resume-knowledge)")
@click.option("--resume-capability-opportunity-focus", default=None, help="Compare opportunity origin and prerequisite roles for one explicitly nominated capability (requires --compare-resume-knowledge)")
@click.option("--json", "output_json", is_flag=True)
def analyze(repo, output, question, harness, scope, skill_path, expected_source_ref, companion_skills, resume_from, resume_claims, output_json, package_skill, compare_resume, compare_resume_knowledge, resume_goal_opportunity_focus, resume_capability_opportunity_focus, portable_skill_source_paths, resume_sources):
    """Compatibility alias for handoff; the CLI does not analyze semantics.

    The stable command name is retained for the Version 1.0 surface. Use
    `handoff` for the preferred command and options.
    """
    if repo is None:
        raise click.UsageError("--repo is required")
    click.echo(
        "note: `analyze` is a compatibility alias for `handoff`; "
        "the CLI does not analyze repository semantics.",
        err=True,
    )
    try:
        payload = prepare_handoff(
            repo,
            output,
            question=question,
            harness=harness,
            scope=scope,
            skill_path=skill_path,
            expected_source_ref=expected_source_ref,
            companion_skills=companion_skills,
            resume_from=resume_from,
            resume_claims=resume_claims,
            package_skill=package_skill,
            compare_resume=compare_resume,
            compare_resume_knowledge=compare_resume_knowledge,
            resume_goal_opportunity_focus=resume_goal_opportunity_focus,
            resume_capability_opportunity_focus=resume_capability_opportunity_focus,
            portable_skill_source_paths=portable_skill_source_paths,
            resume_sources=resume_sources,
        )
    except (ValueError, OSError) as exc:
        raise click.ClickException(str(exc)) from exc
    if output_json:
        click.echo(json.dumps(payload, sort_keys=True))
        return
    skill = payload["installed_skill"]
    click.echo(f"Handoff: {payload['output']['markdown']}")
    click.echo(f"JSON: {payload['output']['json']}")
    label = "Explicit package Skill source" if package_skill else "Installed Skill"
    click.echo(f"{label}: {skill['skill_dir']} ({skill['currency']})")


def _artifact_result_error(artifact_path: Path, message: str, *, validator_error: bool) -> dict[str, Any]:
    """Return the existing unified-validator JSON shape for CLI-level errors."""
    error_id = (
        "unknown.validator.execution_error"
        if validator_error else "unknown.artifact.missing_field"
    )
    return {
        "valid": False,
        "artifact_id": "unknown",
        "artifact_path": str(artifact_path),
        "validator": "validate-and-report.py",
        "errors": [{"error_id": error_id, "error_type": "logic_error" if validator_error else "missing_field",
                    "field": "validator" if validator_error else "artifact", "message": message}],
        "validation_timestamp": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
    }


def _emit_artifact_result(payload: dict[str, Any], *, output_json: bool, exit_code: int) -> None:
    if output_json:
        _json_echo(payload)
    elif exit_code == 0:
        click.echo(f"ARTIFACT_VALID: {payload['artifact_path']}")
    else:
        label = "ARTIFACT_VALIDATOR_ERROR" if exit_code == ARTIFACT_VALIDATOR_EXIT else "ARTIFACT_INVALID"
        click.echo(f"{label}: {payload.get('artifact_path', 'unknown')}", err=True)
        for error in payload.get("errors", []):
            if isinstance(error, dict):
                click.echo(f"  - {error.get('message', error)}", err=True)
    if exit_code:
        raise click.exceptions.Exit(exit_code)


@cli.command()
@click.option(
    "--artifact", type=click.Path(dir_okay=False, path_type=Path), required=True,
    help="Path to artifact to validate",
)
@click.option(
    "--json", "output_json", is_flag=True, help="Output validation results as JSON",
)
@click.option(
    "--repo-root", type=click.Path(file_okay=False, path_type=Path), default=None,
    help="Optional canonical validator checkout override (default: installed runtime)",
)
@click.option(
    "--target-repo", type=click.Path(file_okay=False, path_type=Path), default=None,
    help="Optional target repository that the artifact describes",
)
def validate(artifact: Path, output_json: bool, repo_root: Path | None, target_repo: Path | None) -> None:
    """Validate an artifact through the canonical source validators.

    Resolve the canonical source-checkout or installed-wheel validator runtime
    through the existing Campaign artifact-admission resolver. An explicit
    --repo-root overrides that runtime for development; missing validators fail
    closed with exit code 6.
    """
    artifact_path = artifact.resolve()
    if not artifact_path.is_file():
        payload = _artifact_result_error(
            artifact_path, f"Artifact does not exist or is not a file: {artifact_path}",
            validator_error=False,
        )
        _emit_artifact_result(payload, output_json=output_json, exit_code=ARTIFACT_INVALID_EXIT)
        return

    try:
        # Campaign ingest already resolves the build-derived installed runtime
        # and the exact editable-checkout fallback. Reuse its physical-root
        # validation rather than searching cwd or shipping a second validator.
        validator_root, validator_script = ArtifactAdmissionService._require_framework_root(
            repo_root
        )
    except ArtifactValidatorError as exc:
        payload = _artifact_result_error(
            artifact_path, str(exc), validator_error=True,
        )
        _emit_artifact_result(payload, output_json=output_json, exit_code=ARTIFACT_VALIDATOR_EXIT)
        return

    command = [
        sys.executable, str(validator_script),
        str(artifact_path), "--repo-root", str(validator_root),
    ]
    if target_repo is not None:
        command.extend(["--target-repo", str(target_repo.resolve())])
    try:
        completed = subprocess.run(
            command, cwd=validator_root, capture_output=True, text=True,
            check=False, timeout=120,
        )
        payload = json.loads(completed.stdout)
        if (
            not isinstance(payload, dict)
            or not isinstance(payload.get("valid"), bool)
            or not isinstance(payload.get("errors"), list)
        ):
            raise ValueError("Canonical validator returned an invalid result envelope")
    except (OSError, subprocess.TimeoutExpired, ValueError, json.JSONDecodeError) as exc:
        payload = _artifact_result_error(
            artifact_path, f"Canonical validator execution failed: {exc}", validator_error=True,
        )
        _emit_artifact_result(payload, output_json=output_json, exit_code=ARTIFACT_VALIDATOR_EXIT)
        return

    execution_error = any(
        isinstance(error, dict)
        and str(error.get("error_id", "")).endswith(".validator.execution_error")
        for error in payload["errors"]
    )
    if execution_error or (completed.returncode != 0 and payload["valid"]):
        code = ARTIFACT_VALIDATOR_EXIT
    elif not payload["valid"]:
        code = ARTIFACT_INVALID_EXIT
    else:
        code = 0
    _emit_artifact_result(payload, output_json=output_json, exit_code=code)

@cli.command()
@click.option(
    "--repos",
    type=int,
    default=10,
    help="Number of repositories to test (default: 10)",
)
def test(repos):
    """
    Compatibility-only: print the repository test commands.

    This command does not run a test suite.
    """
    click.echo(f"Running shadow-mode tests with {repos} repositories...")
    click.echo()
    click.echo("To run tests, use:")
    click.echo()
    click.echo("    python scripts/shadow-mode-runner.py")
    click.echo()
    click.echo("Or run the full test suite:")
    click.echo()
    click.echo("    python -m pytest tests/ -v")


@cli.command(name="setup-skills")
@click.option(
    "--target",
    type=click.Choice(
        [
            "agents",
            "generic",
            "claude",
            "codex",
            "opencode",
            "claude-superpowers",
            "all",
            "custom",
        ]
    ),
    default="agents",
    show_default=True,
    help="Explicit harness/discovery target. No harness auto-detection is performed.",
)
@click.option(
    "--scope",
    type=click.Choice(["user", "project"]),
    default="user",
    show_default=True,
    help="Use user/global or project-local discovery roots.",
)
@click.option(
    "--project-root",
    type=click.Path(exists=True, file_okay=False, path_type=Path),
    default=None,
    help="Explicit project root; required with --scope=project for harness targets.",
)
@click.option(
    "--skills-dir",
    type=click.Path(),
    default=None,
    help="Exact custom skills directory (only with --target=custom).",
)
@click.option(
    "--dry-run",
    is_flag=True,
    help="Show what would be done without actually installing",
)
@click.option(
    "--force",
    is_flag=True,
    help="Overwrite existing skills",
)
@click.option(
    "--update",
    is_flag=True,
    help=(
        "Replace installed Skill copies that are unchanged since setup-skills "
        "recorded them in the root's install record and, when run from a Git "
        "checkout, unrecorded copies identical to a committed version of their "
        "Skill. Changed copies and other unrecorded copies still need --force."
    ),
)
@click.option(
    "--profile",
    type=click.Choice(["entrypoint", "full"]),
    default=None,
    help=(
        "Install a dependency-closed profile: entrypoint (the public entrypoint and "
        "the Skills its repository-understanding path needs) or full (every packaged "
        "Skill). Omitted: full."
    ),
)
@click.option(
    "--include",
    "include",
    multiple=True,
    help=(
        "Add a named add-on to the selected profile, for example product-management. "
        "Repeatable; additive only, never removes a Skill."
    ),
)
@click.option(
    "--verbose",
    "-v",
    is_flag=True,
    help="Print detailed output",
)
def setup_skills(
    target,
    scope,
    project_root,
    skills_dir,
    dry_run,
    force,
    update,
    profile,
    include,
    verbose,
):
    """
    Install exact packaged Skill trees to explicitly selected harness roots.

    Examples:
        sensemaking-skills setup-skills --target claude
        sensemaking-skills setup-skills --target codex
        sensemaking-skills setup-skills --target opencode
        sensemaking-skills setup-skills --target generic
        sensemaking-skills setup-skills --target claude --scope project --project-root .
        sensemaking-skills setup-skills --target claude --profile entrypoint
        sensemaking-skills setup-skills --target claude --profile entrypoint --include product-management

    The command maps an explicit target/scope to a documented filesystem root.
    It does not detect the active harness, select a Skill, invoke a Skill, or
    grant execution authority. It reports which active workflows have their
    required Skills installed in that root; that is installation availability,
    not liveness and not execution authorization.

    Each root keeps an install record (.sensemaking-skills-install.json) of the
    trees setup-skills wrote or verified there, so a later run can tell a copy
    that is only outdated from one that changed after installation.
    """
    success = run_setup_skill_profile(
        target=target,
        scope=scope,
        project_root=project_root,
        skills_dir=skills_dir,
        dry_run=dry_run,
        force=force,
        update=update,
        verbose=verbose,
        profile=profile,
        include=include,
    )

    if not success:
        sys.exit(1)


@cli.command(name="skill-compat")
@click.option("--target", type=click.Choice(["agents", "generic", "claude", "codex", "opencode", "custom"]),
              default="claude", show_default=True, help="Harness root to inspect.")
@click.option("--scope", type=click.Choice(["user", "project"]), default="user", show_default=True)
@click.option("--project-root", type=click.Path(exists=True, file_okay=False, path_type=Path), default=None)
@click.option("--skills-dir", type=click.Path(), default=None, help="Exact root (only with --target=custom).")
@click.option("--skill", "skills", multiple=True, help="Skill to check (repeatable). Default: using-sensemaking.")
@click.option("--json", "as_json", is_flag=True, help="Emit JSON.")
def skill_compat(target, scope, project_root, skills_dir, skills, as_json):
    """Fail loudly when installed Skills and this CLI come from different revisions.

    Run it before relying on CLI commands named by an installed Skill. A
    user-scope root is shared by every project on the machine: updating it from
    one checkout changes the Skills all other projects load. Prefer
    --scope project for a project that pins its own CLI revision.
    """
    from .setup_skills import SkillsSetupError, check_skill_compatibility

    try:
        report = check_skill_compatibility(
            target=target, scope=scope, skills_dir=skills_dir, project_root=project_root,
            skills=tuple(skills) or ("using-sensemaking",),
        )
    except SkillsSetupError as exc:
        raise click.ClickException(str(exc)) from exc
    if as_json:
        click.echo(json.dumps(report, indent=2, sort_keys=True))
    else:
        for row in report["results"]:
            click.echo(f"{row['state'].upper()}: {row['skill']} at {row['root']}"
                       f" (installed from {row['installed_from_commit'] or 'unknown commit'})")
    if not report["compatible"]:
        scope_args = (f"--target {target} --scope {scope}"
                      + (f" --project-root {project_root}" if project_root else "")
                      + (f" --skills-dir {skills_dir}" if skills_dir else ""))
        click.echo(
            "ERROR: installed Skills do not match this CLI ("
            f"{report['cli_skill_source']}). Skill instructions may name commands this CLI lacks.\n"
            "Fix one of:\n"
            f"  1. Reinstall Skills from this CLI:  sensemaking-skills setup-skills {scope_args} --update\n"
            "  2. Upgrade this CLI to the Skills' revision:  python -m pip install -e <checkout at that commit>\n"
            "A user-scope root is shared by all projects; use --scope project to isolate one project.",
            err=True,
        )
        sys.exit(1)


_CAMPAIGN_VISIBLE_COMMANDS = frozenset({
    "init",
    "ingest",
    "status",
    "validate",
    "advance",
    "capability-outcome",
    "defer",
    "close",
    "inspect",
    "resume-profile",
    "working-context",
    "advanced",
})


class _CampaignRootGroup(click.Group):
    """Progressively disclose the durable Campaign kernel.

    Secondary commands remain addressable at their historical root paths for
    compatibility, but root help/completion presents only the normal kernel.
    """

    def list_commands(self, ctx):
        return [
            name
            for name in super().list_commands(ctx)
            if name in _CAMPAIGN_VISIBLE_COMMANDS
        ]


@cli.group(cls=_CampaignRootGroup)
def campaign():
    """Operate the small durable Campaign kernel without semantic routing."""
    pass


@campaign.group(name="advanced")
def campaign_advanced():
    """Secondary inspection, lineage, portability, strategy, and compatibility surfaces."""
    pass


@campaign.command(name="init")
@click.option(
    "--workspace",
    required=True,
    type=click.Path(path_type=Path),
    help="Campaign workspace directory to create",
)
@click.option("--campaign-id", required=True, help="Durable campaign identifier")
@click.option("--mission", required=True, help="Owner/agent supplied campaign mission")
@click.option(
    "--state",
    "initial_state",
    default="initialized",
    show_default=True,
    help="Initial durable state label; no semantic meaning is inferred",
)
@click.option(
    "--target-repo",
    type=click.Path(exists=True, file_okay=False, path_type=Path),
    default=None,
    help="Optional target repository; workspace must be outside it",
)
@click.option("--json", "output_json", is_flag=True, help="Emit JSON")
def campaign_init(
    workspace: Path,
    campaign_id: str,
    mission: str,
    initial_state: str,
    target_repo: Path | None,
    output_json: bool,
):
    """Create a campaign from explicitly supplied state; infer nothing."""
    state = CampaignState(
        campaign_id=campaign_id,
        mission=mission,
        status="active",
        current_state=initial_state,
    )
    try:
        snapshot = CampaignService(workspace, target_repo=target_repo).initialize(state)
    except (CampaignWorkspaceError, ContractError) as exc:
        _emit_campaign_error(exc, output_json=output_json)

    if output_json:
        payload = _status_payload(snapshot)
        payload["code"] = "CAMPAIGN_INITIALIZED"
        _json_echo(payload)
    else:
        _echo_campaign_status(snapshot, heading="CAMPAIGN_INITIALIZED")


@campaign.command(name="ingest")
@click.option(
    "--workspace",
    required=True,
    type=click.Path(path_type=Path),
    help="Existing campaign workspace",
)
@click.option(
    "--artifact",
    required=True,
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    help="Artifact file to validate and admit",
)
@click.option(
    "--framework-root",
    required=False,
    default=None,
    type=click.Path(exists=True, file_okay=False, path_type=Path),
    help=(
        "Optional Sensemaking source-checkout override for validator development; "
        "the installed canonical validator runtime is used by default"
    ),
)
@click.option(
    "--target-repo",
    type=click.Path(exists=True, file_okay=False, path_type=Path),
    default=None,
    help="Repository the artifact is about, for target-aware validators",
)
@click.option(
    "--probe-report",
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    default=None,
    help="Explicit same-episode Probe Engine report for brief validation",
)
@click.option("--json", "output_json", is_flag=True, help="Emit JSON")
def campaign_ingest(
    workspace: Path,
    artifact: Path,
    framework_root: Path | None,
    target_repo: Path | None,
    probe_report: Path | None,
    output_json: bool,
):
    """Canonically validate exact artifact bytes, then admit them as evidence."""
    try:
        result = ArtifactAdmissionService(workspace).admit(
            artifact,
            framework_root=framework_root,
            target_repo=target_repo,
            probe_report=probe_report,
        )
    except (CampaignWorkspaceError, ContractError) as exc:
        _emit_campaign_error(exc, output_json=output_json)

    payload = {
        "ok": True,
        "code": "ARTIFACT_ADMITTED",
        "artifact_id": result.artifact_id,
        "artifact_ref": result.artifact_ref,
        "admission_ref": result.admission_ref,
        "artifact_sha256": result.artifact_sha256,
        "validator": result.admission.validator,
        "validation_timestamp": result.admission.validation_timestamp,
        "router_sha256": result.admission.router_sha256,
        "validator_sha256": result.admission.validator_sha256,
    }
    if output_json:
        _json_echo(payload)
    else:
        click.echo("ARTIFACT_ADMITTED")
        click.echo(f"Artifact ID: {result.artifact_id}")
        click.echo(f"Artifact ref: {result.artifact_ref}")
        click.echo(f"Admission ref: {result.admission_ref}")
        click.echo(f"Artifact SHA-256: {result.artifact_sha256}")
        click.echo(f"Validator: {result.admission.validator}")


@campaign.command(name="status")
@click.option(
    "--workspace",
    required=True,
    type=click.Path(path_type=Path),
    help="Existing campaign workspace",
)
@click.option("--json", "output_json", is_flag=True, help="Emit JSON")
def campaign_status(workspace: Path, output_json: bool):
    """Orient from durable state without treating read access as continuation authority."""
    try:
        service = CampaignService(workspace)
        result, snapshot = service.inspect()
        transactions = service.store.inspect_lifecycle_transactions()
    except (CampaignWorkspaceError, ContractError) as exc:
        _emit_campaign_error(exc, output_json=output_json)

    blocking_transactions = [
        item for item in transactions if item["status"] in {"pending", "invalid"}
    ]
    continuation_safe = result.valid and not blocking_transactions
    diagnostics = [
        {"code": diagnostic.code, "detail": diagnostic.detail}
        for diagnostic in result.diagnostics
    ]
    if output_json:
        payload = _status_payload(snapshot)
        payload.update(
            {
                "ok": True,
                "code": (
                    "CAMPAIGN_STATUS"
                    if continuation_safe
                    else "CAMPAIGN_STATUS_WITH_DIAGNOSTICS"
                ),
                "continuation_safe": continuation_safe,
                "diagnostics": diagnostics,
                "blocking_lifecycle_transactions": blocking_transactions,
                "explicit_limit": (
                    "Status is read-only orientation. continuation_safe=false "
                    "means strict resume/mutation still requires resolving the "
                    "reported integrity or transaction condition."
                ),
            }
        )
        _json_echo(payload)
    else:
        _echo_campaign_status(
            snapshot,
            heading=(
                "CAMPAIGN_STATUS"
                if continuation_safe
                else "CAMPAIGN_STATUS_WITH_DIAGNOSTICS"
            ),
        )
        if not continuation_safe:
            click.echo("Continuation safe: false")
            for diagnostic in result.diagnostics:
                click.echo(f"  {diagnostic.code}: {diagnostic.detail}")
            for item in blocking_transactions:
                click.echo(
                    f"  transaction {item.get('name')}: {item.get('status')} "
                    f"{', '.join(item.get('diagnostics', ())) }"
                )


@campaign.command(name="validate")
@click.option(
    "--workspace",
    required=True,
    type=click.Path(path_type=Path),
    help="Existing campaign workspace",
)
@click.option("--json", "output_json", is_flag=True, help="Emit JSON")
def campaign_validate(workspace: Path, output_json: bool):
    """Validate durable reconstruction and return a stable exit code."""
    try:
        result = CampaignService(workspace).validate()
    except (CampaignWorkspaceError, ContractError) as exc:
        _emit_campaign_error(exc, output_json=output_json)

    diagnostics = [
        {"code": diagnostic.code, "detail": diagnostic.detail}
        for diagnostic in result.diagnostics
    ]
    code = "CAMPAIGN_VALID" if result.valid else "CAMPAIGN_INVALID"
    if output_json:
        _json_echo(
            {
                "ok": result.valid,
                "valid": result.valid,
                "code": code,
                "diagnostics": diagnostics,
            }
        )
    else:
        click.echo(code)
        for diagnostic in result.diagnostics:
            click.echo(f"  {diagnostic.code}: {diagnostic.detail}")

    if not result.valid:
        raise click.exceptions.Exit(CAMPAIGN_INVALID_EXIT)


@campaign.command(name="history")
@click.option(
    "--workspace",
    required=True,
    type=click.Path(path_type=Path),
    help="Existing campaign workspace",
)
@click.option("--json", "output_json", is_flag=True, help="Emit JSON")
def campaign_history(workspace: Path, output_json: bool):
    """Show trace-defined transition history; never infer a next action."""
    try:
        snapshot = CampaignService(workspace).resume()
    except (CampaignWorkspaceError, ContractError) as exc:
        _emit_campaign_error(exc, output_json=output_json)

    if output_json:
        payload = _history_payload(snapshot)
        payload["code"] = "CAMPAIGN_HISTORY"
        _json_echo(payload)
        return

    click.echo("CAMPAIGN_HISTORY")
    click.echo(f"Campaign: {snapshot.state.campaign_id}")
    click.echo(f"Initial state: {snapshot.trace.initial_state or 'unknown'}")
    click.echo(f"Current state: {snapshot.state.current_state}")
    click.echo(f"Transitions: {len(snapshot.transitions)}")
    for transition in snapshot.transitions:
        click.echo()
        click.echo(f"{transition.id}: {transition.from_state} -> {transition.to_state}")
        click.echo(f"Decision: {transition.decision}")
        if transition.evidence:
            click.echo("Evidence:")
            for evidence in transition.evidence:
                click.echo(f"  - {evidence}")
        else:
            click.echo("Evidence: none")
        click.echo(
            "Next responsibility: "
            f"{transition.next_responsibility or 'none'}"
        )
        click.echo(
            "Terminal state: "
            f"{_enum_value(transition.terminal_state) or 'none'}"
        )


register_campaign_capability_commands(
    campaign,
    emit_error=_emit_campaign_error,
    json_echo=_json_echo,
)

register_campaign_decision_commands(
    campaign,
    emit_error=_emit_campaign_error,
    status_payload=_status_payload,
    json_echo=_json_echo,
    echo_status=_echo_campaign_status,
)

register_campaign_observability_commands(
    campaign,
    emit_error=_emit_campaign_error,
    json_echo=_json_echo,
)

# Progressive disclosure only: keep historical root command paths callable for
# compatibility while making `campaign advanced` the discoverable home for
# every non-kernel Campaign surface. No command semantics or authority change.
for _campaign_name, _campaign_command in list(campaign.commands.items()):
    if _campaign_name not in _CAMPAIGN_VISIBLE_COMMANDS:
        campaign_advanced.add_command(_campaign_command, name=_campaign_name)

register_semantic_commands(cli)
register_organization_commands(cli)
register_release_commands(cli)
register_strategy_commands(cli)
register_decision_journey_commands(cli)


_ASCII_ESCAPE = "sensemaking_ascii_escape"


def _ascii_escape(error: UnicodeError) -> tuple[str, int]:
    """Write each character the stream cannot encode as a JSON-compatible escape."""
    if not isinstance(error, UnicodeEncodeError):
        raise error
    escapes = []
    for char in error.object[error.start:error.end]:
        code = ord(char)
        if code > 0xFFFF:
            code -= 0x10000
            escapes.append(f"\\u{0xD800 + (code >> 10):04x}\\u{0xDC00 + (code & 0x3FF):04x}")
        else:
            escapes.append(f"\\u{code:04x}")
    return "".join(escapes), error.end


def _escape_unencodable_output() -> None:
    """Keep console output from failing on a code page that cannot encode it.

    Redirected output on Windows uses the legacy code page, so Campaign text such
    as an arrow raised UnicodeEncodeError after the command had already written
    its state. Characters the stream can encode are written unchanged; the rest
    become escapes that remain valid inside JSON string values.
    """
    codecs.register_error(_ASCII_ESCAPE, _ascii_escape)
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is not None:
            with contextlib.suppress(ValueError, OSError):
                reconfigure(errors=_ASCII_ESCAPE)


def main():
    """Entry point for CLI."""
    _escape_unencodable_output()
    try:
        cli()
    except KeyboardInterrupt:
        click.echo("\nInterrupted by user", err=True)
        sys.exit(130)
    except Exception as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
