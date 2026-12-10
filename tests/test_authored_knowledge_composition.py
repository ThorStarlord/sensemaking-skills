"""Same-object co-development preserves authored contributions, not just files."""
from __future__ import annotations

import json
import subprocess

import pytest
from click.testing import CliRunner

from sensemaking_skills.cli import cli
from sensemaking_skills.semantic_architecture.authored_composition import verify_record_composition


def claim(identifier, statement, **attrs):
    return {"id": identifier, "kind": "hypothesis", "statement": statement,
            "epistemic_status": "hypothetical", "authority_kind": "hypothesis",
            "authority_ref": "purpose.md", "evidence_refs": ["file:purpose.md"], "attributes": attrs}


def relation(identifier, subject, object_):
    return {"id": identifier, "subject": subject, "predicate": "references", "object": object_,
            "epistemic_status": "hypothetical", "evidence_refs": ["file:purpose.md"]}


def pack(claims, relations=()):
    return (json.dumps({"schema_version": 1, "claims": claims, "relations": list(relations)},
                       indent=2) + "\n").encode()


@pytest.mark.parametrize("existing", [False, True])
def test_shared_pack_joint_authorship(tmp_path, existing):
    repo = tmp_path / "repo"
    repo.mkdir()
    path = ".sensemaking/knowledge/design.json"
    dest = repo / path
    dest.parent.mkdir(parents=True)
    (dest.parent / ".keep").write_text("")
    (repo / "purpose.md").write_text("Develop a shared design without erasing the original argument.\n")
    original = [claim("hyp:base", "Preserve accountability")] if existing else []
    if existing:
        dest.write_bytes(pack(original))

    def git(*args):
        return subprocess.check_output(["git", *args], cwd=repo)

    git("init", "-q")
    git("add", ".")
    git("-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-qm", "base")
    sha = git("rev-parse", "HEAD").decode().strip()

    def candidate(name, data):
        dest.write_bytes(data)
        if not existing:
            git("add", "-N", path)
        patch = tmp_path / f"{name}.patch"
        patch.write_bytes(git("diff", "--", path))
        git("reset", "-q", "HEAD", "--", path)
        if existing:
            git("checkout", "--", path)
        else:
            dest.unlink()
        return patch

    a = claim("hyp:design", "A shared design can be revised")
    b = claim("hyp:critic", "Retain the source of a criticism")
    edge = relation("rel:critic-design", b["id"], a["id"])
    synth = claim("hyp:joint", "A revised design can preserve the criticism as a separate premise")
    extra = relation("rel:joint-critic", synth["id"], b["id"])
    pa = candidate("a", pack(original + [a]))
    pb = candidate("b", pack(original + [b], [edge]))
    pj = candidate("joint", pack(original + [a, b, synth], [edge, extra]))
    lost = candidate("lost", pack(original + [a, synth], [relation("rel:joint-a", synth["id"], a["id"])]))
    assert git("status", "--porcelain") == b""
    runner = CliRunner()
    args = ["semantic", "intervention-compose", "--repo", str(repo), "--ref", sha,
            "--patch-a", str(pa), "--patch-b", str(pb), "--knowledge-pack-a", path,
            "--knowledge-pack-b", path, "--resolved-path", path, "--json"]
    result = runner.invoke(cli, args + ["--resolved-patch", str(pj), "--output", str(tmp_path / "out.patch")])
    assert result.exit_code == 0, result.output
    payload = json.loads(result.output)
    assert payload["status"] == "DRAFT_WRITTEN"
    assert payload["component_preflight"]["a"] == "MECHANICALLY_VALID"
    assert payload["component_preflight"]["b"] != "MECHANICALLY_VALID"
    assert payload["joint_preflight"] == "MECHANICALLY_VALID"
    assert (tmp_path / "out.patch").read_bytes() == pj.read_bytes()
    view = payload["knowledge_record_composition"][0]
    assert view["counts"] == {"A": 1, "B": 2, "BOTH": 0, "JOINT_AUTHORED": 2,
                               "UNCHANGED_BASE": len(original)}
    assert view["status"] == "RECORD_FIELDS_PRESERVED"
    assert not payload["source_versions_verified"] and not view["semantic_preservation_established"]
    assert not payload["active_checkout_changed"] and not payload["candidate_bytes_indexed"]
    assert not payload["action_authorized"]
    rejected = runner.invoke(cli, args + ["--resolved-patch", str(lost), "--output", str(tmp_path / "lost-out.patch")])
    assert rejected.exit_code != 0 and "does not preserve required record" in rejected.output
    assert not (tmp_path / "lost-out.patch").exists()
    assert git("status", "--porcelain") == b""


def test_record_composition_conflict_and_type_preservation():
    original = claim("hyp:shared", "original", weight=True)
    left = claim("hyp:shared", "left", weight=True)
    right = claim("hyp:shared", "right", weight=True)
    with pytest.raises(ValueError, match="conflicting shared knowledge record edits"):
        verify_record_composition(pack([original]), pack([left]), pack([right]), pack([right]), limit=25)
    b = claim("hyp:b", "separate")
    a = claim("hyp:a", "separate")
    joint = pack([a, b, claim("hyp:shared", "original", weight=1)])
    with pytest.raises(ValueError, match="does not preserve required record"):
        verify_record_composition(pack([original]), pack([original, a]), pack([original, b]), joint, limit=25)
    # An identical changed field is retained once; independent changes are not lost.
    view = verify_record_composition(pack([original]), pack([left, a]), pack([left, b]),
                                     pack([b, a, left]), limit=1)
    assert view["counts"] == {"A": 1, "B": 1, "BOTH": 1, "JOINT_AUTHORED": 0, "UNCHANGED_BASE": 0}
    assert view["record_changes_omitted"] == 2
    with pytest.raises(ValueError, match="duplicate JSON object key"):
        verify_record_composition(None, pack([a]), pack([b]),
                                  b'{"schema_version":1,"schema_version":1,"claims":[],"relations":[]}', limit=25)
    source = pack([claim("hyp:shared", "decimal", weight=1.1)])
    near = source.replace(b"1.1", b"1.100000000000000000001")
    with pytest.raises(ValueError, match="does not preserve required record"):
        verify_record_composition(source, pack([a, claim("hyp:shared", "decimal", weight=1.1)]),
                                  pack([b, claim("hyp:shared", "decimal", weight=1.1)]),
                                  pack([a, b, claim("hyp:shared", "decimal", weight=1.1)]).replace(b"1.1", b"1.100000000000000000001"),
                                  limit=25)
    assert near != source
