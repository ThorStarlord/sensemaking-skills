"""Which reviewed records cite evidence that has changed, computed from Git alone."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

import pytest
from click.testing import CliRunner

from sensemaking_skills.cli import cli
from sensemaking_skills.semantic_architecture.evidence_recheck import recheck_evidence

PACK = ".sensemaking/knowledge/records.json"
SOURCE = "def limit():\n    return 'forty attempts per hour'\n"


def git(repo: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True,
                          text=True, encoding="utf-8").stdout.strip()


def commit(repo: Path, message: str = "change", **files: str | None) -> str:
    for name, text in files.items():
        path = repo / name.replace("__", "/")
        path = path if path.suffix else path.with_suffix(".py")
        if text is None:
            path.unlink()
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8", newline="\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", message)
    return git(repo, "rev-parse", "HEAD")


def claim(identifier: str, *refs: str, statement: str = "The limit is forty.") -> dict:
    return {"id": identifier, "kind": "observation", "statement": statement, "authority_kind": "document",
            "authority_ref": "app.py", "evidence_refs": list(refs), "attributes": {}}


def write_pack(repo: Path, *claims: dict, relations: list | None = None) -> None:
    path = repo / PACK
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"schema_version": 2, "claims": list(claims),
                                "relations": relations or []}, indent=1), encoding="utf-8", newline="\n")


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    root = tmp_path / "repo"
    root.mkdir()
    git(root, "init", "-q", "-b", "main")
    for key, value in (("user.name", "T"), ("user.email", "t@example.invalid"), ("core.autocrlf", "false")):
        git(root, "config", key, value)
    write_pack(root, claim("observation:line", "file:app.py:line:2"), claim("observation:file", "file:app.py"),
               claim("observation:other", "file:other.py"))
    commit(root, app=SOURCE, other="OTHER = 1\n")
    return root


def statuses(repo: Path, **options) -> dict[str, str]:
    return {r["id"]: r["status"] for r in recheck_evidence(repo, **options)["records"]}


def test_separates_lost_passages_from_unrelated_edits(repo):
    assert set(statuses(repo).values()) == {"unchanged"}

    commit(repo, app="import os\n\n" + SOURCE)
    assert statuses(repo) == {"observation:line": "anchor_intact", "observation:file": "source_changed",
                              "observation:other": "unchanged"}

    commit(repo, app=SOURCE.replace("forty", "ninety"))
    result = recheck_evidence(repo)
    first = result["records"][0]
    assert (first["id"], first["status"]) == ("observation:line", "anchor_lost")
    assert "forty attempts" in first["sources"][0]["cited_text"]
    assert "ninety attempts" in first["sources"][0]["nearest_current_line"]
    assert result["semantic_truth_established"] is False

    # Unlike an index build, a deleted source marks its own records and nothing else.
    commit(repo, app=None)
    assert statuses(repo) == {"observation:line": "source_missing", "observation:file": "source_missing",
                              "observation:other": "unchanged"}


def test_baseline_is_when_this_record_was_written_not_when_its_pack_changed(repo):
    commit(repo, app=SOURCE.replace("forty", "ninety"))
    pack = json.loads((repo / PACK).read_text(encoding="utf-8"))
    pack["claims"].append(claim("observation:new", "file:app.py:line:2"))
    write_pack(repo, *pack["claims"])
    commit(repo)
    assert statuses(repo)["observation:line"] == "anchor_lost"
    assert statuses(repo)["observation:new"] == "unchanged"

    pack["claims"][0]["statement"] = "The limit is ninety."
    write_pack(repo, *pack["claims"])
    commit(repo)
    assert statuses(repo)["observation:line"] == "unchanged"


def test_merge_does_not_move_a_baseline(repo):
    git(repo, "switch", "-qc", "topic")
    write_pack(repo, claim("observation:topic", "file:app.py:line:2"))
    commit(repo)
    git(repo, "switch", "-q", "main")
    commit(repo, app=SOURCE.replace("forty", "ninety"))
    git(repo, "merge", "-q", "--no-ff", "-m", "merge", "topic")
    # Written beside "forty" on the branch; the mainline had already moved on.
    assert statuses(repo)["observation:topic"] == "anchor_lost"


def test_superseded_records_are_skipped_and_unknowns_stay_unknown(repo, tmp_path):
    write_pack(repo, claim("observation:line", "file:app.py:line:2"), claim("observation:url", "https://example.invalid/x"),
               relations=[{"id": "r", "subject": "observation:url", "predicate": "supersedes",
                           "object": "observation:line"}])
    commit(repo)
    assert statuses(repo) == {"observation:url": "not_assessed"}

    write_pack(repo, claim("observation:line", "file:app.py:line:2"))
    commit(repo)
    commit(repo, app=SOURCE.replace("forty", "ninety"))
    clone = tmp_path / "clone"
    subprocess.run(["git", "clone", "-q", "--depth", "1", repo.as_uri(), str(clone)], check=True)
    # The record's history is missing, so "unchanged" would be a guess.
    assert statuses(clone) == {"observation:line": "not_assessed"}


def test_damaged_pack_is_reported_and_the_rest_still_read(repo):
    commit(repo, **{".sensemaking__knowledge__broken.json": "{not json"})
    result = recheck_evidence(repo)
    assert ".sensemaking/knowledge/broken.json" in result["unreadable"]
    assert result["records_checked"] == 3


def test_pinned_quote_survives_rewrapping(repo):
    record = claim("observation:quote", statement="Quoted.")
    record["attributes"] = {"continuity_v1": {"sources": [
        {"path": "notes.md", "quote": "the limit is forty attempts", "line": 1}]}}
    write_pack(repo, record)
    commit(repo, **{"notes.md": "Here the limit is forty attempts.\n"})
    commit(repo, **{"notes.md": "Here the limit\nis forty attempts.\n"})
    assert statuses(repo) == {"observation:quote": "anchor_intact"}
    commit(repo, **{"notes.md": "Here the limit is ninety attempts.\n"})
    assert statuses(repo) == {"observation:quote": "anchor_lost"}


def test_cli_lists_what_to_reread_and_narrows_to_a_path(repo):
    commit(repo, app=SOURCE.replace("forty", "ninety \u2192"))
    def run(*args):
        result = CliRunner().invoke(cli, ["semantic", "knowledge-recheck", "--repo", str(repo), *args])
        assert result.exit_code == 0, result.output
        return result.output
    text = run()
    assert text.isascii()
    assert "observation:line" in text and "observation:file" not in text and "2 more records not listed" in text
    assert "observation:file" in run("--path", "app.py") and "observation:other" not in run("--path", "app.py")
    payload = json.loads(run("--json", "--all", "--limit", "1"))
    assert len(payload["records"]) == 1 and payload["records_omitted"] == 2


def test_never_reports_a_doubtful_passage_as_present(repo):
    twice = "def f():\n    return default_value\n\ndef g():\n    return default_value\n"
    quote = claim("observation:quote")
    quote["attributes"] = {"continuity_v1": {"sources": [{"path": "notes.md", "quote": "limit = 40", "line": 1}]}}
    odd = claim("observation:odd", "file:../outside.md", "file:app.py:line:999")
    write_pack(repo, claim("observation:twin", "file:app.py:line:2"), quote, odd)
    commit(repo, app=twice, **{"notes.md": "limit = 40\n"})
    assert statuses(repo) == {"observation:twin": "unchanged", "observation:quote": "unchanged",
                              "observation:odd": "not_assessed"}
    commit(repo, app=twice.split("\n\n")[1], **{"notes.md": "limit = 400\n"})
    assert statuses(repo)["observation:twin"] == statuses(repo)["observation:quote"] == "source_changed"


def test_unreadable_history_leaves_the_baseline_unknown(repo):
    good = (repo / PACK).read_text(encoding="utf-8")
    commit(repo, **{".sensemaking__knowledge__records.json": "<<<<<<< conflict"})
    commit(repo, app=SOURCE.replace("forty", "ninety"))
    commit(repo, **{".sensemaking__knowledge__records.json": good})
    assert statuses(repo)["observation:line"] == "not_assessed"


def test_one_malformed_claim_does_not_hide_the_others(repo):
    pack = json.loads((repo / PACK).read_text(encoding="utf-8"))
    broken = {**claim("observation:broken"), "attributes": ["x"]}
    write_pack(repo, *pack["claims"], broken)
    commit(repo)
    result = recheck_evidence(repo, paths=("app.py", "./app.py"))
    assert result["unreadable"] == {f"{PACK}#observation:broken": "citations are malformed"}
    assert result["records_checked"] == 2
    assert result["paths_cited_by_no_record"] == {"./app.py": "NOT_FOUND_AT_REF"}


def test_repository_without_records(tmp_path):
    git(tmp_path, "init", "-q")
    git(tmp_path, "-c", "user.name=T", "-c", "user.email=t@example.invalid", "commit", "-q", "--allow-empty", "-m", "x")
    assert recheck_evidence(tmp_path)["records_checked"] == 0


def test_index_build_refuses_a_bad_destination_before_building(repo, monkeypatch):
    def never(*_args, **_kwargs):
        raise AssertionError("snapshot was built before the destination was checked")
    monkeypatch.setattr("sensemaking_skills.semantic_architecture.knowledge_sources.build_knowledge_snapshot", never)
    result = CliRunner().invoke(cli, [
        "semantic", "knowledge-build", "--repo", str(repo), "--repository", "t/t",
        "--target-ref", git(repo, "rev-parse", "HEAD"), "--db", str(repo / "index.db"), "--temporary-checkout"])
    assert result.exit_code != 0 and "outside the target Git checkout" in result.output


def test_audit_discloses_commit_pins_it_does_not_compare(repo, tmp_path):
    from sensemaking_skills.semantic_architecture.knowledge_sources import build_knowledge_snapshot
    from sensemaking_skills.semantic_architecture.knowledge_store import audit_knowledge_sources, store_snapshot

    first = git(repo, "rev-parse", "HEAD")
    write_pack(repo, claim("observation:pin", f"git:{first}:app.py:line:2"))
    indexed = commit(repo)
    db = tmp_path / "index.db"
    store_snapshot(db, build_knowledge_snapshot(repo, repository="t/t", target_ref=indexed), source_root=repo)
    current = commit(repo, app=SOURCE.replace("forty", "ninety"))
    audit = audit_knowledge_sources(
        db, repository="t/t", indexed_ref=indexed, current_repo_root=repo, current_ref=current)
    assert audit["source_status_counts"]["source_changed"] == 0
    assert audit["records_with_uncompared_commit_pins"] == 1
    assert statuses(repo) == {"observation:pin": "anchor_lost"}
