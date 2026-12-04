"""Regression cases for revisit coverage integrity (owner-authorized narrow exception).

Five discriminating cases: an opportunity that fires while another structured
reference is unassessed or unparsed; prose beside complete structured references;
the parser's reference cap; and non-object knowledge records. Structured-reference
coverage and whole-condition coverage are distinct and must stay so.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from sensemaking_skills import patch_rehearsal
from sensemaking_skills.semantic_architecture import possibility_revisit
from sensemaking_skills.semantic_architecture.possibility_revisit import (
    _claims_at_commit, parse_revisit_condition,
)

SHA = "a" * 40
CHANGED = {"path": "src/ex.py", "before_sha256": "1" * 64, "after_sha256": "2" * 64}


def _sweep(monkeypatch, condition: str) -> dict:
    claims = {"opp:one": {"id": "opp:one", "kind": "opportunity", "statement": "s",
                          "attributes": {"revisit_when": condition}}}
    monkeypatch.setattr(patch_rehearsal, "_claims_at_commit", lambda root, sha: claims)
    return patch_rehearsal._revisit_sweep_context(
        Path("."), SHA, [CHANGED], {}, {}, limit=10,
    )


def test_fired_opportunity_with_unassessed_claim_reference_is_partial(monkeypatch):
    # The latent case: the file reference fires, the claim reference is not assessed.
    result = _sweep(monkeypatch, "Revisit when file:src/ex.py changes or claim:poss:other changes.")
    assert result["counts"]["FIRED"] == 1
    fired = result["fired"][0]
    assert fired["coverage_status"] == "PARTIAL"
    assert fired["condition_coverage"] == "STRUCTURED_REFERENCES_INCOMPLETE"
    assert result["coverage_status"] == "PARTIAL"
    assert [item["claim_id"] for item in result["structured_boundaries"]] == ["opp:one"]


def test_fired_opportunity_with_unparsed_token_is_partial(monkeypatch):
    # A '#' inside a file reference is an unparsed token, so the condition is not fully assessed.
    result = _sweep(monkeypatch, "Revisit when file:src/ex.py changes or file:src/ex.py#helper changes.")
    assert result["counts"]["FIRED"] == 1
    assert result["fired"][0]["coverage_status"] == "PARTIAL"
    assert result["coverage_status"] == "PARTIAL"
    assert result["structured_boundaries"][0]["unparsed_refs_total"] == 1


def test_prose_beside_complete_structured_references_keeps_structured_label(monkeypatch):
    # Prose never makes a complete structured scope PARTIAL. It is disclosed separately.
    result = _sweep(monkeypatch, "Revisit when the ledger changes and file:src/other.py changes.")
    assert result["counts"]["NO_MATCH"] == 1
    assert result["coverage_status"] == "COMPLETE_FOR_STRUCTURED_REFS"
    assert result["condition_coverage"] == "UNINTERPRETED_TEXT_REMAINS"
    assert result["with_unstructured_text"] == 1
    assert result["structured_boundaries"] == []


def test_reference_cap_is_truncation_not_a_malformed_token():
    within_cap = ", ".join(f"file:src/f{i}.py" for i in range(8))
    parsed = parse_revisit_condition(within_cap + ", file:src/x.py#name")
    assert len(parsed["refs"]) == 8
    assert parsed["truncated"] is False
    assert parsed["over_limit_refs"] == []
    assert parsed["unparsed_refs"] == ["file:src/x.py#name"]

    over_cap = ", ".join(f"file:src/f{i}.py" for i in range(9))
    parsed = parse_revisit_condition(over_cap)
    assert len(parsed["refs"]) == 8
    assert parsed["truncated"] is True
    assert parsed["over_limit_refs"] == ["file:src/f8.py"]
    assert parsed["unparsed_refs"] == ["file:src/f8.py"]


def test_non_object_claim_record_is_a_value_error_not_an_attribute_error(monkeypatch):
    def fake_git(root, *args):
        if args[0] == "ls-tree":
            return "100644 blob " + "b" * 40 + "\t.sensemaking/knowledge/pack.json\x00"
        if args[0] == "show":
            return json.dumps({"claims": [5]})
        raise AssertionError(args)

    monkeypatch.setattr(possibility_revisit, "guarded_git_text", fake_git)
    with pytest.raises(ValueError, match="not an object"):
        _claims_at_commit(Path("."), SHA)
