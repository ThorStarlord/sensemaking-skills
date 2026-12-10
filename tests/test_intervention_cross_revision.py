"""Cross-revision extraction preserves the selected contribution, not the old decision."""
from __future__ import annotations

import hashlib
import json
import subprocess

import pytest
from click.testing import CliRunner

from sensemaking_skills.cli import cli


@pytest.fixture
def candidate(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()
    (repo / "src").mkdir()
    foundation = repo / "src/foundation.py"
    consumer = repo / "src/consumer.py"
    extension = repo / "src/extension.py"
    initial = "def prior():\n    return 10\n" + "\n# retained context\n" * 5 + "\ndef amount():\n    return 1\n"
    foundation.write_text(initial, encoding="utf-8")
    consumer.write_text("def consumer():\n    return 0\n", encoding="utf-8")
    (repo / "README.md").write_text("# Product\n", encoding="utf-8")

    def git(*args):
        return subprocess.check_output(["git", *args], cwd=repo)

    def commit(message):
        git("add", ".")
        git("-c", "user.name=Test", "-c", "user.email=test@example.invalid",
            "commit", "-qm", message)
        return git("rev-parse", "HEAD").decode().strip()

    git("init", "-q")
    base = commit("original")
    foundation.write_text(initial.replace("return 1\n", "return 2\n"), encoding="utf-8")
    consumer.write_text("def consumer():\n    return 2\n", encoding="utf-8")
    extension.write_text("def extra():\n    return 3\n", encoding="utf-8")
    git("add", "-N", "src/extension.py")
    patch = tmp_path / "parent.patch"
    patch.write_bytes(git("diff", "--no-ext-diff", "--no-textconv", "--no-renames"))
    git("reset", "--hard", "HEAD")
    assert not extension.exists()
    # The omitted contribution has since diverged: applying the whole parent
    # is not the activity this recipient wants to perform.
    consumer.write_text("def consumer():\n    return 99\n", encoding="utf-8")
    target = commit("new conditions")
    # The active target can have independent dirty work; nothing is applied to it.
    (repo / "README.md").write_text("# In progress\n", encoding="utf-8")
    return repo, git, commit, base, target, patch


def invoke(candidate, output, *options):
    repo, _, _, base, _, patch = candidate
    return CliRunner().invoke(cli, [
        "semantic", "intervention-extract", "--repo", str(repo), "--ref", base,
        "--patch-file", str(patch), "--output", str(output), "--json", *options,
    ])


def test_cross_revision_recovers_selected_files_on_new_base(candidate, tmp_path):
    repo, git, _, base, target, _ = candidate
    before = git("status", "--porcelain=v1")
    retained = ["--retain-path", "src/foundation.py", "--retain-path", "src/extension.py"]
    output = tmp_path / "successor.patch"
    result = invoke(candidate, output, "--onto", target, *retained)
    assert result.exit_code == 0, result.output
    report = json.loads(result.output)
    assert report["status"] == "DRAFT_WRITTEN"
    assert report["base_ref"] == target and report["parent_base_ref"] == base
    assert report["cross_revision"] is True and report["retained_source_versions_verified"]
    assert report["retained_base_entries"]["src/foundation.py"] == {
        "status": "REGULAR_FILE", "mode": "100644",
        "git_object": git("rev-parse", f"{base}:src/foundation.py").decode().strip(),
    }
    assert report["retained_base_entries"]["src/extension.py"]["status"] == "ABSENT_FROM_TREE"
    assert report["omitted_paths"] == ["src/consumer.py"]
    parent, successor = report["parent_rehearsal"], report["candidate_rehearsal"]
    assert parent["base_ref"] == base and successor["base_ref"] == target
    old = {row["path"]: row for row in parent["files"]}
    new = {row["path"]: row for row in successor["files"]}
    assert set(new) == {"src/foundation.py", "src/extension.py"}
    for path in new:
        for key in ("before_sha256", "after_sha256", "change_kind"):
            assert old[path][key] == new[path][key]
    assert report["patch_sha256"] == hashlib.sha256(output.read_bytes()).hexdigest()
    assert not report["action_authorized"] and not report["target_code_executed"]
    assert not report["active_checkout_changed"] and not report["candidate_bytes_indexed"]
    assert git("status", "--porcelain=v1") == before
    assert git("rev-parse", "HEAD").decode().strip() == target
    assert not (repo / "src/extension.py").exists()
    git("apply", "--check", str(output))
    # Legacy same-base extraction remains a valid independent operation.
    legacy = invoke(candidate, tmp_path / "legacy.patch", *retained)
    assert legacy.exit_code == 0, legacy.output
    legacy_report = json.loads(legacy.output)
    assert legacy_report["status"] == "DRAFT_WRITTEN" and legacy_report["base_ref"] == base
    assert "cross_revision" not in legacy_report


@pytest.mark.parametrize("change", ["bytes", "mode", "addition", "replacement", "pack", "same-base"])
def test_cross_revision_refuses_changed_or_unauthorized_preimages(candidate, tmp_path, change):
    repo, git, commit, base, target, patch = candidate
    path = "src/foundation.py"
    if change == "bytes":
        # The retained hunk still applies after an unrelated edit outside
        # its context. Whole-file identity, not applicability, governs reuse.
        source = repo / path
        source.write_text(source.read_text(encoding="utf-8").replace("return 10", "return 20"),
                          encoding="utf-8")
        target = commit("changed selected source")
        git("apply", "--check", "--include=" + path, str(patch))
    elif change == "mode":
        git("update-index", "--chmod=+x", path)
        git("-c", "user.name=Test", "-c", "user.email=test@example.invalid",
            "commit", "-qm", "changed selected mode")
        target = git("rev-parse", "HEAD").decode().strip()
    elif change == "addition":
        path = "src/extension.py"
        (repo / path).write_text("def extra():\n    return 3\n", encoding="utf-8")
        target = commit("new path already exists")
    elif change == "replacement":
        git("replace", base, target)
    elif change == "pack":
        path = ".sensemaking/knowledge/example.json"
    else:
        target = base
    output = tmp_path / "refused.patch"
    result = invoke(candidate, output, "--onto", target, "--retain-path", path)
    assert result.exit_code != 0, result.output
    assert not output.exists()
    expected = {
        "replacement": "refuses Git replacements or grafts",
        "pack": "cannot retain knowledge packs",
        "same-base": "distinct exact committed --onto SHA",
    }.get(change, "unchanged committed preimages")
    assert expected in result.output, result.output
