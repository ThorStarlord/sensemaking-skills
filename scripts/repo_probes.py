"""Deterministic repository probes for repo-sensemaker.

Pure probe functions: git subprocess reads and filesystem traversal only,
plus one best-effort read-only `pytest --collect-only` subprocess (bounded
timeout, never raising) to count collected test cases for like-for-like
"N tests" comparisons. Every function returns plain dicts safe for YAML
serialization. The only write path is sync_skills(), which copies
repo skills into an installed skills root and must be invoked explicitly.
"""

from __future__ import annotations

import hashlib
import os
import re
import shutil
import subprocess
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Sequence

try:
    from probe_relationships import relationships  # scripts/ on sys.path (CLI)
except ImportError:  # imported as scripts.repo_probes from tests
    from scripts.probe_relationships import relationships


def _git(repo_root: Path, *args: str) -> str:
    """Run a read-only git command; return stdout stripped ('' on failure)."""
    proc = _git_result(repo_root, *args)
    return proc.stdout.strip() if proc is not None else ""


def _git_result(repo_root: Path, *args: str) -> "subprocess.CompletedProcess[str] | None":
    """Run a read-only git command; None on subprocess failure/timeout.

    Distinct from an empty stdout: callers that need to distinguish
    "measured clean" from "could not measure" (e.g. context_entropy, issue
    #173) must use this instead of _git(), which collapses both to ''.
    """
    try:
        return subprocess.run(
            ["git", "-C", str(repo_root), *args],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            cwd=str(repo_root),
            timeout=30,
        )
    except (subprocess.SubprocessError, OSError):
        return None


def git_state(repo_root: Path) -> Dict[str, object]:
    """Branch, head, and working-tree volume counts (verified, not documented)."""
    if _git(repo_root, "rev-parse", "--is-inside-work-tree") != "true":
        return {
            "is_git_repo": False,
            "branch": None,
            "head_sha": None,
            "head_message": None,
            "tracked_file_count": 0,
            "untracked_file_count": 0,
            "ignored_present_entry_count": 0,
            "ignored_status_measured": False,
            "dirty_file_count": 0,
        }

    branch = _git(repo_root, "symbolic-ref", "--short", "HEAD") or None
    head_sha = _git(repo_root, "rev-parse", "--short", "HEAD") or None
    head_message = _git(repo_root, "log", "-1", "--pretty=%s") or None

    tracked = _git(repo_root, "ls-files").splitlines()
    untracked = _git(repo_root, "ls-files", "--others", "--exclude-standard").splitlines()
    untracked = [f for f in untracked if not Path(f).name.startswith("probe-report")]
    # The ignored-status call is the one most likely to time out on a
    # sprawling target (auteur: ~10k ignored root JSONs). Failure here is
    # recorded explicitly so context_entropy can report "unmeasured" instead
    # of a false clean reading (issue #173 / evidence-rules Rule 9).
    ignored_proc = _git_result(repo_root, "status", "--porcelain=v1", "--ignored")
    ignored_present = ignored_proc.stdout.splitlines() if ignored_proc is not None else []
    ignored_status_measured = ignored_proc is not None
    porcelain = _git(repo_root, "status", "--porcelain=v1").splitlines()
    dirty = sum(1 for line in porcelain if not line.startswith("??"))

    return {
        "is_git_repo": True,
        "branch": branch,
        "head_sha": head_sha,
        "head_message": head_message,
        "tracked_file_count": len(tracked),
        "untracked_file_count": len(untracked),
        "ignored_present_entry_count": sum(1 for line in ignored_present if line.startswith("!!")),
        "ignored_status_measured": ignored_status_measured,
        "dirty_file_count": dirty,
    }


def churn(repo_root: Path, commits: int = 50) -> Dict[str, object]:
    """Last-N-commit change frequency: descriptive signal, not a forecast."""
    subjects = _git(repo_root, "log", f"-{commits}", "--pretty=%s").splitlines()
    if not subjects:
        return {"commits_scanned": 0, "changed_files_last_n": 0, "top_changed_files": []}

    files = _git(repo_root, "log", f"-{commits}", "--pretty=format:", "--name-only").splitlines()
    counts = Counter(f for f in files if f and not f.startswith("docs/"))
    return {
        "commits_scanned": len(subjects),
        "changed_files_last_n": len(counts),
        "top_changed_files": [name for name, _ in counts.most_common(5)],
    }


