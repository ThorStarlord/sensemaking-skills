"""Small CLI regression for authored intervention scope; no Godot execution."""
from __future__ import annotations

import json
import subprocess

from click.testing import CliRunner

from sensemaking_skills.cli import cli


def _git(repo, *args):
    subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True)


def test_scene_scope_preserves_bound_nodes_with_unobserved_configuration(tmp_path):
    repo = tmp_path / "repo"
    game = repo / "game"
    game.mkdir(parents=True)
    _git(repo, "init", "-q")
    (repo / "project.godot").write_text("config_version=5\n", encoding="utf-8")
    (game / "camera.gd").write_text("extends Camera3D\n", encoding="utf-8")
    header = '[gd_scene format=3]\n[ext_resource type="Script" path="res://game/camera.gd" id="1_cam"]\n'
    binding = '[node name="Camera" type="Camera3D"]\nscript = ExtResource("1_cam")\n'
    values = ["offset = Vector3(10, 12, 10)\n", "", "offset = Vector3(\n1, 2, 3\n)\n",
              "offset = Vector3(1, 2, 3)\noffset = Vector3(4, 5, 6)\n"]
    for i in range(9):
        (game / f"s{i}.tscn").write_text(header + binding + values[i % 4], encoding="utf-8")
    (game / "declaration-only.tscn").write_text(header + '[node name="Root" type="Node"]\n', encoding="utf-8")
    (game / "no-match.tscn").write_text('[gd_scene format=3]\n[node name="Root" type="Node"]\n', encoding="utf-8")
    (game / "unsupported.tscn").write_text('[gd_scene format=2]\n', encoding="utf-8")
    _git(repo, "add", ".")
    _git(repo, "-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-qm", "fixture")
    runner = CliRunner()
    base = ["semantic", "scene-resource-uses", "--repo", str(repo),
            "--resource-path", "game/camera.gd", "--json"]
    result = runner.invoke(cli, base + ["--scene-scope", "game", "--node-property", "offset",
                                       "--node-property", "follow_smoothing"])
    assert result.exit_code == 0, result.output
    payload = json.loads(result.output)
    scope = payload["scene_scope"]
    assert (scope["inventory_count"], scope["scanned_count"], scope["unassessed_count"]) == (12, 11, 1)
    rows = {row["scene_path"]: row for row in payload["scenes"]}
    resource_rows = {row["scene_path"]: row for row in payload["resources"][0]["scene_observations"]}
    assert resource_rows["game/unsupported.tscn"]["assessment"] == "NOT_ASSESSED"
    assert resource_rows["game/no-match.tscn"]["assessment"] == "NO_RECOGNIZED_MATCH"
    assert resource_rows["game/declaration-only.tscn"]["assessment"] == "RECOGNIZED_MATCH"
    assert rows["game/declaration-only.tscn"]["node_contexts"] == []
    for i in range(9):
        node, = rows[f"game/s{i}.tscn"]["node_contexts"]
        observations = {row["property"]: row for row in node["node_property_observations"]}
        assert observations["follow_smoothing"] == {
            "property": "follow_smoothing", "assessment": "NO_RECOGNIZED_AUTHORED_EXPRESSION",
            "property_lines": [],
        }
        expected = ("RECOGNIZED_AUTHORED_EXPRESSION", "NO_RECOGNIZED_AUTHORED_EXPRESSION",
                    "NOT_ASSESSED", "MULTIPLE_RECOGNIZED_AUTHORED_EXPRESSIONS")[i % 4]
        assert observations["offset"]["assessment"] == expected
        assert len(observations["offset"]["property_lines"]) == (1, 0, 1, 2)[i % 4]
    assert rows["game/s0.tscn"]["node_contexts"][0]["node_properties"][0]["authored_value"] == "Vector3(10, 12, 10)"
    assert not payload["runtime_composition_established"] and not payload["action_authorized"]
    legacy = runner.invoke(cli, base + ["--scene-path", "game/s0.tscn"])
    assert legacy.exit_code == 0, legacy.output
    legacy_payload = json.loads(legacy.output)
    assert "requested_node_properties" not in legacy_payload and "scene_scope" not in legacy_payload
    assert legacy_payload["scenes"][0]["node_contexts"] == []
    explicit = runner.invoke(cli, base + ["--scene-path", "game/s1.tscn", "--node-property", "offset"])
    assert explicit.exit_code == 0, explicit.output
    explicit_node, = json.loads(explicit.output)["scenes"][0]["node_contexts"]
    assert explicit_node["node_property_observations"][0]["assessment"] == "NO_RECOGNIZED_AUTHORED_EXPRESSION"
    conflicting = runner.invoke(cli, base + ["--scene-path", "game/s0.tscn", "--scene-scope", "game"])
    assert conflicting.exit_code != 0 and "mutually exclusive" in conflicting.output
    strict = runner.invoke(cli, base + ["--scene-path", "game/unsupported.tscn"])
    assert strict.exit_code != 0
