"""Execution identity and framework-drift proof (Phase 6 correction, #122).

The campaign configuration (ADR 0023 §5/§10) is the frozen, hashable set
of every execution-relevant input. The execution machinery in this package
-- verifier, provider, prompt builder, artifact validator, target
materializer -- is FRAMEWORK-GOVERNED: its bytes ship inside the pinned
framework and are therefore bound by ``framework_sha`` (a normative
configuration field and a policy allowlist member) BEFORE execution, not
merely recorded after it. No module here is treated as incidental
infrastructure outside the configuration.

This module checks the resolved HEAD against the framework pin and
requires a Git-reported clean checkout: both the pin-to-worktree diff
and porcelain status (including nonignored untracked files) must be
empty, with the pin rechecked after inspection. HEAD equality already
establishes committed revision identity;
it does not establish working-tree identity.

There is deliberately NO path carve-out in those Git checks. This is
not an independent raw-byte filesystem audit: ignored files and Git's
configured normalization and index semantics remain outside that claim.
The existing trusted-configuration boundary applies.
"""

from __future__ import annotations

import hashlib
import locale
from pathlib import Path

from sensemaking_skills.semantic_architecture.worktree_context import (
    GitReadError,
    guarded_git_text,
    hidden_index_flag_paths,
)

_LOCALE = locale.getpreferredencoding(False)

#: The governed identity of the framework repository whose signed commits
#: and pinned tree are trusted for campaign execution. The runner supplies
#: this to the production verifier and the checkout guard.
TRUSTED_FRAMEWORK_REMOTE = "https://github.com/ThorStarlord/sensemaking-skills.git"

#: The governed GitHub repository for Lane A beta campaign approvals
#: (issue-comment mechanism). Approval provenance must name exactly this
#: repository; the comment verifier refuses anything else.
GOVERNED_GITHUB_REPOSITORY = "ThorStarlord/sensemaking-skills"

#: The minimum GitHub collaborator permission an approval-comment author
#: must hold on the governed repository (admin = repository owner for
#: EXP-0001's designated approver).
GOVERNED_REQUIRED_APPROVER_PERMISSION = "admin"

#: The governed path of the approval document inside signed commits.
GOVERNED_APPROVAL_PATH = "approval.yaml"

#: The governed protected branch (remote-tracking) that signed approval
#: commits must be reachable from.
GOVERNED_PROTECTED_BRANCH = "refs/remotes/origin/main"

#: Modules whose content digests are recorded in the execution record for
#: auditability (the AUTHORIZATION is the framework pin; the digests make
#: the record byte-exact).
_EXECUTION_MODULES: list[str] = [
    "execution_identity.py",
    "production_verifier.py",
    "github_approval.py",
    "conversation_approval.py",
    "target_checkout.py",
    "prompt_builder.py",
    "claude_provider.py",
    "artifact_validator.py",
    "approver-registry.yaml",
]


def checkout_sha(repo_root: Path) -> str:
    """The exact HEAD commit of ``repo_root`` (for the execution record)."""
    try:
        return guarded_git_text(
            repo_root, "rev-parse", "HEAD", disable_filters=False,
            encoding=_LOCALE, errors="strict", timeout=60,
        ).strip()
    except GitReadError as exc:
        raise RuntimeError(f"cannot resolve checkout SHA: {exc.detail}") from exc


def framework_tree_unchanged(pinned_sha: str, repo_root: Path) -> bool:
    """Require the pinned HEAD and a Git-reported clean checkout.

    Keep both the pin-to-worktree comparison and porcelain status: the
    latter also reports staged and nonignored untracked paths. A status
    return code of zero is not by itself evidence of cleanliness.
    Git inspection uses the shared guard with the existing trusted-filter
    policy. Fail closed on a Git read error.
    """
    repo_root = Path(repo_root)
    try:
        if checkout_sha(repo_root) != pinned_sha:
            return False
        guarded_git_text(
            repo_root, "diff", "--quiet", "--no-ext-diff", "--no-textconv",
            pinned_sha, "--", disable_filters=False,
            encoding=_LOCALE, errors="strict", timeout=120,
        )
        status = guarded_git_text(
            repo_root, "status", "--porcelain", "--untracked-files=all",
            disable_filters=False, encoding=_LOCALE, errors="strict", timeout=120,
        )
        if status.strip():
            return False
        # Status and diff do not compare assume-unchanged or skip-worktree entries
        # with the working tree, so their bytes are unverified: not a clean tree.
        if hidden_index_flag_paths(repo_root):
            return False
        # Re-read the pin rather than compare two already equal tree locators.
        # This catches a changed HEAD at the end of inspection; it is not an
        # atomic snapshot or a substitute for the caller\'s checkout isolation.
        return checkout_sha(repo_root) == pinned_sha
    except (GitReadError, RuntimeError, UnicodeError):
        return False


def module_digest(path: Path) -> str:
    """Content SHA-256 of one execution module (exact source bytes)."""
    data = Path(path).read_bytes()
    return hashlib.sha256(data).hexdigest()


def execution_module_digests(package_dir: Path) -> dict[str, str]:
    """name -> content digest for every framework execution module.

    Fails if any expected module is missing: the execution record must
    never silently omit a module that shaped the run.
    """
    package_dir = Path(package_dir)
    digests: dict[str, str] = {}
    missing = []
    for name in _EXECUTION_MODULES:
        path = package_dir / name
        if not path.is_file():
            missing.append(name)
            continue
        digests[name] = module_digest(path)
    if missing:
        raise RuntimeError(
            f"execution modules missing from framework package: {sorted(missing)}"
        )
    return digests