CI_FILE_CANDIDATES = (
    ".gitlab-ci.yml",
    ".circleci/config.yml",
)
CI_TOKEN_RE = re.compile(r"(?<![\w./])scripts/[\w./-]+\.py|\bpytest\b")
README_TOKEN_RE = re.compile(r"(?<![\w./])scripts/[\w./-]+\.py")


def _ci_texts(repo_root: Path) -> List[str]:
    texts: List[str] = []
    workflows_dir = repo_root / ".github" / "workflows"
    if workflows_dir.is_dir():
        for p in sorted(workflows_dir.glob("*.y*ml")):
            try:
                texts.append(p.read_text(encoding="utf-8", errors="replace"))
            except OSError:
                pass
    for candidate in CI_FILE_CANDIDATES:
        path = repo_root / candidate
        if path.is_file():
            try:
                texts.append(path.read_text(encoding="utf-8", errors="replace"))
            except OSError:
                pass
    return texts


def ci_enforcement(repo_root: Path) -> Dict[str, object]:
    """Compare README-declared verification entrypoints against CI run steps."""
    readme = repo_root / "README.md"
    declared: List[str] = []
    if readme.is_file():
        try:
            text = readme.read_text(encoding="utf-8", errors="replace")
        except OSError:
            text = ""
        declared = list(dict.fromkeys(README_TOKEN_RE.findall(text)))

    enforced: List[str] = []
    for ci_text in _ci_texts(repo_root):
        lines = ci_text.splitlines()
        for i, line in enumerate(lines):
            stripped = line.strip()
            if not stripped.lstrip("- ").startswith("run:"):
                continue
            run_line = stripped.lstrip("- ")
            payload_lines = [run_line[len("run:"):]]
            if run_line.rstrip().rstrip("+-").endswith(("|", ">")):
                base_indent = len(line) - len(line.lstrip())
                for cont in lines[i + 1 :]:
                    if not cont.strip():
                        continue
                    if len(cont) - len(cont.lstrip()) <= base_indent:
                        break
                    payload_lines.append(cont)
            for payload in payload_lines:
                enforced.extend(CI_TOKEN_RE.findall(payload))
    enforced = list(dict.fromkeys(enforced))

    declared_in_ci = [check for check in declared if check in enforced]

    if not declared:
        vg = 0.0
        notes = "no declared verification entrypoints found in README"
    elif not enforced:
        vg = 1.0
        notes = "no CI run steps found; all declared checks unenforced"
    else:
        vg = round(1 - len(declared_in_ci) / len(declared), 2)
        notes = "" if vg == 0.0 else "declared-but-unenforced checks detected"

    return {
        "declared_checks": declared,
        "enforced_checks": enforced,
        "declared_in_ci": declared_in_ci,
        "vg": vg,
        "notes": notes,
    }


_BLOAT_DIRS = {".venv", "venv", "node_modules", "build", "dist", ".git", "__pycache__", ".mypy_cache", ".pytest_cache"}


def context_entropy(repo_root: Path) -> Dict[str, object]:
    """Ratio of untracked+ignored-present volume to tracked volume.

    Failure mode (evidence-rules Rule 9 / issue #173): when the
    `git status --ignored` call fails or times out (e.g. a target with tens
    of thousands of ignored files), the metric is unmeasured -- ce is None,
    never a false clean 0.0 that would mask the sprawl the metric exists to
    detect. The report validator accepts ce: null.
    """
    state = git_state(repo_root)
    tracked = state["tracked_file_count"]
    if tracked == 0:
        return {
            "tracked_volume": 0,
            "untracked_volume": state["untracked_file_count"],
            "ignored_present_volume": state["ignored_present_entry_count"],
            "ce": 0.0,
            "notes": "no tracked files; entropy undefined",
        }
    if state.get("ignored_status_measured") is False:
        return {
            "tracked_volume": tracked,
            "untracked_volume": state["untracked_file_count"],
            "ignored_present_volume": state["ignored_present_entry_count"],
            "ce": None,
            "notes": "git status --ignored failed or timed out; context entropy unmeasured",
        }
    untracked = state["untracked_file_count"]
    ignored = state["ignored_present_entry_count"]
    ce = round((untracked + ignored) / tracked, 2)
    return {
        "tracked_volume": tracked,
        "untracked_volume": untracked,
        "ignored_present_volume": ignored,
        "ce": ce,
        "notes": f"untracked+ignored ({untracked + ignored}) / tracked ({tracked})",
    }


