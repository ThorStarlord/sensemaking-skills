"""Workspace source-identity navigation, independent of semantic indexing.

Preserve the existing return-code and diagnostic contract; no cache, knowledge
retrieval or new Git authority.
"""
from __future__ import annotations

import os
import re
import subprocess
from pathlib import Path


# Workspace callers rely on return codes and their own diagnostic wording.
# Keep this adapter distinct from the exact-snapshot and guarded-worktree Git
# contracts; moving it does not change their behavior or source authority.
_WORKSPACE_GIT_TIMEOUT = 60
_WORKSPACE_SHA = re.compile(r"[0-9a-f]{40}")


def workspace_git(cwd: Path, *args: str) -> subprocess.CompletedProcess[str]:
    """Read Git with the existing workspace return-code and diagnostic contract."""
    env = {**os.environ, "GIT_TERMINAL_PROMPT": "0", "GIT_OPTIONAL_LOCKS": "0"}
    try:
        return subprocess.run(
            ["git", "-c", "core.fsmonitor=false", *args], cwd=str(cwd), env=env,
            stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8",
            errors="replace", timeout=_WORKSPACE_GIT_TIMEOUT, check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise ValueError("Git is unavailable or did not respond in time") from exc


def workspace_git_text(cwd: Path, *args: str, message: str) -> str:
    proc = workspace_git(cwd, *args)
    if proc.returncode:
        raise ValueError(message)
    return proc.stdout.strip()


def workspace_checkout_root(repo: Path) -> Path:
    top = workspace_git_text(repo, "rev-parse", "--show-toplevel",
                    message=f"not inside a Git working tree: {repo}")
    return Path(top).resolve()


def validate_workspace_ref(ref: str) -> None:
    if not ref or ref.startswith("-") or any(ch.isspace() or ord(ch) < 32 or ord(ch) == 127 for ch in ref):
        raise ValueError("--ref must be a non-empty revision without a leading '-', whitespace or control characters")


def resolve_workspace_commit(root: Path, ref: str) -> str:
    proc = workspace_git(root, "rev-parse", "--verify", "--quiet", "--end-of-options", f"{ref}^{{commit}}")
    sha = proc.stdout.strip()
    if proc.returncode or not _WORKSPACE_SHA.fullmatch(sha):
        raise ValueError(f"--ref {ascii(ref)} does not resolve to a commit in this repository")
    return sha


def unique_workspace_merge_base(root: Path, base_tip_sha: str, sha: str) -> str:
    """Return a unique common ancestor or reject ambiguous/incomplete PR history."""
    merge = workspace_git(root, "merge-base", "--all", base_tip_sha, sha)
    ancestors = [line for line in merge.stdout.splitlines() if line]
    if merge.returncode or len(ancestors) != 1 or not _WORKSPACE_SHA.fullmatch(ancestors[0]):
        raise ValueError(
            "cannot establish a unique PR merge base for the supplied commits; "
            "fetch sufficient Git history or use an explicit --base-ref "
            "without --pr-merge-base"
        )
    return ancestors[0]
