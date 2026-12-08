"""Committed, scoped package declaration routes through the existing CLI."""
import json
import subprocess

import pytest
from click.testing import CliRunner

from sensemaking_skills.cli import cli


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args], text=True).strip()


@pytest.fixture
def repository(tmp_path):
    root = tmp_path / "target"
    root.mkdir()
    git(root, "init", "-q")
    git(root, "config", "user.name", "Package route test")
    git(root, "config", "user.email", "route@example.invalid")
    for package, contents in {
        "ui": {"name": "@scope/ui", "devDependencies": {"@scope/service": "workspace:*", "@scope/session": "workspace:~", "@scope/external": "1.0", "@scope/unknown": "workspace:*", "alias": "workspace:@scope/service@*", "missing-range": "workspace:^1.0"}},
        "service": {"name": "@scope/service", "peerDependencies": {"@scope/gateway": "workspace:*"}, "devDependencies": {"@scope/gateway": "workspace:^"}},
        "session": {"name": "@scope/session", "optionalDependencies": {"@scope/gateway": "workspace:*"}},
        "gateway": {"name": "@scope/gateway"},
        "ambiguous": {"name": "@scope/service"},
        "external": {"name": "@scope/external", "dependencies": {"@scope/gateway": "workspace:*"}},
    }.items():
        path = root / package / "package.json"
        path.parent.mkdir()
        path.write_text(json.dumps(contents), encoding="utf-8")
    (root / "bad").mkdir()
    (root / "bad/package.json").write_text('{"name":"one","name":"two"}', encoding="utf-8")
    (root / "invalid").mkdir()
    (root / "invalid/package.json").write_text('{"name":"invalid","value":NaN}', encoding="utf-8")
    (root / "duplicate").mkdir()
    (root / "duplicate/package.json").write_text('{"name":"same","name":"same"}', encoding="utf-8")
    (root / "a.py").write_text("import b\n", encoding="utf-8")
    (root / "b.py").write_text("x = 1\n", encoding="utf-8")
    git(root, "add", ".")
    git(root, "commit", "-qm", "manifests")
    return root


def invoke(root, *extra, start="ui/package.json", destination="gateway/package.json"):
    return CliRunner().invoke(cli, ["semantic", "source-route", "--repo", str(root),
        "--from-path", start, "--to-path", destination, "--json", *extra])


def read(result):
    assert result.exit_code == 0, result.output
    return json.loads(result.output)


def test_actual_declared_roles_and_alternate_witness(repository):
    root = repository
    args = ("--manifest-path", "service/package.json", "--manifest-path", "session/package.json",
            "--manifest-path", "external/package.json")
    result = read(invoke(root, *args))
    assert result["route_paths"] == ["ui/package.json", "service/package.json", "gateway/package.json"]
    assert result["route_status"] == "DECLARED_CANDIDATE_ROUTE_FOUND"
    assert {d["field"] for d in result["hops"][1]["declarations"]} == {"devDependencies", "peerDependencies"}
    assert result["workspace_declaration_counts"] == {"matched": 6, "outside_scope": 1, "ambiguous": 0, "unsupported_workspace": 2}
    assert not result["runtime_dependency_established"] and not result["workspace_membership_established"]
    for witness in result["manifests"]:
        assert witness["git_object"] == git(root, "rev-parse", f"HEAD:{witness['path']}")
    alternate = read(invoke(root, *args, "--avoid-edge", "ui/package.json", "service/package.json"))
    assert alternate["route_paths"] == ["ui/package.json", "session/package.json", "gateway/package.json"]
    assert alternate["hops"][1]["declarations"][0]["field"] == "optionalDependencies"
    assert git(root, "status", "--porcelain") == ""


def test_scope_bounds_ambiguity_and_literal_committed_bytes(repository):
    root = repository
    args = ("--manifest-path", "service/package.json", "--manifest-path", "ambiguous/package.json")
    result = read(invoke(root, *args))
    assert result["route_status"] == "NOT_ASSESSED"
    assert result["ambiguous_names"] == ["@scope/service"]
    assert result["workspace_declaration_counts"]["ambiguous"] == 1
    assert not result["hops"]
    result = read(invoke(root, "--manifest-path", "service/package.json", "--max-hops", "1"))
    assert result["route_status"] == "NOT_ASSESSED" and result["hop_bound_reached"]
    (root / "service/package.json").write_text('{"name":"changed"}', encoding="utf-8")
    result = read(invoke(root, "--manifest-path", "service/package.json", "--manifest-path", "duplicate/package.json"))
    assert result["route_paths"] == ["ui/package.json", "service/package.json", "gateway/package.json"]
    assert result["manifests"][3]["identical_duplicate_key_count"] == 1
    assert (root / "service/package.json").read_text() == '{"name":"changed"}'


def test_refusals_and_python_compatibility(repository):
    root = repository
    for flags, message in [
        (("--manifest-path", "bad/package.json"), "conflicting duplicate JSON key"),
        (("--manifest-path", "invalid/package.json"), "non-JSON constant"),
        (("--manifest-path", "absent/package.json"), "ABSENT_FROM_TREE"),
        (("--manifest-path", "service/package.json", "--max-files", "2"), "within --max-files"),
        (("--manifest-path", "gateway/package.json"), "distinct manifests"),
        (("--base-ref", "HEAD"), "single-ref inspection only"),
        (("--avoid-edge", "ui/package.json", "gateway/package.json"), "one matched directed pair"),
    ]:
        result = invoke(root, *flags)
        assert result.exit_code != 0 and message in result.output, result.output
    bad_mode = invoke(root, "--manifest-path", "service/package.json", start="a.py", destination="b.py")
    assert bad_mode.exit_code != 0 and "requires two package.json endpoints" in bad_mode.output
    result = read(invoke(root, start="a.py", destination="b.py"))
    assert result["code"] != "SEMANTIC_PACKAGE_ROUTE"
    # Existing Python route behavior must still find the ordinary import.
    assert "a.py" in json.dumps(result) and "b.py" in json.dumps(result)
    assert git(root, "status", "--porcelain") == ""
