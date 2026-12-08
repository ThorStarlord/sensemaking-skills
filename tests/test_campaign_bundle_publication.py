"""Campaign transfer preserves its last good bundle across failed export."""
from __future__ import annotations

import hashlib
import json
import zipfile
from dataclasses import replace

import pytest
from click.testing import CliRunner

from sensemaking_skills.campaign_semantics import CampaignState, TransitionRecord
from sensemaking_skills.campaigns import CampaignService
from sensemaking_skills.campaigns.bundle import (
    BUNDLE_FORMAT, BUNDLE_VERSION, MANIFEST_NAME,
    CampaignBundleService, CampaignBundleDiagnostic, CampaignBundleVerification,
)
from sensemaking_skills.campaigns import _portable_archive
from sensemaking_skills.cli import cli


def _workspace(tmp_path):
    workspace = tmp_path / "campaign"
    service = CampaignService(workspace)
    service.initialize(CampaignState(
        campaign_id="CMP-TRANSFER", mission="continue a bounded responsibility",
        status="active", current_state="inspect",
        established_facts=("A reviewed source is available",),
    ))
    service.record_transition(
        new_state=replace(service.resume().state, current_state="review"),
        transition=TransitionRecord(id="T1", from_state="inspect", to_state="review",
                                    evidence=(), decision="review the source", authority=None),
    )
    return workspace


def _files(root):
    return {p.relative_to(root).as_posix(): p.read_bytes()
            for p in root.rglob("*") if p.is_file()}


def _invoke(*args):
    return CliRunner().invoke(cli, ["campaign", *map(str, args), "--json"])


def _assert_success(result):
    assert result.exit_code == 0, result.output
    return json.loads(result.output)


def _legacy_bundle(path, members):
    manifest = {"format": BUNDLE_FORMAT, "format_version": BUNDLE_VERSION,
                "semantic_truth_established": False, "files": [
                    {"path": name, "sha256": hashlib.sha256(data).hexdigest(), "size": len(data)}
                    for name, data in members]}
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr(MANIFEST_NAME, json.dumps(manifest))
        for name, data in members:
            archive.writestr(name, data)


def test_transfer_roundtrip_and_legacy_readability(tmp_path):
    workspace = _workspace(tmp_path)
    before = _files(workspace)
    bundle = tmp_path / "handoff.zip"
    second = tmp_path / "again.zip"
    exported = _assert_success(_invoke("bundle-export", "--workspace", workspace, "--output", bundle))
    assert exported["ok"] and not exported["semantic_truth_established"]
    CampaignBundleService(workspace).export(second)
    assert bundle.read_bytes() == second.read_bytes()
    assert _assert_success(_invoke("bundle-verify", "--bundle", bundle))["ok"]
    assert _assert_success(_invoke("bundle-inspect", "--bundle", bundle))["valid"]
    capsule = _assert_success(_invoke("bundle-resume-context", "--bundle", bundle, "--profile", "minimal"))
    assert capsule["current_state"] == "review"
    assert capsule["durable_import_performed"] is False
    graph = _assert_success(_invoke("bundle-graph", "--bundle", bundle))
    assert graph["ok"] and graph["durable_import_performed"] is False
    imported = tmp_path / "receiving"
    assert _assert_success(_invoke("bundle-import", "--bundle", bundle, "--workspace", imported))["ok"]
    assert _files(imported) == before == _files(workspace)
    assert CampaignService(imported).validate().valid
    assert CampaignService(imported).resume().state.current_state == "review"
    legacy = tmp_path / "legacy.zip"
    _legacy_bundle(legacy, list(before.items()))
    assert CampaignBundleService.verify(legacy).valid
    assert _files(CampaignBundleService.import_bundle(legacy, tmp_path / "legacy-import")) == before


@pytest.mark.parametrize("failure", ["write", "verify", "replace"])
def test_failed_publication_keeps_last_good_bundle(tmp_path, monkeypatch, failure):
    workspace = _workspace(tmp_path)
    output = tmp_path / "handoff.zip"
    service = CampaignBundleService(workspace)
    service.export(output)
    original = output.read_bytes()
    (workspace / "new-evidence.md").write_text("later evidence", encoding="utf-8")
    def fail(*args, **kwargs):
        raise OSError("injected publication failure")
    with monkeypatch.context() as m:
        if failure == "write":
            m.setattr(_portable_archive.ZipFile, "writestr", fail)
        elif failure == "verify":
            m.setattr(_portable_archive.ZipFile, "testzip", lambda self: MANIFEST_NAME)
        else:
            m.setattr(_portable_archive.os, "replace", fail)
        result = _invoke("bundle-export", "--workspace", workspace, "--output", output)
        assert result.exit_code != 0, result.output
    assert output.read_bytes() == original
    assert service.verify(output).valid
    assert not list(tmp_path.glob(".skill-archive-*.tmp"))
    service.export(output)
    assert output.read_bytes() != original and service.verify(output).valid


@pytest.mark.parametrize("kind", ["case-alias", "backslash"])
def test_refused_source_preserves_existing_destination(tmp_path, kind):
    workspace = _workspace(tmp_path)
    output = tmp_path / "handoff.zip"
    CampaignBundleService(workspace).export(output)
    original = output.read_bytes()
    if kind == "case-alias":
        # The two names are distinct on case-sensitive filesystems only.
        (workspace / "Case.md").write_text("first", encoding="utf-8")
        (workspace / "case.md").write_text("second", encoding="utf-8")
        if len([p for p in workspace.iterdir() if p.name.casefold() == "case.md"]) != 2:
            pytest.skip("case-sensitive fixture requires distinct names")
    else:
        name = "bad\\name.json"
        if (workspace / name).name != name:
            pytest.skip("host treats backslash as a separator")
        (workspace / name).write_text("{}", encoding="utf-8")
    result = _invoke("bundle-export", "--workspace", workspace, "--output", output)
    assert result.exit_code != 0
    assert output.read_bytes() == original
    assert CampaignBundleService.verify(output).valid


@pytest.mark.parametrize("names", [
    ("C:/outside.txt",), ("a/./b",), ("a//b",), ("a/../b",),
    ("A.txt", "a.txt"), ("file", "file/child"), ("DIR/child", "dir"),
])
def test_import_rejects_ambiguous_or_nonportable_member_names(tmp_path, names):
    bundle = tmp_path / "ambiguous.zip"
    _legacy_bundle(bundle, [(name, b"test") for name in names])
    result = CampaignBundleService.verify(bundle)
    assert not result.valid
    assert {d.code for d in result.diagnostics} & {"BUNDLE_UNSAFE_MEMBER", "BUNDLE_MEMBER_CONFLICT"}
    target = tmp_path / "imported"
    with pytest.raises(ValueError, match="verification failed"):
        CampaignBundleService.import_bundle(bundle, target)
    assert not target.exists()


def test_cli_does_not_claim_export_success_when_postcheck_fails(tmp_path, monkeypatch):
    workspace = _workspace(tmp_path)
    monkeypatch.setattr(CampaignBundleService, "verify", staticmethod(lambda path:
        CampaignBundleVerification(False, (CampaignBundleDiagnostic("BUNDLE_READ_FAILED", "postcheck"),), 0, None)))
    result = _invoke("bundle-export", "--workspace", workspace, "--output", tmp_path / "handoff.zip")
    assert result.exit_code != 0
    assert "BUNDLE_READ_FAILED" in result.output
    assert "CAMPAIGN_BUNDLE_EXPORTED" not in result.output
