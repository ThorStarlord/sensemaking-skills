"""Bounded mechanical comparison of detached Godot intervention candidates."""
from __future__ import annotations

import json
import subprocess

from click.testing import CliRunner

from sensemaking_skills.cli import cli


def test_scene_rehearsal_local_and_shared_alternatives(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()

    def git(*args):
        return subprocess.check_output(["git", *args], cwd=repo)

    git("init", "-q")
    (repo / "project.godot").write_text("config_version=5\n")
    script = repo / "camera.gd"
    script.write_text("extends Camera3D\n@export var speed := 12.0\n")
    source = ('[gd_scene format=3]\n'
              '[ext_resource type="Script" path="res://camera.gd" id="1_camera"]\n'
              '[node name="Camera" type="Camera3D"]\nscript = ExtResource("1_camera")\n')
    for name in ("local.tscn", "other.tscn"):
        (repo / name).write_text(source)
    (repo / "unsupported.tscn").write_text("[gd_scene format=2]\n")
    git("add", ".")
    git("-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-qm", "base")
    ref = git("rev-parse", "HEAD").decode().strip()
    a, b = tmp_path / "local.patch", tmp_path / "shared.patch"
    (repo / "local.tscn").write_text(source + "speed = 18.0\n")
    a.write_bytes(git("diff"))
    git("restore", "local.tscn")
    script.write_text("extends Camera3D\n@export var speed := 18.0\n")
    b.write_bytes(git("diff"))
    git("restore", "camera.gd")
    runner = CliRunner()
    command = ["semantic", "patch-rehearsal-contrast", "--repo", str(repo), "--ref", ref,
               "--patch-a", str(a), "--patch-b", str(b), "--json"]
    focus = ["--scene-focus", "local.tscn", "--scene-focus", "other.tscn",
             "--scene-focus", "unsupported.tscn", "--scene-resource", "camera.gd",
             "--scene-node-property", "speed"]
    result = runner.invoke(cli, command + focus)
    assert result.exit_code == 0, result.output
    payload = json.loads(result.output)
    base = payload["shared_base_scene_context"]
    assert base["base_ref"] == ref
    assert base["base_scenes"][2]["assessment"] == "NOT_ASSESSED"
    left, right = [payload[key]["candidate_scene_context"] for key in ("candidate_a", "candidate_b")]
    for context, key in ((left, "candidate_a"), (right, "candidate_b")):
        assert context["patch_sha256"] == payload[key]["patch_sha256"]
        assert context["base_scenes"] == base["base_scenes"]
        assert context["candidate_scenes"][2]["assessment"] == "NOT_ASSESSED"
    observed, unchanged = left["candidate_scenes"][:2]
    assert observed["source_origin"] == "VERIFIED_PATCH_BYTES"
    assert observed["node_contexts"][0]["node_properties"][0]["authored_value"] == "18.0"
    for row in (unchanged, *right["candidate_scenes"][:2]):
        assert row["source_origin"] == "BYTE_VERIFIED_UNCHANGED_BASE"
        assert row["node_contexts"][0]["node_property_observations"][0]["assessment"] == "NO_RECOGNIZED_AUTHORED_EXPRESSION"
    assert base["base_script_defaults"]["properties"][0]["authored_default"] == "12.0"
    assert left["base_script_defaults"] == right["base_script_defaults"] == base["base_script_defaults"]
    left_defaults, right_defaults = (context["candidate_script_defaults"] for context in (left, right))
    assert left_defaults["source_origin"] == "BYTE_VERIFIED_UNCHANGED_BASE"
    assert right_defaults["source_origin"] == "VERIFIED_PATCH_BYTES"
    assert left_defaults["properties"][0]["authored_default"] == "12.0"
    assert right_defaults["properties"][0]["authored_default"] == "18.0"
    local, other, unsupported = left_defaults["scene_relationships"]
    prop = local["nodes"][0]["properties"][0]
    assert prop["scene_expression"] == "18.0" and prop["script_default"] == "12.0"
    assert prop["relationship"] == "SCENE_EXPRESSION_AND_LITERAL_DEFAULT"
    assert other["nodes"][0]["properties"][0]["relationship"] == "LITERAL_DEFAULT_WITHOUT_RECOGNIZED_SCENE_EXPRESSION"
    assert unsupported["assessment"] == "SCENE_NOT_ASSESSED"
    for row in right_defaults["scene_relationships"][:2]:
        prop = row["nodes"][0]["properties"][0]
        assert prop["scene_expression"] is None and prop["script_default"] == "18.0"
        assert prop["relationship"] == "LITERAL_DEFAULT_WITHOUT_RECOGNIZED_SCENE_EXPRESSION"
    assert not payload["selection_performed"] and not payload["target_code_executed"]
    assert git("status", "--porcelain") == b""
    old = runner.invoke(cli, command)
    assert old.exit_code == 0, old.output
    assert "shared_base_scene_context" not in json.loads(old.output)
    invalid = runner.invoke(cli, command + ["--scene-focus", "local.tscn"])
    assert invalid.exit_code != 0 and "requires --scene-resource" in invalid.output
    invalid = runner.invoke(cli, command + focus + ["--scene-focus", "missing.tscn"])
    assert invalid.exit_code != 0 and "committed regular" in invalid.output
    single = runner.invoke(cli, ["semantic", "patch-rehearsal", "--repo", str(repo), "--ref", ref,
                                "--patch-file", str(a), "--json", *focus])
    assert single.exit_code == 0, single.output
    assert json.loads(single.output)["candidate_scene_context"]["candidate_scenes"] == left["candidate_scenes"]