def _collect_test_case_count(repo_root: Path) -> Optional[int]:
    """Best-effort `pytest --collect-only -q` test case count.

    Returns the number of collected tests, or None when pytest is unavailable,
    the collection fails, or the run times out. Never raises: a probe must
    never crash on a target whose test suite does not collect cleanly
    (e.g. missing deps, import errors). The count is a like-for-like basis
    for comparing a README's "N tests" claim (see evidence-rules Rule 8).
    """
    try:
        proc = subprocess.run(
            ["python", "-m", "pytest", "--collect-only", "-q", "-p", "no:cacheprovider"],
            cwd=str(repo_root),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=120,
        )
    except (subprocess.SubprocessError, OSError):
        return None
    if proc.returncode != 0:
        return None
    match = re.search(r"(\d+)\s+tests?\s+collected", proc.stdout + "\n" + proc.stderr)
    return int(match.group(1)) if match else None


def test_collection(repo_root: Path) -> Dict[str, object]:
    """Count test files, best-effort collected test cases, and pytest config."""
    count = 0
    tracked = _git(repo_root, "ls-files").splitlines()
    if tracked:
        for rel in tracked:
            name = Path(rel).name
            if name.endswith(".py") and (name.startswith("test_") or name.endswith("_test.py")):
                parts = Path(rel).parts[:-1]
                if any(part in _BLOAT_DIRS for part in parts):
                    continue
                count += 1
    else:
        for path in repo_root.rglob("*"):
            try:
                relative_parts = list(path.relative_to(repo_root).parts)[:-1]
            except ValueError:
                continue
            if any(part in _BLOAT_DIRS for part in relative_parts):
                continue
            if path.is_file() and path.name.endswith(".py") and (path.name.startswith("test_") or path.name.endswith("_test.py")):
                count += 1
    pyproject = repo_root / "pyproject.toml"
    config_present = "[tool.pytest" in pyproject.read_text(encoding="utf-8", errors="replace") if pyproject.is_file() else False
    if not config_present:
        config_present = (repo_root / "pytest.ini").is_file() or (repo_root / "setup.cfg").is_file()
    markers = ""
    if pyproject.is_file():
        match = re.search(r"markers\s*=\s*\[([^\]]*)\]", pyproject.read_text(encoding="utf-8", errors="replace"))
        if match:
            markers = match.group(1)
    return {
        "test_file_count": count,
        "test_case_count": _collect_test_case_count(repo_root),
        "pytest_config_present": config_present,
        "markers_declared": markers.strip(),
    }


def _fixtures_regressions_exclusions(repo_root: Path) -> List[str]:
    """Validator names excluded from fixture coverage per REGRESSIONS.yaml.

    The validator harness (scripts/test-validators.py) documents deliberate
    coverage exclusions in `tests/fixtures/REGRESSIONS.yaml` under
    `excluded_validators` (each with a reason: repo-wide meta-validators,
    dynamic run-log validators, dispatchers). The probe honors the same
    convention so it never reports a documented exclusion as a missing
    fixture (issue #173/#174). Deterministic read; no subprocess.
    """
    path = repo_root / "tests" / "fixtures" / "REGRESSIONS.yaml"
    if not path.is_file():
        return []
    try:
        import yaml
        data = yaml.safe_load(path.read_text(encoding="utf-8", errors="replace"))
    except Exception:
        return []
    if not isinstance(data, dict):
        return []
    excluded = data.get("excluded_validators", [])
    names: List[str] = []
    if isinstance(excluded, list):
        for entry in excluded:
            name = entry.get("validator") if isinstance(entry, dict) else entry
            if isinstance(name, str):
                names.append(name)
    return names


