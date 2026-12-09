"""Authored default syntax is a different operand from declaration shape."""
from __future__ import annotations

import json
import subprocess

from click.testing import CliRunner

from sensemaking_skills.cli import cli
from sensemaking_skills.prospective_contrast import _default_literal_contrast
from sensemaking_skills.semantic_architecture.prospective_source import _declared_signature


def signature(source):
    return _declared_signature(source.encode(), "contract.py", "query")


def test_literals_preserve_exact_syntax_and_withhold_other_expressions():
    result = signature('def query(a=0x10, /, b=-2.5, *, flag=False, omitted=None, required, '
                       'text="private", dynamic=call(), seq=(), huge=' + '9' * 129 + '): pass\n')
    rows = {r["parameter"]: r for r in result["authored_default_literals"]}
    assert {p: rows[p]["literal_expression"] for p in ("a", "b", "flag", "omitted")} == {
        "a": "0x10", "b": "-2.5", "flag": "False", "omitted": "None",
    }
    assert "required" not in rows
    for p in ("text", "dynamic", "seq", "huge"):
        assert rows[p]["status"] == "NOT_ASSESSED" and rows[p]["literal_expression"] is None
    assert rows["huge"]["reason"] == "DEFAULT_LITERAL_BOUND_EXCEEDED"
    assert all(r["evidence_ref"] == "file:contract.py:line:1" for r in rows.values())
    assert "private" not in json.dumps(result)
    multiline = signature("def query(*, a=-(\n    2\n)): pass\n")
    assert multiline["authored_default_literals"][0]["reason"] == "DEFAULT_LITERAL_BOUND_EXCEEDED"


def test_contrast_preserves_absence_and_unsupported_roles():
    a = signature("def query(*, flag=False, same=None, base_only=1, b, removed=2, expr=call()): pass\n")
    b = signature("def query(*, flag=True, same=None, base_only, b=3, expr=call()): pass\n")
    rows = {r["parameter"]: r for r in _default_literal_contrast(a, b)["parameters"]}
    assert rows["flag"]["assessment"] == "DIFFERENT_LITERAL_SYNTAX"
    assert rows["same"]["assessment"] == "SAME_LITERAL_SYNTAX"
    assert rows["base_only"]["assessment"] == "DEFAULT_ONLY_A"
    assert rows["b"]["assessment"] == "DEFAULT_ONLY_B"
    assert rows["removed"]["assessment"] == "NOT_COMPARABLE" and not rows["removed"]["parameter_present_b"]
    assert rows["expr"]["assessment"] == "NOT_COMPARABLE"
    assert _default_literal_contrast(a, signature("@decorator\ndef query(): pass\n")) == {
        "assessment": "NOT_ASSESSED", "parameters": [],
    }
    assert _default_literal_contrast(a, {k: v for k, v in b.items() if k != "authored_default_literals"})["assessment"] == "NOT_ASSESSED"


def test_actual_paired_cli_distinguishes_defaults_without_changing_shape(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()
    path = repo / "contract.py"
    original = "def query(*, context=False): return context\ndef call(): return query()\n"
    path.write_text(original)

    def git(*args):
        return subprocess.check_output(["git", *args], cwd=repo)

    git("init", "-q")
    git("add", ".")
    git("-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-qm", "base")
    ref = git("rev-parse", "HEAD").decode().strip()
    patches = []
    for name, source in (("a", original.replace("return context", "return bool(context)")),
                         ("b", original.replace("context=False", "context=True"))):
        path.write_text(source)
        patch = tmp_path / f"{name}.patch"
        patch.write_bytes(git("diff", "--", "contract.py"))
        patches.append(patch)
    git("restore", "--", "contract.py")
    args = ["semantic", "patch-rehearsal-contrast", "--repo", str(repo), "--ref", ref,
            "--patch-a", str(patches[0]), "--patch-b", str(patches[1]), "--json"]
    for side in ("a", "b"):
        for symbol in ("query", "call"):
            args.extend([f"--call-contract-focus-{side}", f"contract.py#{symbol}"])
    result = CliRunner().invoke(cli, args)
    assert result.exit_code == 0, result.output
    payload = json.loads(result.output)
    row = next(r for r in payload["contract_focus_contrast"] if r["symbol"] == "query")
    assert row["candidate_declaration_shape_contrast"] == "SAME_REPORTED_DECLARATION_SHAPE"
    difference = row["candidate_default_literal_contrast"]["parameters"][0]
    assert difference["assessment"] == "DIFFERENT_LITERAL_SYNTAX"
    assert difference["a"]["literal_expression"] == "False" and difference["b"]["literal_expression"] == "True"
    for side in ("candidate_a", "candidate_b"):
        contexts = payload[side]["candidate_call_contract_set"]["focuses"]
        context = next(r["context"] for r in contexts if r["symbol"] == "query")
        assert context["runtime_binding_established"] is False
        assert any(c["against_candidate"]["status"] == "BINDABLE_BY_DECLARATION"
                   for group in context["call_groups"] for c in group["calls"])
    assert not payload["target_code_executed"] and not payload["selection_performed"]
    assert git("status", "--porcelain") == b""
