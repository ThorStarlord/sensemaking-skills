import subprocess

import pytest

from sensemaking_skills.development_brief import BRIEF, FIELDS, VIEWS, run


@pytest.fixture
def repo(tmp_path):
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    (tmp_path / "docs").mkdir()
    (tmp_path / "trial.md").write_text("first reading")
    (tmp_path / BRIEF).write_text("# Existing\n\nAn earlier decision.\n")
    subprocess.run(["git", "-C", str(tmp_path), "add", "."], check=True)
    return tmp_path


def proposal():
    return dict(dict.fromkeys(FIELDS, "Working interpretation"), sources=["trial.md"])


def preview(repo, capsys, data):
    run(repo, "read-only", data)
    return capsys.readouterr().out.rsplit("Preview SHA256 ", 1)[1].split()[0]


@pytest.mark.parametrize("mode", ["assessment", "development"])
def test_roundtrip(repo, capsys, mode):
    path = repo / BRIEF
    original = path.read_bytes()
    data = proposal()
    token = preview(repo, capsys, data)
    assert path.read_bytes() == original
    run(repo, mode, data, token)
    assert path.read_text().endswith("An earlier decision.\n")
    assert run(repo, "read-only") == 0
    stamp = path.stat().st_mtime_ns
    run(repo, mode, data, preview(repo, capsys, data))
    assert path.stat().st_mtime_ns == stamp
    (repo / "trial.md").write_text("later contradiction")
    assert run(repo, "read-only") == 1
    data["change"] = "Retire the stale recommendation"
    run(repo, mode, data, preview(repo, capsys, data))
    assert path.read_text().count("## Resume development") == 1
    assert data["change"] in path.read_text()
    (repo / "trial.md").unlink()
    assert run(repo, "read-only") == 1


@pytest.mark.parametrize("path", [BRIEF, "trial.md"])
def test_moved_after_preview(repo, capsys, path):
    data = proposal()
    token = preview(repo, capsys, data)
    (repo / path).write_text("new evidence")
    with pytest.raises(ValueError, match="preview"):
        run(repo, "development", data, token)
    assert "Resume development" not in (repo / BRIEF).read_text()


def test_generated_view(repo, capsys):
    view = repo / VIEWS[0]
    view.parent.mkdir()
    view.write_text("- Record: `stage:abc`\n")
    subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
    data = proposal()
    run(repo, "assessment", data, preview(repo, capsys, data))
    assert "stage:abc" in (repo / BRIEF).read_text()
    view.write_text("- Record: `stage:def`\n")
    assert run(repo, "read-only") == 1
    assert "Reconsider docs/forward" in capsys.readouterr().out


@pytest.mark.parametrize(
    "source", ["../escape", BRIEF, ".git/config", "/etc/passwd", "trial.md\n"]
)
def test_invalid_sources(repo, source):
    with pytest.raises((ValueError, subprocess.CalledProcessError)):
        run(repo, "read-only", dict(proposal(), sources=[source]))


def test_missing_brief_and_unsafe_destination(repo, capsys):
    path = repo / BRIEF
    path.unlink()
    data = proposal()
    token = preview(repo, capsys, data)
    assert not path.exists()
    run(repo, "assessment", data, token)
    path.write_text("<!-- sensemaking:continuation -->")
    with pytest.raises(ValueError):
        run(repo, "read-only")


def test_new_result_reopens_unchanged_recommendation(repo, capsys):
    data = proposal()
    run(repo, "assessment", data, preview(repo, capsys, data))
    result = repo / "docs/normal-use/result.md"
    result.parent.mkdir()
    result.write_text("The proposed comparison already ran.")
    subprocess.run(["git", "-C", str(repo), "add", str(result)], check=True)
    assert run(repo, "read-only") == 1
    assert "Reconsider indexed" in capsys.readouterr().out
    data["sources"] = ["docs/normal-use/result.md"]
    data["change"] = "Retire the comparison. Evaluate its outcome."
    run(repo, "development", data, preview(repo, capsys, data))
    assert "Retiring reference trial.md" in capsys.readouterr().out
    assert run(repo, "read-only") == 0


def test_one_broken_pin_cannot_hide_behind_another(repo, capsys):
    extra = repo / "docs/extra.md"
    extra.write_text("later finding")
    subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
    data = dict(proposal(), sources=["trial.md", "docs/extra.md"])
    run(repo, "assessment", data, preview(repo, capsys, data))
    assert run(repo, "read-only") == 0
    brief = repo / BRIEF
    brief.write_text(brief.read_text().replace("<!-- sha256 ", "<!-- broken ", 1))
    assert run(repo, "read-only") == 1
    assert "malformed" in capsys.readouterr().out


def test_register_and_projection_drift_reopens_brief(repo, capsys):
    reg = repo / ".sensemaking/register/developmental-responsibilities.json"
    reg.parent.mkdir(parents=True)
    reg.write_text('{"schema_version": 1}\n')
    proj = repo / "docs/developmental-responsibilities.md"
    proj.write_text("# Register\n")
    subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
    data = proposal()
    run(repo, "assessment", data, preview(repo, capsys, data))
    assert run(repo, "read-only") == 0
    # Mutating the register projection reopens the brief
    proj.write_text("# Register updated\n")
    assert run(repo, "read-only") == 1
    assert (
        "Reconsider docs/developmental-responsibilities.md" in capsys.readouterr().out
    )
    # Mutating tracked .sensemaking/register/ also reopens via evidence_index
    proj.write_text("# Register\n")
    reg.write_text('{"schema_version": 1, "changed": true}\n')
    subprocess.run(["git", "-C", str(repo), "add", str(reg)], check=True)
    assert run(repo, "read-only") == 1
    assert ".sensemaking/register" in capsys.readouterr().out