def fixtures_coverage(repo_root: Path) -> Dict[str, object]:
    """Coverage of validate-*.py scripts by tests/fixtures/<name>/{valid,invalid}.

    Two documented conventions are honored (issue #173/#174):
    - `tests/fixtures/valid-only.txt`: validators listed here are covered with
      `valid/` alone (repo-wide validators with unsatisfiable negative
      fixtures, auteur commit 9994238).
    - `tests/fixtures/REGRESSIONS.yaml` `excluded_validators`: the harness's
      own documented exclusions (dynamic/meta validators) are reported in
      `excluded_by_convention` and never listed as missing; they count as
      covered because the repo's own gate treats them as such.
    Without either marker the metric is unchanged.
    """
    scripts_dir = repo_root / "scripts"
    validators = sorted(
        p.name[:-3]
        for p in scripts_dir.glob("validate-*.py")
        if p.name not in ("validate-and-record.py", "validate-and-report.py")
    )
    valid_only: List[str] = []
    marker = repo_root / "tests" / "fixtures" / "valid-only.txt"
    if marker.is_file():
        for raw in marker.read_text(encoding="utf-8", errors="replace").splitlines():
            name = raw.split("#", 1)[0].strip()
            if name and name in validators and name not in valid_only:
                valid_only.append(name)
    excluded_by_convention = [
        n for n in _fixtures_regressions_exclusions(repo_root) if n in validators
    ]
    covered: List[str] = []
    missing: List[str] = []
    for name in validators:
        base = repo_root / "tests" / "fixtures" / name
        if (base / "valid").is_dir() and (base / "invalid").is_dir():
            covered.append(name)
        elif name in valid_only and (base / "valid").is_dir():
            covered.append(name)
        elif name in excluded_by_convention:
            continue
        else:
            missing.append(name)
    total = len(validators)
    effective_covered = len(covered) + len(excluded_by_convention)
    return {
        "total_validators": total,
        "covered_validators": len(covered),
        "missing_fixtures": missing,
        "coverage": round(effective_covered / total, 2) if total else 0.0,
        "valid_only": valid_only,
        "excluded_by_convention": excluded_by_convention,
    }


def _read_bytes(path: Path) -> bytes | None:
    """Read raw file bytes; None on any OSError (caller decides how to treat it)."""
    try:
        return path.read_bytes()
    except OSError:
        return None


# Files compared per skill when checking for vendored-skill drift. The two
# that carry the framework's captured learnings; SKILL.md is the procedure,
# evidence-rules.md is the postmortem-derived rules (evidence 0016 -> 6-8,
# evidence 0017 -> 9-12).
_VENDORED_COMPARE_FILES = ("SKILL.md", "references/evidence-rules.md")


