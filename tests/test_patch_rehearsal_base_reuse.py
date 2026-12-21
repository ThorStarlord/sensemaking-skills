"""Preserve exact BASE reference evidence while avoiding a second checkout."""
from __future__ import annotations

import json
import subprocess

import pytest
from click.testing import CliRunner

from sensemaking_skills.cli import cli
from sensemaking_skills.semantic_architecture import source_access, source_relationships
from sensemaking_skills.semantic_architecture.source_relationships import (
    _build_direct_reference_set_on_clean_checkout,
    build_committed_direct_reference_set,
)


def _git(repo, *args):
    return subprocess.check_output(["git", *args], cwd=repo)


def _base(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()
    (repo / "api.py").write_text("def first(value=1): return value\n", encoding="utf-8")
    (repo / "other.py").write_text("def second(value=2): return value\n", encoding="utf-8")
    (repo / "consumer.py").write_text(
        "from api import first\nfrom other import second\na = first()\nb = second()\n",
        encoding="utf-8",
    )
    (repo / "bad.py").write_text("def broken(:\n", encoding="utf-8")
    _git(repo, "init", "-q")
    _git(repo, "add", ".")
    _git(repo, "-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-qm", "base")
    return repo, _git(repo, "rev-parse", "HEAD").decode().strip()


def test_actual_rehearsal_reuses_clean_base_for_unchanged_contract_consumers(tmp_path, monkeypatch):
    repo, ref = _base(tmp_path)
    (repo / "api.py").write_text("def first(value): return value\n", encoding="utf-8")
    patch = tmp_path / "candidate.patch"
    patch.write_bytes(_git(repo, "diff", "--", "api.py"))
    _git(repo, "restore", "--", "api.py")
    # Neither the active worktree's changed caller nor the candidate overlay
    # may become the source of the unchanged BASE reference inventory.
    caller = repo / "consumer.py"
    caller.write_text("from api import first\nfrom other import second\na = first(9)\nb = second(9)\n", encoding="utf-8")
    before = _git(repo, "status", "--porcelain"), caller.read_bytes()
    registrations = _git(repo, "worktree", "list", "--porcelain")
    # Other consumers (such as the knowledge snapshot) may legitimately fall
    # back to temporary checkouts. Constrain only the direct-reference seam.
    def reject_extra_checkout(*args, **kwargs):
        raise AssertionError("direct-reference analysis created a redundant BASE checkout")

    monkeypatch.setattr(source_relationships, "temporary_commit_checkout", reject_extra_checkout)
    result = CliRunner().invoke(cli, [
        "semantic", "patch-rehearsal", "--repo", str(repo), "--ref", ref,
        "--patch-file", str(patch), "--call-contract-focus", "api.py#first",
        "--call-contract-focus", "other.py#second", "--include-unchanged-contract-consumers", "--json",
    ])
    assert result.exit_code == 0, result.output
    payload = json.loads(result.output)
    assert payload["base_ref"] == ref and not payload["target_code_executed"]
    assert not payload["action_authorized"] and not payload["active_checkout_patch_applied"]
    assert not payload["patched_bytes_indexed"]
    focuses = {row["symbol"]: row["context"] for row in payload["candidate_call_contract_set"]["focuses"]}
    for symbol, expected in (("first", "SHAPE_MISMATCH"), ("second", "BINDABLE_BY_DECLARATION")):
        group = next(g for g in focuses[symbol]["call_groups"] if g["scope"] == "OTHER_UNCHANGED_FILES")
        assert group["source_verification"]["base_direct_reference_inventory_partial"]
        assert group["source_verification"]["verified_call_occurrences"] == 1
        assert group["source_verification"]["unverified_call_occurrences"] == 0
        assert group["source_verification"]["files"][0]["status"] == "BYTE_IDENTICAL"
        call, = group["calls"]
        assert call["path"] == "consumer.py" and call["call_shape"]["positional_argument_count"] == 0
        assert call["against_base"]["status"] == "BINDABLE_BY_DECLARATION"
        assert call["against_candidate"]["status"] == expected
    assert (_git(repo, "status", "--porcelain"), caller.read_bytes()) == before
    assert _git(repo, "worktree", "list", "--porcelain") == registrations


def test_clean_reuse_refuses_dirty_checkout_and_preserves_standalone_route(tmp_path):
    repo, ref = _base(tmp_path)
    focuses = [("api.py", "first"), ("other.py", "second")]
    with source_access.temporary_commit_checkout(repo, ref, disposable_paths={"consumer.py"}) as checkout:
        reused = _build_direct_reference_set_on_clean_checkout(checkout, ref, focuses, limit=2)
        (checkout / "consumer.py").write_text("pass\n", encoding="utf-8")
        with pytest.raises(ValueError, match="dirty or untracked worktree"):
            _build_direct_reference_set_on_clean_checkout(checkout, ref, focuses, limit=2)
    (repo / "consumer.py").write_text("pass\n", encoding="utf-8")
    assert build_committed_direct_reference_set(repo, ref, focuses, limit=2) == reused
