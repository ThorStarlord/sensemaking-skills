"""Exercise real temporary checkout retirement in a disposable repository."""
import subprocess

import pytest

from sensemaking_skills.semantic_architecture.source_access import temporary_commit_checkout
from sensemaking_skills.semantic_cli import _refusal


def git(root, *args):
    return subprocess.check_output(["git", *args], cwd=root, text=True).strip()


@pytest.fixture
def source(tmp_path, monkeypatch):
    # Keep even deliberately preserved worktrees in pytest's private fixture.
    import tempfile
    monkeypatch.setattr(tempfile, "tempdir", str(tmp_path))
    root = tmp_path / "primary"
    root.mkdir()
    git(root, "init", "-q")
    (root / ".gitignore").write_text("*.db\n")
    git(root, "add", ".gitignore")
    git(root, "-c", "user.name=test", "-c", "user.email=test@example.org", "commit", "-qm", "base")
    (root / "personal").write_text("in progress")
    return root, git(root, "rev-parse", "HEAD")


@pytest.mark.parametrize("name", ["user.db", "draft notes", ".gitignore"])
def test_surprise_files_survive(source, name):
    root, ref = source
    with pytest.warns(RuntimeWarning, match="preserved"):
        with temporary_commit_checkout(root, ref) as tree:
            (tree / name).write_text("valuable")
    assert (tree / name).read_text() == "valuable"
    assert (root / "personal").read_text() == "in progress"


def test_locked_checkout_survives_exception(source):
    root, ref = source
    with pytest.raises(RuntimeError, match="original") as failure:
        with temporary_commit_checkout(root, ref) as tree:
            git(root, "worktree", "lock", str(tree))
            raise RuntimeError("original")
    assert tree.is_dir()
    assert str(tree) in failure.value.__notes__[0]
    assert str(tree) in str(_refusal(failure.value, temporary_checkout=True))


def test_retire_owned_changes_only(source):
    root, ref = source
    before = git(root, "worktree", "list", "--porcelain")
    with temporary_commit_checkout(root, ref, disposable_paths={"patch"}) as tree:
        (tree / "patch").write_text("rehearsal")
    assert not tree.parent.exists()
    assert git(root, "worktree", "list", "--porcelain") == before
    assert (root / "personal").read_text() == "in progress"


def test_hidden_edits_are_preserved(source):
    root, ref = source
    with pytest.warns(RuntimeWarning, match="hidden index"):
        with temporary_commit_checkout(root, ref) as tree:
            git(tree, "update-index", "--assume-unchanged", ".gitignore")
            (tree / ".gitignore").write_text("keep")
    assert (tree / ".gitignore").read_text() == "keep"


def test_unexpected_data_blocks_overlay_retirement(source):
    root, ref = source
    with pytest.warns(RuntimeWarning, match="preserved"):
        with temporary_commit_checkout(root, ref, disposable_paths={"patch"}) as tree:
            (tree / "patch").write_text("scratch")
            (tree / "personal.db").write_text("valuable")
    assert (tree / "personal.db").read_text() == "valuable"


def test_new_branch_is_preserved_even_at_same_revision(source):
    root, ref = source
    with pytest.warns(RuntimeWarning, match="changed revision or branch"):
        with temporary_commit_checkout(root, ref) as tree:
            git(tree, "switch", "-q", "-c", "ongoing")
    assert git(tree, "branch", "--show-current") == "ongoing"


def test_unknown_sibling_survives_clean_release(source):
    root, ref = source
    with pytest.warns(RuntimeWarning, match="cleanup failed"):
        with temporary_commit_checkout(root, ref) as tree:
            sibling = tree.parent / "unrelated"
            sibling.write_text("keep")
    assert not tree.exists()
    assert sibling.read_text() == "keep"


def test_scratch_cleanup_does_not_mask_rehearsal_failure(source, tmp_path, monkeypatch):
    from pathlib import Path

    from sensemaking_skills import knowledge_intervention as intervention

    root, _ = source
    dest = root / ".sensemaking/knowledge/change.json"
    dest.parent.mkdir(parents=True)
    dest.write_text("{\"old\":true}\n")
    git(root, "add", ".sensemaking/knowledge/change.json")
    git(root, "-c", "user.name=test", "-c", "user.email=test@example.org", "commit", "-qm", "pack")
    ref = git(root, "rev-parse", "HEAD")
    draft = root / ".sensemaking/proposals/change.json"
    draft.parent.mkdir(parents=True)
    draft.write_text("{}\n")
    unlink = Path.unlink
    blocked = []

    def deny_scratch(path, *args, **kwargs):
        if path.name == "intervention.patch":
            blocked.append(path)
            raise PermissionError("busy scratch file")
        return unlink(path, *args, **kwargs)

    def fail(**kwargs):
        raise ValueError("rehearsal refused")

    monkeypatch.setattr(intervention, "rehearse_patch", fail)
    monkeypatch.setattr(Path, "unlink", deny_scratch)
    with pytest.raises(ValueError, match="rehearsal refused") as failure:
        intervention.construct_knowledge_intervention(
            repo=root, ref=ref, output_path=tmp_path / "proposal.patch",
            mappings=(".sensemaking/proposals/change.json#.sensemaking/knowledge/change.json",),
        )
    assert blocked[0].exists()
    assert str(blocked[0].parent) in failure.value.__notes__[0]