def vendored_skill_drift(
    repo_root: Path, canonical_skills_root: Path | None = None
) -> Dict[str, object]:
    """Compare a target's vendored skills/* against the canonical skills.

    Issue #170 / evidence 0018: a target repo that vendors sensemaking
    skills can execute with a STALE copy, so learnings captured in the
    canonical skill (e.g. evidence-rules Rules 6-12) never reach the
    executor -- the auteur docs-contract-reconciliation run repeated the
    exact ADR-direction failure the framework had already documented because
    its vendored evidence-rules.md predated Rules 6-8.

    For every canonical skill present in the target's skills/ dir, the
    compare files (_VENDORED_COMPARE_FILES, when the canonical skill has
    them) are hashed and classified: none / line_ending_only /
    content_drift / missing. Any content_drift or missing file produces a
    skill_distribution_drift finding (evidence candidate, never blocking).

    The canonical root defaults to the framework repo's own skills/ dir
    (scripts/../skills). Pure filesystem + hashlib reads, no subprocess.
    """
    if canonical_skills_root is None:
        canonical_skills_root = Path(__file__).resolve().parent.parent / "skills"

    checked: List[str] = []
    drifted: List[Dict[str, object]] = []
    observations: List[Dict[str, str]] = []
    notes: str = ""

    if not canonical_skills_root.is_dir():
        notes = "canonical skills root unavailable; vendored-skill drift not measured"
        return {
            "canonical_skills_root": str(canonical_skills_root),
            "checked": checked,
            "drifted": drifted,
            "findings": [],
            "notes": notes,
        }

    for skill_dir in sorted(canonical_skills_root.iterdir()):
        canonical_md = skill_dir / "SKILL.md"
        if not canonical_md.is_file():
            continue
        skill_name = skill_dir.name
        target_skill_dir = repo_root / "skills" / skill_name
        if not target_skill_dir.is_dir():
            continue  # not vendored in the target; nothing to compare
        checked.append(skill_name)
        skill_files: List[Dict[str, object]] = []
        for rel in _VENDORED_COMPARE_FILES:
            canon_file = skill_dir / rel
            if not canon_file.is_file():
                continue
            target_file = target_skill_dir / rel
            canon_data = _read_bytes(canon_file)
            target_data = _read_bytes(target_file) if target_file.is_file() else None
            if canon_data is None:
                continue
            if target_data is None:
                drift_type = "missing"
            else:
                lf = lambda b: b.replace(b"\r\n", b"\n")  # noqa: E731
                if canon_data == target_data:
                    drift_type = "none"
                elif lf(canon_data) == lf(target_data):
                    drift_type = "line_ending_only"
                else:
                    drift_type = "content_drift"
            if drift_type in ("content_drift", "missing"):
                skill_files.append({
                    "path": f"skills/{skill_name}/{rel}",
                    "drift_type": drift_type,
                })
                observations.append({
                    "source": f"skills/{skill_name}/{rel}",
                    "location": f"skills/{skill_name}/{rel}",
                    "value": drift_type,
                    "evidence": f"vendored {rel} differs from canonical "
                                f"({drift_type.replace('_', ' ')})",
                    "source_kind": "contract",
                    "claim_class": "skill_distribution",
                })
        if skill_files:
            drifted.append({"skill_name": skill_name, "files": skill_files})

    findings: List[Dict[str, object]] = []
    if drifted:
        findings.append({
            "concept": "vendored_skill",
            "finding_type": "skill_distribution_drift",
            "observations": observations,
            "confidence": "high",
            "requires_semantic_review": False,
            "notes": (
                "The target's vendored skill copy drifted from canonical; "
                "learnings captured in canonical (e.g. evidence-rules Rules "
                "6-12) may never reach an executor working in this target. "
                "Refresh the vendored copy or consult the canonical skill "
                "before producing a brief."
            ),
        })
        notes = f"{len(drifted)} vendored skill(s) drifted from canonical"

    return {
        "canonical_skills_root": str(canonical_skills_root),
        "checked": checked,
        "drifted": drifted,
        "findings": findings,
        "notes": notes,
    }


def _references_drift(
    repo_skill_dir: Path, installed_skill_dir: Path
) -> tuple[str, List[str], List[str]]:
    """Compare a skill's references/ subtree between repo and installed copies.

    A Skill's core SKILL.md loads its references on demand, so a stale or
    missing reference changes behavior even when SKILL.md matches. Returns
    ("none" | "line_ending_only" | "content_drift", sorted differing paths,
    sorted destination-only paths). Destination-only paths are installed
    references that no longer exist in the repo copy; they are included in the
    differing paths too. Files outside references/ are not compared.
    """
    def files(root: Path) -> Dict[str, Path]:
        base = root / "references"
        if not base.is_dir():
            return {}
        return {
            p.relative_to(root).as_posix(): p
            for p in base.rglob("*")
            if p.is_file() and "__pycache__" not in p.parts
        }

    repo_files = files(repo_skill_dir)
    installed_files = files(installed_skill_dir)
    differing: List[str] = []
    obsolete = sorted(set(installed_files) - set(repo_files))
    line_ending_only = False
    for rel in sorted(set(repo_files) | set(installed_files)):
        repo_bytes = _read_bytes(repo_files[rel]) if rel in repo_files else None
        inst_bytes = _read_bytes(installed_files[rel]) if rel in installed_files else None
        if repo_bytes is not None and repo_bytes == inst_bytes:
            continue
        if (
            repo_bytes is not None
            and inst_bytes is not None
            and repo_bytes.replace(b"\r\n", b"\n") == inst_bytes.replace(b"\r\n", b"\n")
        ):
            line_ending_only = True
            continue
        differing.append(rel)
    if differing:
        return "content_drift", differing, obsolete
    return ("line_ending_only" if line_ending_only else "none"), [], []