def test_forward_stage_views_drift_reopens_brief(repo, capsys):
    fwd = repo / "docs/forward"
    fwd.mkdir(parents=True)
    pdef = fwd / "product-definition.md"
    parch = fwd / "product-architecture.md"
    pdef.write_text("# Product definition\n")
    parch.write_text("# Product architecture\n")
    subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
    data = proposal()
    run(repo, "assessment", data, preview(repo, capsys, data))
    assert run(repo, "read-only") == 0
    pdef.write_text("# Product definition changed\n")
    assert run(repo, "read-only") == 1
    assert "Reconsider docs/forward/product-definition.md" in capsys.readouterr().out
    pdef.write_text("# Product definition\n")
    parch.write_text("# Product architecture changed\n")
    assert run(repo, "read-only") == 1
    assert "Reconsider docs/forward/product-architecture.md" in capsys.readouterr().out


def test_experiment_discovery_and_partial_view(repo, capsys):
    data = proposal()
    run(repo, "development", data, preview(repo, capsys, data))
    capsys.readouterr()
    assert run(repo, "read-only") == 0
    out = capsys.readouterr().out
    assert "Partial view" in out and "An earlier decision." not in out
    report = repo / "experiments/trial/README.md"
    report.parent.mkdir(parents=True)
    report.write_text("The previous comparison is complete")
    subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
    assert run(repo, "read-only") == 1
    assert "experiment READMEs" in capsys.readouterr().out
    data["sources"].append("experiments/trial/README.md")
    run(repo, "development", data, preview(repo, capsys, data))
    assert run(repo, "read-only") == 0
    report.write_text("A contrary result")
    assert run(repo, "read-only") == 1
    assert "Reconsider experiments/trial/README.md" in capsys.readouterr().out


def test_unstaged_result_changes_next_work(repo, capsys):
    data = dict(proposal(), next="Run the comparison again.")
    run(repo, "assessment", data, preview(repo, capsys, data))
    token = preview(repo, capsys, data)
    path = "experiments/retry/README.md"
    report = repo / path
    report.parent.mkdir(parents=True)
    report.write_text("Comparison finished. Review failed cases.")
    assert run(repo, "read-only") == 1
    out = capsys.readouterr().out
    assert out.index(path) < out.index(data["next"])
    assert "historical" in out
    subprocess.run(["git", "-C", str(repo), "add", path], check=True)
    assert run(repo, "read-only") == 1
    assert f'Staged candidate "{path}"' in capsys.readouterr().out
    with pytest.raises(ValueError, match="preview"):
        run(repo, "development", data, token)
    data.update(next="Review failed cases.", sources=[path])
    run(repo, "development", data, preview(repo, capsys, data))
    assert run(repo, "read-only") == 0


def test_local_evidence_is_advisory_and_scoped(repo, capsys):
    evidence = repo / "docs/normal-use/prior.md"
    evidence.parent.mkdir(parents=True)
    evidence.write_text("Original")
    subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
    data = proposal()
    run(repo, "assessment", data, preview(repo, capsys, data))
    (repo / ".gitignore").write_text("draft.md\n")
    (evidence.parent / "draft.md").write_text("Private draft")
    (repo / "unrelated.md").write_text("Unrelated")
    assert run(repo, "read-only") == 0
    evidence.write_text("Correction")
    assert run(repo, "read-only") == 1
    assert 'Local change "docs/normal-use/prior.md"' in capsys.readouterr().out
    evidence.unlink()
    assert run(repo, "read-only") == 1
    evidence.write_text("Original")
    assert run(repo, "read-only") == 0


def test_matching_preview_discloses_counterevidence_without_publishing_it(repo, capsys):
    data = proposal()
    run(repo, "development", data, preview(repo, capsys, data))
    capsys.readouterr()
    assert run(repo, "read-only", data) == 0
    original = capsys.readouterr().out
    path = repo / "experiments/import/README.md"
    path.parent.mkdir(parents=True)
    path.write_text("Private trial outcome")
    assert run(repo, "read-only", data) == 0
    output = capsys.readouterr().out
    assert "Local change" not in original
    assert "Preview compares text" in original
    assert output.index("experiments/import/README.md") < output.index("Preview SHA256")
    assert "Private trial outcome" not in output
    assert output.split("Preview SHA256")[1] == original.split("Preview SHA256")[1]
    assert run(repo, "read-only") == 1
    assert "experiments/import" not in (repo / BRIEF).read_text()


def test_preview_keeps_report_visible_after_staging(repo, capsys):
    data = proposal()
    run(repo, "development", data, preview(repo, capsys, data))
    capsys.readouterr()
    report = repo / "experiments/import/README.md"
    report.parent.mkdir(parents=True)
    report.write_text("Sensitive trial outcome")
    subprocess.run(["git", "-C", str(repo), "add", str(report)], check=True)
    assert run(repo, "read-only", data) == 1
    output = capsys.readouterr().out
    assert 'Staged candidate "experiments/import/README.md"' in output
    assert "Sensitive trial outcome" not in output
