"""A successful managed Skill installation must include its upgrade checkpoint."""
from pathlib import Path

import pytest
from click.testing import CliRunner

from sensemaking_skills import setup_skills as setup
from sensemaking_skills.cli import cli


@pytest.fixture
def installation(tmp_path, monkeypatch):
    source = tmp_path / "skill_trees"
    target = tmp_path / "installed"
    for name in ("alpha", "beta"):
        skill = source / name
        skill.mkdir(parents=True)
        (skill / "SKILL.md").write_text("original", encoding="utf-8")
    monkeypatch.setattr(setup, "get_package_skills_dir", lambda: source)

    def invoke(*flags):
        return CliRunner().invoke(cli, ["setup-skills", "--target", "custom",
                                       "--skills-dir", str(target), *flags])

    return source, target, invoke


def test_upgrade_checkpoint_rolls_back_only_failed_skill(installation, monkeypatch):
    source, target, invoke = installation
    assert invoke().exit_code == 0
    old, error = setup.load_install_record(target)
    assert error is None and set(old) == {"alpha", "beta"}
    for name in old:
        (source / name / "SKILL.md").write_text("new version", encoding="utf-8")
    original_write = setup._write_install_record

    def fail_alpha(directory, entries):
        if entries["alpha"] != old["alpha"]:
            raise OSError("checkpoint failure")
        original_write(directory, entries)

    with monkeypatch.context() as m:
        m.setattr(setup, "_write_install_record", fail_alpha)
        result = invoke("--update")
    assert result.exit_code == 1, result.output
    assert "previous Skill restored" in result.output
    assert "Status: PARTIAL FAILURE" in result.output
    assert (target / "alpha/SKILL.md").read_text() == "original"
    assert (target / "beta/SKILL.md").read_text() == "new version"
    actual, error = setup.load_install_record(target)
    assert error is None and actual["alpha"] == old["alpha"]
    assert actual["beta"] != old["beta"]
    assert not list(target.glob(".sensemaking-skill-stage-*"))
    assert invoke("--update").exit_code == 0
    assert all(setup.install_state(source / name, target / name, entry) == "current"
               for name, entry in setup.load_install_record(target)[0].items())
    (target / "alpha/SKILL.md").write_text("local edit", encoding="utf-8")
    assert invoke("--update").exit_code == 1
    assert (target / "alpha/SKILL.md").read_text() == "local edit"


def test_initial_install_and_current_adoption_failure_are_truthful(installation, monkeypatch):
    source, target, invoke = installation
    with monkeypatch.context() as m:
        def fail(*args):
            raise OSError("no record write")
        m.setattr(setup, "_write_install_record", fail)
        assert invoke("--dry-run").exit_code == 0 and not target.exists()
        result = invoke()
        assert result.exit_code == 1 and "new Skill withdrawn" in result.output
        assert not (target / "alpha").exists() and not (target / "beta").exists()
        assert not (target / setup.INSTALL_RECORD_NAME).exists()
        assert not list(target.glob(".sensemaking-skill-stage-*"))
        # Existing identical but previously unrecorded trees must not be removed.
        assert setup.copy_skill(source, target, "alpha")[0]
        result = invoke()
        assert result.exit_code == 1 and "Could not record current Skill alpha" in result.output
        assert (target / "alpha/SKILL.md").read_text() == "original"
    assert invoke().exit_code == 0
    assert set(setup.load_install_record(target)[0]) == {"alpha", "beta"}


def test_failed_rollback_preserves_previous_tree(installation, monkeypatch):
    source, target, invoke = installation
    assert invoke().exit_code == 0
    before = (target / setup.INSTALL_RECORD_NAME).read_bytes()
    (source / "alpha/SKILL.md").write_text("replacement", encoding="utf-8")
    original_rename = Path.rename

    def fail_record(*args):
        raise OSError("no record write")

    def fail_restore(self, target_path):
        if self.name == "previous" and Path(target_path) == target / "alpha":
            raise OSError("restore failure")
        return original_rename(self, target_path)

    with monkeypatch.context() as m:
        m.setattr(setup, "_write_install_record", fail_record)
        m.setattr(Path, "rename", fail_restore)
        result = invoke("--update")
    assert result.exit_code == 1 and "preserved recovery directory" in result.output
    [staging] = list(target.glob(".sensemaking-skill-stage-*"))
    assert (staging / "previous/SKILL.md").read_text() == "original"
    assert (staging / "replacement/SKILL.md").read_text() == "replacement"
    assert (target / setup.INSTALL_RECORD_NAME).read_bytes() == before
    assert not (target / "alpha").exists()
    (staging / "previous").rename(target / "alpha")
    assert invoke("--update").exit_code == 0


def test_checkpoint_does_not_discard_changed_destination(installation, monkeypatch):
    source, target, invoke = installation
    assert invoke().exit_code == 0
    before = (target / setup.INSTALL_RECORD_NAME).read_bytes()
    (source / "alpha/SKILL.md").write_text("replacement", encoding="utf-8")

    def mutate_and_fail(*args):
        (target / "alpha/SKILL.md").write_text("unexpected edit", encoding="utf-8")
        raise OSError("no record write")

    with monkeypatch.context() as m:
        m.setattr(setup, "_write_install_record", mutate_and_fail)
        result = invoke("--update")
    assert result.exit_code == 1 and "published Skill changed before rollback" in result.output
    assert (target / "alpha/SKILL.md").read_text() == "unexpected edit"
    [staging] = list(target.glob(".sensemaking-skill-stage-*"))
    assert (staging / "previous/SKILL.md").read_text() == "original"
    assert (target / setup.INSTALL_RECORD_NAME).read_bytes() == before
    assert invoke("--update").exit_code == 1