def probe_skill_distribution(
    repo_root: Path,
    installed_skills_root: Path | None = None,
    skill_names: Sequence[str] | None = None,
) -> Dict[str, object]:
    """Compare canonical skills/*/SKILL.md and references/ against installed copies.

    Installed copies default to ~/.agents/skills; Path.home() resolves both
    Windows (C:\\Users\\<user>\\.agents\\skills) and Unix (/home/<user>/.agents/skills)
    home locations. Pure filesystem + hashlib reads, no writes, no subprocess.

    skill_names optionally scopes the comparison to an explicit set of repo
    skill directory names. None (default) inspects every canonical skill.

    Each skill is categorized by a drift_type:
      - "none": raw bytes identical; counted in synchronized_count, NOT listed
        in drifted_skills.
      - "line_ending_only": identical after LF normalization (CRLF vs LF only).
      - "content_drift": real content difference beyond line endings.
      - "missing_installed": installed copy missing or unreadable.

    hash_match compares SKILL.md bytes only (the entrypoint). The references/
    subtree is reported separately: drifted entries carry references_match
    (True only when every reference is byte-identical; None when the install
    is missing),
    plus differing_references and obsolete_references (installed references
    absent from the repo copy) when non-empty. drift_type is the worse of the
    entrypoint and references verdicts. Files outside SKILL.md and
    references/ are outside this probe's coverage.
    A repo skill whose installed copy is missing or unreadable counts as
    drifted (hash_match False, installed_lines None).
    """
    if installed_skills_root is None:
        installed_skills_root = Path.home() / ".agents" / "skills"

    drifted_skills: List[Dict[str, object]] = []
    synchronized_count = 0
    line_ending_drift_count = 0
    content_drift_count = 0
    missing_installed_count = 0
    total_skills_checked = 0

    selected_skills = set(skill_names) if skill_names is not None else None

    repo_skills_dir = repo_root / "skills"
    for skill_md in sorted(repo_skills_dir.glob("*/SKILL.md")):
        skill_name = skill_md.parent.name
        if selected_skills is not None and skill_name not in selected_skills:
            continue
        total_skills_checked += 1

        repo_data = _read_bytes(skill_md)
        installed_md = installed_skills_root / skill_name / "SKILL.md"
        installed_data = _read_bytes(installed_md) if installed_md.is_file() else None

        if repo_data is None:
            repo_lines: int | None = None
            repo_raw_hash: str | None = None
            repo_lf_hash: str | None = None
        else:
            repo_lines = len(repo_data.decode("utf-8", errors="replace").splitlines())
            repo_raw_hash = hashlib.sha256(repo_data).hexdigest()
            repo_lf_hash = hashlib.sha256(repo_data.replace(b"\r\n", b"\n")).hexdigest()

        if installed_data is None:
            installed_lines: int | None = None
            installed_raw_hash: str | None = None
            installed_lf_hash: str | None = None
        else:
            installed_lines = len(installed_data.decode("utf-8", errors="replace").splitlines())
            installed_raw_hash = hashlib.sha256(installed_data).hexdigest()
            installed_lf_hash = hashlib.sha256(installed_data.replace(b"\r\n", b"\n")).hexdigest()

        hash_match = (
            repo_raw_hash is not None
            and installed_raw_hash is not None
            and repo_raw_hash == installed_raw_hash
        )
        if hash_match:
            drift_type = "none"
        elif installed_raw_hash is None:
            drift_type = "missing_installed"
        elif repo_lf_hash is not None and repo_lf_hash == installed_lf_hash:
            drift_type = "line_ending_only"
        else:
            drift_type = "content_drift"

        differing_references: List[str] = []
        obsolete_references: List[str] = []
        references_match: bool | None = None
        if drift_type != "missing_installed":
            ref_drift, differing_references, obsolete_references = _references_drift(
                skill_md.parent, installed_skills_root / skill_name
            )
            rank = {"none": 0, "line_ending_only": 1, "content_drift": 2}
            references_match = ref_drift == "none"
            if rank[ref_drift] > rank[drift_type]:
                drift_type = ref_drift

        if drift_type == "none":
            synchronized_count += 1
            continue
        if drift_type == "line_ending_only":
            line_ending_drift_count += 1
        elif drift_type == "content_drift":
            content_drift_count += 1
        else:
            missing_installed_count += 1
        entry: Dict[str, object] = {
            "skill_name": skill_name,
            "repo_lines": repo_lines,
            "installed_lines": installed_lines,
            "hash_match": hash_match,
            "drift_type": drift_type,
            "references_match": references_match,
        }
        if differing_references:
            entry["differing_references"] = differing_references
        if obsolete_references:
            entry["obsolete_references"] = obsolete_references
        drifted_skills.append(entry)

    return {
        "total_skills_checked": total_skills_checked,
        "synchronized_count": synchronized_count,
        "line_ending_drift_count": line_ending_drift_count,
        "content_drift_count": content_drift_count,
        "missing_installed_count": missing_installed_count,
        "drifted_skills": drifted_skills,
    }


