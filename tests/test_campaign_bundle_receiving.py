"""Receiving operations must consume the archive and manifest they checked."""
from __future__ import annotations

import json
import os
import zipfile
from pathlib import Path

import pytest
from click.testing import CliRunner

from sensemaking_skills.campaign_semantics import CampaignState
from sensemaking_skills.campaigns import CampaignService
from sensemaking_skills.campaigns.bundle import CampaignBundleService, MANIFEST_NAME
from sensemaking_skills.cli import cli


def _files(root):
    return {p.relative_to(root).as_posix(): p.read_bytes()
            for p in root.rglob("*") if p.is_file()}


def _fixture(tmp_path):
    workspace = tmp_path / "source"
    CampaignService(workspace).initialize(CampaignState(
        campaign_id="CMP-RECEIVE", mission="recover the reviewed responsibility",
        status="active", current_state="review",
    ))
    (workspace / "evidence.txt").write_bytes(b"reviewed evidence")
    bundle = tmp_path / "transfer.zip"
    CampaignBundleService(workspace).export(bundle)
    with zipfile.ZipFile(bundle) as archive:
        manifest = json.loads(archive.read(MANIFEST_NAME))
        members = {name: archive.read(name) for name in archive.namelist()}
    # Replacement is a well-formed ZIP, but not an integrity-valid bundle.
    # Its manifest still binds the old evidence; a second metadata field also
    # differs so inspection cannot accidentally pass by seeing the same list.
    changed = json.loads(members[MANIFEST_NAME])
    changed["files"][0]["sha256"] = "0" * 64
    members[MANIFEST_NAME] = json.dumps(changed).encode("utf-8")
    members["evidence.txt"] = b"substituted evidence"
    replacement = tmp_path / "replacement.zip"
    with zipfile.ZipFile(replacement, "w") as archive:
        for name, data in members.items():
            archive.writestr(name, data)
    assert CampaignBundleService.verify(bundle).valid
    assert not CampaignBundleService.verify(replacement).valid
    return workspace, bundle, replacement, manifest


def _replace_after_first_close(monkeypatch, bundle, replacement):
    original = zipfile.ZipFile
    observed = []

    class ReplaceAfterClose(original):
        def __init__(self, file, mode="r", *args, **kwargs):
            self._replace_on_close = False
            super().__init__(file, mode, *args, **kwargs)
            if mode == "r" and isinstance(file, (str, os.PathLike)) and Path(file) == bundle:
                observed.append("opened")
                self._replace_on_close = len(observed) == 1

        def close(self):
            replace = self._replace_on_close
            self._replace_on_close = False
            super().close()
            if replace:
                os.replace(replacement, bundle)

    monkeypatch.setattr(zipfile, "ZipFile", ReplaceAfterClose)
    return observed


def _invoke(*args):
    return CliRunner().invoke(cli, ["campaign", *map(str, args), "--json"])


@pytest.mark.parametrize("operation", ["bundle-import", "bundle-inspect", "bundle-resume-context", "bundle-graph"])
def test_receiving_command_uses_one_checked_archive(tmp_path, monkeypatch, operation):
    workspace, bundle, replacement, manifest = _fixture(tmp_path)
    destination = tmp_path / "receiving"
    observed = _replace_after_first_close(monkeypatch, bundle, replacement)
    args = [operation, "--bundle", bundle]
    if operation == "bundle-import":
        args += ["--workspace", destination]
    result = _invoke(*args)
    assert result.exit_code == 0, result.output
    payload = json.loads(result.output)
    if operation == "bundle-import":
        assert _files(destination) == _files(workspace)
        assert CampaignService(destination).validate().valid
    elif operation == "bundle-inspect":
        assert payload["files"] == manifest["files"]
        assert payload["valid"]
    elif operation == "bundle-resume-context":
        assert payload["current_state"] == "review"
        assert payload["durable_import_performed"] is False
    else:
        assert payload["campaign_id"] == "CMP-RECEIVE"
        assert payload["durable_import_performed"] is False
    assert observed == ["opened"]
    # The path has changed, but the just-completed operation is about the
    # original checked archive. A subsequent operation must refuse the new one.
    assert not replacement.exists()
    assert not CampaignBundleService.verify(bundle).valid


@pytest.mark.parametrize("failure", ["changed-bytes", "read-error"])
def test_import_rechecks_bytes_used_for_materialization(tmp_path, monkeypatch, failure):
    _, bundle, _, _ = _fixture(tmp_path)
    original = zipfile.ZipFile.read
    evidence_reads = 0

    def read(archive, name, *args, **kwargs):
        nonlocal evidence_reads
        data = original(archive, name, *args, **kwargs)
        if name == "evidence.txt":
            evidence_reads += 1
            if evidence_reads == 2:
                if failure == "read-error":
                    raise zipfile.BadZipFile("injected CRC failure")
                return b"changed after check"
        return data

    monkeypatch.setattr(zipfile.ZipFile, "read", read)
    destination = tmp_path / "receiving"
    result = _invoke("bundle-import", "--bundle", bundle, "--workspace", destination)
    assert evidence_reads == 2
    assert result.exit_code != 0, result.output
    expected = "BUNDLE_READ_FAILED" if failure == "read-error" else "BUNDLE_DIGEST_MISMATCH"
    assert expected in result.output
    assert not destination.exists()


def test_invalid_input_and_existing_destination_are_not_modified(tmp_path):
    _, bundle, replacement, _ = _fixture(tmp_path)
    destination = tmp_path / "existing"
    destination.mkdir()
    (destination / "keep.txt").write_bytes(b"keep")
    assert _invoke("bundle-import", "--bundle", bundle, "--workspace", destination).exit_code != 0
    assert _files(destination) == {"keep.txt": b"keep"}
    missing = tmp_path / "new" / "workspace"
    assert _invoke("bundle-import", "--bundle", replacement, "--workspace", missing).exit_code != 0
    assert not missing.parent.exists()
    for command in ("bundle-inspect", "bundle-resume-context", "bundle-graph"):
        assert _invoke(command, "--bundle", replacement).exit_code != 0