def sync_skills(
    repo_root: Path,
    installed_skills_root: Path | None = None,
    overwrite_content_drift: bool = True,
    skill_names: Sequence[str] | None = None,
) -> Dict[str, object]:
    """Synchronize repo skills into the installed skills root (explicit write path).

    Uses the same drift categorization as probe_skill_distribution(): skills
    missing from the install are copied in full; content-drifted skills are
    overwritten when overwrite_content_drift is True (default). Skills that
    differ only by line endings are left untouched -- their installed copy is
    treated as equivalent.

    For each written skill, installed references/ files absent from the repo
    copy are removed, limited to regular files inside that skill's own
    references/ directory. A linked installed root, linked selected Skill
    directory, linked managed references root, or linked/escaping canonical
    destination path is refused before writing. This is a scoped path guard,
    not concurrent-writer isolation or a check of arbitrary ancestors.
    The selected skills are probed again afterwards; "converged" is True only
    when nothing was refused or failed and no content or missing drift remains
    among them, including drift left because overwrite_content_drift is False.
    Returns synced_skill_count, synced_skills, removed_references, refused,
    failed, remaining_drift and converged.

    skill_names optionally limits the write path to an explicit set of repo
    skill directory names, so a shared installed root can be partially
    reconciled without touching unrelated skills. None (default) syncs every
    drifted skill.
    """
    if installed_skills_root is None:
        installed_skills_root = Path.home() / ".agents" / "skills"

    payload = probe_skill_distribution(
        repo_root, installed_skills_root, skill_names=skill_names
    )
    synced_skills: List[str] = []
    removed_references: List[str] = []
    refused: List[Dict[str, str]] = []
    failed: List[Dict[str, str]] = []
    attempted: List[str] = []
    for entry in payload["drifted_skills"]:
        skill_name = str(entry["skill_name"])
        drift_type = entry["drift_type"]
        if drift_type == "missing_installed" or (
            drift_type == "content_drift" and overwrite_content_drift
        ):
            attempted.append(skill_name)
            dest = installed_skills_root / skill_name
            reason = _unsafe_install_target(repo_root / "skills" / skill_name, dest)
            if reason:
                refused.append({"skill_name": skill_name, "reason": reason})
                continue
            try:
                shutil.copytree(repo_root / "skills" / skill_name, dest, dirs_exist_ok=True)
                synced_skills.append(skill_name)
                removed, kept = _remove_obsolete_references(repo_root / "skills" / skill_name, dest)
            except OSError as exc:
                failed.append({"skill_name": skill_name, "error": str(exc)})
                continue
            removed_references.extend(f"{skill_name}/{rel}" for rel in removed)
            refused.extend({"skill_name": skill_name, "path": rel, "reason": why} for rel, why in kept)

    after = (
        probe_skill_distribution(repo_root, installed_skills_root, skill_names=skill_names)
        if attempted
        else payload
    )
    remaining = [
        e for e in after["drifted_skills"]
        if e["drift_type"] in ("content_drift", "missing_installed")
    ]

    return {
        "synced_skill_count": len(synced_skills),
        "synced_skills": synced_skills,
        "removed_references": removed_references,
        "refused": refused,
        "failed": failed,
        "remaining_drift": remaining,
        "converged": not (refused or failed or remaining),
    }


def _is_link_like(path: Path) -> bool:
    """Match the installer's link-like distinction without a package dependency."""
    if path.is_symlink():
        return True
    is_junction = getattr(os.path, "isjunction", None)
    return bool(is_junction and is_junction(path))


def _unsafe_install_target(repo_skill_dir: Path, dest: Path) -> str | None:
    """Return why an installed Skill directory must not be written, or None.

    Check lexical roots before resolution, and protect both canonical copy
    destinations and the managed deletion root even when the source has no
    references directory. Refuse before copying, rather than repairing links.
    """
    root = dest.parent
    if _is_link_like(root):
        return "installed root is a symlink or junction"
    if _is_link_like(dest):
        return "installed skill path is a symlink or junction"
    if not dest.exists():
        return None
    dest_resolved = dest.resolve()
    if not dest_resolved.is_relative_to(root.resolve()):
        return "installed skill path resolves outside the installed root"
    refs = dest / "references"
    if _is_link_like(refs):
        return "installed references root is a symlink or junction"
    if refs.exists() and not refs.resolve().is_relative_to(dest_resolved):
        return "installed references root resolves outside the skill"
    for source in repo_skill_dir.rglob("*"):
        target = dest / source.relative_to(repo_skill_dir)
        if _is_link_like(target):
            return f"installed path is a symlink or junction: {target.relative_to(dest).as_posix()}"
        if target.exists() and not target.resolve().is_relative_to(dest_resolved):
            return f"installed path resolves outside the skill: {target.relative_to(dest).as_posix()}"
    return None


def _remove_obsolete_references(
    repo_skill_dir: Path, dest: Path
) -> tuple[List[str], List[tuple[str, str]]]:
    """Delete installed references absent from the repo copy, inside dest/references only.

    Only regular files are removed; symlinks and anything resolving outside the
    managed directory are kept and reported. Empty directories left behind
    inside references/ are removed. Returns (removed paths, kept (path, reason)).
    """
    refs = dest / "references"
    # Guard the deletion root independently of the copy plan. In particular,
    # a link here is unsafe even if the new source contains no references.
    if _is_link_like(dest.parent) or _is_link_like(dest) or _is_link_like(refs):
        return [], [("references", "managed references root is linked; not removed")]
    if not refs.is_dir():
        return [], []
    refs_resolved = refs.resolve()
    if not refs_resolved.is_relative_to(dest.resolve()):
        return [], [("references", "managed references root resolves outside the skill; not removed")]
    repo_refs = repo_skill_dir / "references"
    removed: List[str] = []
    kept: List[tuple[str, str]] = []
    for path in sorted(refs.rglob("*")):
        rel = path.relative_to(dest).as_posix()
        if "__pycache__" in path.parts or (repo_refs / path.relative_to(refs)).exists():
            continue
        if _is_link_like(path):
            kept.append((rel, "obsolete reference is a symlink or junction; not removed"))
            continue
        if not path.is_file():
            continue
        if not path.resolve().is_relative_to(refs_resolved):
            kept.append((rel, "obsolete reference resolves outside references/; not removed"))
            continue
        path.unlink()
        removed.append(rel)
    for directory in sorted(
        (d for d in refs.rglob("*") if d.is_dir() and not _is_link_like(d)),
        reverse=True,
    ):
        if directory.resolve().is_relative_to(refs_resolved) and not any(directory.iterdir()):
            directory.rmdir()
    if not any(refs.iterdir()) and not repo_refs.exists():
        refs.rmdir()
    return removed, kept


def probe_all(repo_root: Path, churn_commits: int = 50) -> Dict[str, object]:
    """Run every probe; assemble the machine-readable report payload."""
    return {
        "schema_version": 1,
        "probe_tool": "sensemaking-skills probe-repo v1",
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "repo_root": str(repo_root),
        "git_state": git_state(repo_root),
        "verification_gap": ci_enforcement(repo_root),
        "context_entropy": context_entropy(repo_root),
        "test_collection": test_collection(repo_root),
        "fixtures_coverage": fixtures_coverage(repo_root),
        "churn": churn(repo_root, commits=churn_commits),
        "relationships": relationships(repo_root),
        "skill_distribution": vendored_skill_drift(repo_root),
    }


def append_probe_section(prompt_parts: List[str], probe_report_path: Path) -> None:
    """Append the probe-report block to an assembled prompt if the report exists."""
    if not probe_report_path.is_file():
        return
    prompt_parts.extend([
        "",
        "## Repository Probe Report",
        "The runtime pre-ran `scripts/probe-repo.py`; values below are verified "
        "current state, measured on the checked-out tree. Prefer them over "
        "documented claims (state-currency verification).",
        f"`{probe_report_path}`",
        "",
        "```yaml",
        probe_report_path.read_text(encoding="utf-8"),
        "```",
    ])
