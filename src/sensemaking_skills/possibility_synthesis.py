"""Optional agent-authored product-possibility synthesis and value hypotheses.

The active agent owns the synthesis: it names a new candidate, states what it
combines, identifies the goals and existing possibilities, capabilities or conditions it derives from, and
records its dimensions, assumptions, contradictions, evidence and claim
ceiling. This module only validates source/revision provenance and materializes
an unreviewed knowledge proposal. It does not generate candidates, rank them,
select a direction, claim realization or authorize work.
"""

from __future__ import annotations

import hashlib
import json
import re
from datetime import date
from pathlib import Path
from typing import Any, Mapping

from .semantic_architecture.authored_identity import (
    iter_committed_authored_packs, tracked_authored_claim_ids,
)
from .semantic_architecture.knowledge import (
    POSSIBILITY_SOURCE_CONDITION_KINDS, read_authored_claim, read_authored_relation,
)
from .semantic_architecture.source_access import (
    committed_file_entries, contained_producer_path as _relative,
    producer_git_text as _git, read_committed_blob, require_unredirected_git_environment,
)

_SLUG = re.compile(r"[a-z0-9][a-z0-9-]{2,70}\Z")
_COMMIT = re.compile(r"[0-9a-f]{40}\Z")
_DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}\Z")
_DIMENSIONS = ("alignment", "ambition", "horizon", "realization")
_ASSUMPTION_KINDS = frozenset(
    {"constraint", "hypothesis", "observation", "decision", "invariant"}
)
_CONTRADICTION_KINDS = frozenset(
    {"opportunity", "hypothesis", "decision", "alternative", "constraint"}
)
_MAX_TEXT = 2400
_MAX_REFS = 8
_VALUE_PREDICTION_FIELDS = (
    "beneficiary", "criterion", "comparison_baseline", "expected_observation",
    "would_change_decision_if", "cost_and_downside",
)


def _string(
    data: Mapping[str, Any], key: str, *, required: bool = True, maximum: int = _MAX_TEXT
) -> str:
    value = data.get(key, "")
    if (
        not isinstance(value, str)
        or len(value) > maximum
        or (required and not value.strip())
    ):
        raise ValueError(
            f"episode.{key} must be a string of at most {maximum} characters"
            + (" and nonempty" if required else "")
        )
    return value.strip()


def _claims_at_revision(
    root: Path, revision: str, *, relations: list[dict] | None = None,
) -> dict[str, dict]:
    claims: dict[str, dict] = {}
    for data in iter_committed_authored_packs(root, revision):
        for record in data.get("claims", []):
            identifier = record.get("id")
            if not isinstance(identifier, str) or not identifier:
                raise ValueError("authored knowledge has an invalid claim id")
            if identifier in claims:
                raise ValueError(f"duplicate authored claim id: {identifier}")
            claims[identifier] = record
        if relations is not None:
            for relation in data.get("relations", []):
                if not isinstance(relation, dict):
                    raise ValueError("authored knowledge has an invalid relation")
                relations.append(relation)
    return claims


def _tracked_paths(root: Path) -> set[str]:
    return set(filter(None, _git(root, "ls-files", "-z").split(chr(0))))


def _known_claim_ids(root: Path, tracked: set[str]) -> set[str]:
    return tracked_authored_claim_ids(root, tracked)


def _refs(
    data: Mapping[str, Any],
    key: str,
    *,
    minimum: int,
    maximum: int,
    prefix: str | None = None,
) -> list[str]:
    raw = data.get(key, [])
    if not isinstance(raw, list) or not minimum <= len(raw) <= maximum:
        raise ValueError(f"episode.{key} must be a list of {minimum}..{maximum} ids")
    if any(not isinstance(item, str) or not item for item in raw):
        raise ValueError(f"episode.{key} ids must be nonempty strings")
    if prefix and any(not item.startswith(prefix) for item in raw):
        raise ValueError(f"episode.{key} ids must start with {prefix}")
    return list(dict.fromkeys(raw))


def _dimensions(data: Mapping[str, Any]) -> dict[str, dict]:
    raw = data.get("dimensions")
    if not isinstance(raw, dict):
        raise ValueError("episode.dimensions must be an object")
    unexpected = set(raw) - set(_DIMENSIONS)
    missing = set(_DIMENSIONS) - set(raw)
    if unexpected or missing:
        raise ValueError(
            "episode.dimensions must contain exactly alignment, ambition, horizon and realization"
        )
    result: dict[str, dict] = {}
    for name in _DIMENSIONS:
        item = raw.get(name)
        if not isinstance(item, dict):
            raise ValueError(f"episode.dimensions.{name} must be an object")
        if set(item) - {"value", "basis", "establishment"}:
            raise ValueError(
                f"episode.dimensions.{name} may contain only value, basis and establishment"
            )
        value = _string(item, "value", maximum=80)
        basis = _string(item, "basis")
        cleaned = {"value": value, "basis": basis}
        if "establishment" in item:
            cleaned["establishment"] = _string(item, "establishment", maximum=40)
        result[name] = cleaned
    if result["realization"]["value"] not in {"HYPOTHETICAL", "NOT_ASSESSED"}:
        raise ValueError(
            "a new synthesis must be HYPOTHETICAL or NOT_ASSESSED; use ordinary "
            "reconciliation to claim implementation"
        )
    return result


def _proposal_episode(
    repo: Path, episode_path: str, output_path: str, *, draft_only: bool,
) -> tuple[Path, str, Path, str, dict]:
    """Resolve the existing exclusive proposal and contained episode boundary."""
    repo = Path(repo).expanduser().resolve()
    root = Path(_git(repo, "rev-parse", "--show-toplevel")).resolve()
    episode_file, episode_relative = _relative(root, episode_path, existing=True)
    output_file, output_relative = _relative(root, output_path, existing=False)
    allowed_parents = (
        (root / ".sensemaking" / "proposals", root / "artifacts" / "history")
        if draft_only else (root / ".sensemaking" / "knowledge",)
    )
    if output_file.parent not in allowed_parents or not output_relative.endswith(".json"):
        if draft_only:
            raise ValueError("draft-only output must be a new .sensemaking/proposals/*.json or artifacts/history/*.json file")
        raise ValueError("output must be a new .sensemaking/knowledge/*.json file")
    if output_file.exists():
        raise ValueError(
            "output already exists; refusing to overwrite a proposal or reviewed record"
        )
    if episode_file.stat().st_size > 131072:
        raise ValueError("episode source exceeds the 128 KiB bounded input limit")

    data = json.loads(episode_file.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("episode input must be a JSON object")
    return root, episode_relative, output_file, output_relative, data


def _episode_origin(root: Path, data: Mapping[str, Any]) -> tuple[str, str, str]:
    actor = _string(data, "actor", maximum=160)
    source_revision = _string(data, "source_revision", maximum=40)
    if not _COMMIT.fullmatch(source_revision):
        raise ValueError("source_revision must be the exact 40-character source commit SHA")
    if (
        _git(root, "rev-parse", "--verify", "--quiet", f"{source_revision}^{{commit}}")
        != source_revision
    ):
        raise ValueError("the source_revision is not available as an exact local Git commit")
    origin_date = _string(data, "origin_date", maximum=10)
    if not _DATE.fullmatch(origin_date):
        raise ValueError("origin_date must be YYYY-MM-DD")
    try:
        if date.fromisoformat(origin_date).isoformat() != origin_date:
            raise ValueError
    except ValueError as exc:
        raise ValueError("origin_date must be a valid calendar date") from exc
    return actor, source_revision, origin_date


def _value_frame(data: Mapping[str, Any]) -> dict[str, str]:
    prediction = data.get("value_prediction")
    if not isinstance(prediction, dict) or set(prediction) != set(_VALUE_PREDICTION_FIELDS):
        raise ValueError(
            "episode.value_prediction must contain exactly "
            + ", ".join(_VALUE_PREDICTION_FIELDS)
        )
    return {key: _string(prediction, key) for key in _VALUE_PREDICTION_FIELDS}


def _episode_evidence(
    root: Path, episode_relative: str, data: Mapping[str, Any], *, label: str,
) -> tuple[set[str], list[str]]:
    tracked = _tracked_paths(root)
    if episode_relative not in tracked:
        raise ValueError(
            f"stage or commit the {label} episode file before preparing a proposal"
        )
    raw_evidence = data.get("evidence_refs")
    if (
        not isinstance(raw_evidence, list)
        or not 1 <= len(raw_evidence) <= 20
        or any(
            not isinstance(ref, str) or not ref.startswith("file:")
            for ref in raw_evidence
        )
    ):
        raise ValueError("evidence_refs must be a nonempty list of tracked file: paths")
    for reference in raw_evidence:
        _, path = _relative(root, reference[5:], existing=True)
        if path not in tracked:
            raise ValueError(f"evidence file is not staged or committed: {path}")
    references = list(dict.fromkeys(["file:" + episode_relative, *raw_evidence]))
    return tracked, references


def _unique_draft_object(pairs: list[tuple[str, Any]]) -> dict:
    result: dict = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key in source_draft")
        result[key] = value
    return result


def _committed_origin_draft(
    root: Path, path: str, revision: str, tracked: set[str], *,
    allow_schema_v1: bool = False,
) -> tuple[dict, dict]:
    """Read one explicitly nominated, still-detached hypothetical origin pack."""
    require_unredirected_git_environment("possibility draft origin")
    parts = path.split("/")
    if (len(parts) != 3 or tuple(parts[:2]) not in {
            ("artifacts", "history"), (".sensemaking", "proposals")}
            or not parts[-1].endswith(".json")):
        raise ValueError("source_draft must name a direct detached JSON draft")
    file, _ = _relative(root, path, existing=True)
    entry = committed_file_entries(root, revision, (path,), literal_objects=True)[path]
    if entry["status"] != "REGULAR_FILE" or not entry["git_object"] or path not in tracked:
        raise ValueError("source_draft must be a tracked regular file at source_revision")
    raw = read_committed_blob(root, entry["git_object"], max_bytes=128 * 1024)
    if file.stat().st_size != len(raw) or file.read_bytes() != raw:
        raise ValueError("source_draft working bytes differ from the committed origin")
    data = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_draft_object)
    # Reject non-finite values (including overflowing JSON numbers) before
    # any output can be written. The original bytes remain separately pinned.
    json.dumps(data, allow_nan=False)
    versions = (1, 2) if allow_schema_v1 else (2,)
    if (not isinstance(data, dict) or set(data) != {"schema_version", "claims", "relations"}
            or type(data["schema_version"]) is not int or data["schema_version"] not in versions
            or not isinstance(data["claims"], list)
            or not isinstance(data["relations"], list)
            or not 1 <= len(data["claims"]) <= 128 or len(data["relations"]) > 256):
        raise ValueError("source_draft must be a bounded origin pack of the supported schema version")
    claim_ids: set[str] = set()
    relation_ids: set[str] = set()
    for item in data["claims"]:
        record = read_authored_claim(item, source_ref="file:" + path, schema_version=data["schema_version"])
        if (record.kind not in {"opportunity", "hypothesis"}
                or record.authority_kind != "hypothesis" or record.epistemic_status != "hypothetical"
                or record.id in claim_ids):
            raise ValueError("source_draft must contain distinct hypothetical opportunities or hypotheses")
        claim_ids.add(record.id)
        if data["schema_version"] == 1:
            read_authored_claim(item, source_ref="file:" + path, schema_version=2)
    for item in data["relations"]:
        relation = read_authored_relation(item, source_ref="file:" + path, schema_version=data["schema_version"])
        if relation.epistemic_status != "hypothetical" or relation.id in relation_ids:
            raise ValueError("source_draft must contain distinct hypothetical relations")
        relation_ids.add(relation.id)
        if data["schema_version"] == 1:
            read_authored_relation(item, source_ref="file:" + path, schema_version=2)
    return data, {"path": path, "source_revision": revision, "git_blob": entry["git_object"],
                  "sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw),
                  "claim_ids": sorted(claim_ids), "relation_ids": sorted(relation_ids)}


def _include_draft_origin(
    root: Path, data: Mapping[str, Any], revision: str, tracked: set[str],
    claims: dict[str, dict], references: list[str], *, draft_only: bool,
) -> tuple[dict | None, dict | None]:
    """Include a pinned provisional origin without admitting or rewriting it."""
    if "source_draft" not in data:
        return None, None
    if not draft_only:
        raise ValueError("source_draft requires --draft-only; no active knowledge output")
    path = _string(data, "source_draft", maximum=240)
    pack, witness = _committed_origin_draft(root, path, revision, tracked)
    head = _git(root, "rev-parse", "HEAD")
    active_ids = set(claims) | set(_known_claim_ids(root, tracked))
    if head != revision:
        active_ids.update(_claims_at_revision(root, head))
    if set(witness["claim_ids"]) & active_ids:
        raise ValueError("source_draft overlaps active knowledge; use admitted origins directly")
    claims.update((item["id"], item) for item in pack["claims"])
    if "file:" + path not in references:
        references.append("file:" + path)
    return pack, witness


def _include_synthesis_drafts(
    root: Path, data: Mapping[str, Any], revision: str, tracked: set[str],
    claims: dict[str, dict], references: list[str], *, draft_only: bool,
) -> tuple[dict | None, list[dict]]:
    """Retain explicitly separate provisional contributions for a new design."""
    if "source_drafts" not in data:
        pack, witness = _include_draft_origin(
            root, data, revision, tracked, claims, references, draft_only=draft_only,
        )
        return pack, [witness] if witness is not None else []
    if "source_draft" in data:
        raise ValueError("source_drafts and source_draft are mutually exclusive")
    if not draft_only:
        raise ValueError("source_drafts requires --draft-only; no active knowledge output")
    paths = data["source_drafts"]
    if (not isinstance(paths, list) or not 2 <= len(paths) <= 4
            or any(not isinstance(path, str) or not 1 <= len(path) <= 240
                   or path != path.strip() for path in paths)
            or len(set(paths)) != len(paths)):
        raise ValueError("source_drafts requires 2..4 distinct literal detached paths")
    head = _git(root, "rev-parse", "HEAD")
    active_ids = set(claims) | _known_claim_ids(root, tracked)
    if head != revision:
        active_ids.update(_claims_at_revision(root, head))
    combined: dict = {"schema_version": 2, "claims": [], "relations": []}
    witnesses: list[dict] = []
    claim_ids: set[str] = set()
    relation_ids: set[str] = set()
    total_bytes = 0
    for path in paths:
        pack, witness = _committed_origin_draft(root, path, revision, tracked, allow_schema_v1=True)
        ids, edges = set(witness["claim_ids"]), set(witness["relation_ids"])
        if ids & active_ids:
            raise ValueError("source_drafts overlaps active knowledge; use admitted origins directly")
        if ids & claim_ids or edges & relation_ids:
            raise ValueError("source_drafts contains overlapping claim or relation identities")
        claim_ids.update(ids)
        relation_ids.update(edges)
        total_bytes += witness["bytes"]
        if total_bytes > 128 * 1024 or len(claim_ids) > 128 or len(relation_ids) > 256:
            raise ValueError("source_drafts exceeds combined origin bounds")
        combined["claims"].extend(pack["claims"])
        combined["relations"].extend(pack["relations"])
        witnesses.append({**witness, "schema_version": pack["schema_version"]})
    claims.update((item["id"], item) for item in combined["claims"])
    references.extend("file:" + path for path in paths if "file:" + path not in references)
    return combined, witnesses


def record_possibility_synthesis(
    repo: Path, episode_path: str, output_path: str, *, draft_only: bool = False,
) -> dict[str, Any]:
    """Create a new unreviewed possibility proposal; never mutate existing records."""
    root, episode_relative, output_file, output_relative, data = _proposal_episode(
        repo, episode_path, output_path, draft_only=draft_only,
    )
    accepted = {
        "possibility_id",
        "actor",
        "source_revision",
        "origin_date",
        "title",
        "statement",
        "goal_refs",
        "source_candidate_refs",
        "source_draft",
        "source_drafts",
        "source_capability_refs",
        "source_condition_refs",
        "capability_refs",
        "assumption_refs",
        "contradicts_refs",
        "dimensions",
        "synthesis_basis",
        "value_hypothesis",
        "value_prediction",
        "revisit_when",
        "counterevidence",
        "claim_ceiling",
        "evidence_refs",
    }
    unknown = set(data) - accepted
    if unknown:
        raise ValueError(f"unknown episode fields: {sorted(unknown)}")

    slug = _string(data, "possibility_id", maximum=72)
    if not _SLUG.fullmatch(slug):
        raise ValueError("possibility_id must be a lowercase slug (3..71 characters)")
    actor, source_revision, origin_date = _episode_origin(root, data)
    title = _string(data, "title", maximum=200)
    statement = _string(data, "statement")
    synthesis_basis = _string(data, "synthesis_basis")
    value_hypothesis = _string(data, "value_hypothesis")
    value_frame: dict[str, str] | None = None
    if "value_prediction" in data:
        value_frame = _value_frame(data)
    revisit_when = _string(data, "revisit_when")
    counterevidence = _string(data, "counterevidence")
    ceiling = _string(data, "claim_ceiling")
    dimensions = _dimensions(data)

    tracked, references = _episode_evidence(root, episode_relative, data, label="synthesis")

    claims = _claims_at_revision(root, source_revision)
    origin_pack, origin_witnesses = _include_synthesis_drafts(
        root, data, source_revision, tracked, claims, references, draft_only=draft_only,
    )
    goal_refs = _refs(data, "goal_refs", minimum=1, maximum=_MAX_REFS, prefix="goal:")
    source_capability_refs = _refs(
        data, "source_capability_refs", minimum=0, maximum=_MAX_REFS, prefix="cap:"
    )
    source_condition_refs = _refs(
        data, "source_condition_refs", minimum=0, maximum=_MAX_REFS
    )
    source_refs = _refs(
        data, "source_candidate_refs",
        minimum=0 if source_capability_refs or source_condition_refs else 1,
        maximum=_MAX_REFS, prefix="poss:"
    )
    capability_refs = _refs(
        data, "capability_refs", minimum=0, maximum=_MAX_REFS, prefix="cap:"
    )
    assumption_refs = _refs(
        data, "assumption_refs", minimum=0, maximum=_MAX_REFS
    )
    contradiction_refs = _refs(
        data, "contradicts_refs", minimum=0, maximum=_MAX_REFS
    )

    if "source_drafts" in data:
        nominated = set(source_refs) | set(source_condition_refs)
        if any(not nominated.intersection(witness["claim_ids"]) for witness in origin_witnesses):
            raise ValueError("each source_drafts origin requires an explicit candidate or condition nomination")
    elif origin_witnesses and not set(source_refs).intersection(origin_witnesses[0]["claim_ids"]):
        raise ValueError("source_candidate_refs must nominate an opportunity in source_draft")

    for goal_id in goal_refs:
        record = claims.get(goal_id)
        if not record or record.get("kind") != "goal":
            raise ValueError(f"goal_ref is not an authored goal at source_revision: {goal_id}")
    for candidate_id in source_refs:
        record = claims.get(candidate_id)
        if not record or record.get("kind") != "opportunity":
            raise ValueError(
                f"source_candidate_ref is not an authored opportunity at source_revision: {candidate_id}"
            )
    for capability_id in source_capability_refs:
        record = claims.get(capability_id)
        if not record or record.get("kind") != "capability":
            raise ValueError(
                f"source_capability_ref is not an authored capability at source_revision: {capability_id}"
            )
    for condition_id in source_condition_refs:
        record = claims.get(condition_id)
        if not record or record.get("kind") not in POSSIBILITY_SOURCE_CONDITION_KINDS:
            raise ValueError(
                f"source_condition_ref is not an authored source condition at source_revision: {condition_id}"
            )
    for capability_id in capability_refs:
        record = claims.get(capability_id)
        if not record or record.get("kind") != "capability":
            raise ValueError(
                f"capability_ref is not an authored capability at source_revision: {capability_id}"
            )
    for assumption_id in assumption_refs:
        record = claims.get(assumption_id)
        if not record or record.get("kind") not in _ASSUMPTION_KINDS:
            raise ValueError(
                f"assumption_ref is not an authored assumption-like claim at source_revision: {assumption_id}"
            )
    for contradiction_id in contradiction_refs:
        record = claims.get(contradiction_id)
        if not record or record.get("kind") not in _CONTRADICTION_KINDS:
            raise ValueError(
                f"contradicts_ref is not an authored claim of an expected kind at source_revision: {contradiction_id}"
            )

    possibility_id = "poss:" + slug
    known_ids = _known_claim_ids(root, tracked)
    # Historical evidence is not the identity registry of the destination.
    # A staged deletion must not permit recreating an existing HEAD record.
    head = _git(root, "rev-parse", "HEAD")
    current_claims = claims if head == source_revision else _claims_at_revision(root, head)
    if possibility_id in claims or possibility_id in current_claims or possibility_id in known_ids:
        raise ValueError("possibility identifier already exists in reviewed knowledge")
    prediction_id = "conseq:" + slug + "-value"
    if value_frame is not None and (
        prediction_id in claims or prediction_id in current_claims or prediction_id in known_ids
    ):
        raise ValueError("value prediction identifier already exists in reviewed knowledge")

    source_paths = set(
        filter(
            None,
            _git(
                root,
                "ls-tree",
                "-r",
                "-z",
                "--name-only",
                source_revision,
                "--",
            ).split(chr(0)),
        )
    )
    missing_at_source = sorted(
        {ref[5:] for ref in references if ref[5:] not in source_paths}
    )

    claim = {
        "id": possibility_id,
        "kind": "opportunity",
        "statement": statement,
        "authority_kind": "hypothesis",
        "authority_ref": episode_relative,
        "evidence_refs": references,
        "epistemic_status": "hypothetical",
        "attributes": {
            "concept": "ProductPossibility",
            "title": title,
            "origin": {
                "ref": episode_relative,
                "date": origin_date,
                "author": actor,
            },
            "dimensions": dimensions,
            "disposition_history": [
                {
                    "value": "EXPLORATORY",
                    "date": origin_date,
                    "authority": "agent-authored synthesis under current delegated mission",
                    "source": episode_relative,
                    "rationale": synthesis_basis,
                }
            ],
            "assessed_ref": source_revision,
            "synthesis_basis": synthesis_basis,
            "value_hypothesis": value_hypothesis,
            "revisit_when": revisit_when,
            "counterevidence": counterevidence,
            "claim_ceiling": ceiling,
            "agent_owned": True,
        },
    }
    relations: list[dict] = []
    for index, goal_id in enumerate(goal_refs, start=1):
        relations.append(
            {
                "id": f"rel:possibility-{slug}-candidate-for-{index}",
                "subject": possibility_id,
                "predicate": "candidate_opportunity_for",
                "object": goal_id,
                "evidence_refs": references,
                "epistemic_status": "hypothetical",
            }
        )
    for index, candidate_id in enumerate(source_refs, start=1):
        relations.append(
            {
                "id": f"rel:possibility-{slug}-derived-from-{index}",
                "subject": possibility_id,
                "predicate": "derived_from",
                "object": candidate_id,
                "evidence_refs": references,
                "epistemic_status": "hypothetical",
                "attributes": {
                    "conceptual_relation": "combines",
                    "establishment": "authored",
                },
            }
        )
    # An intellectual origin is not a claim of necessity or implementation.
    # Preserve distinct relation identity even if both roles are nominated.
    for index, capability_id in enumerate(source_capability_refs, start=1):
        relations.append({
            "id": f"rel:possibility-{slug}-derived-from-capability-{index}",
            "subject": possibility_id,
            "predicate": "derived_from",
            "object": capability_id,
            "evidence_refs": references,
            "epistemic_status": "hypothetical",
            "attributes": {
                "conceptual_relation": "combines",
                "establishment": "authored",
            },
        })
    # A problematic or uncertain condition may inspire a design that avoids
    # relying on it. Keep this role separate from assumptions.
    for index, condition_id in enumerate(source_condition_refs, start=1):
        relations.append({
            "id": f"rel:possibility-{slug}-derived-from-condition-{index}",
            "subject": possibility_id,
            "predicate": "derived_from",
            "object": condition_id,
            "evidence_refs": references,
            "epistemic_status": "hypothetical",
            "attributes": {"establishment": "authored"},
        })
    for index, capability_id in enumerate(capability_refs, start=1):
        relations.append(
            {
                "id": f"rel:possibility-{slug}-requires-{index}",
                "subject": possibility_id,
                "predicate": "requires_capability",
                "object": capability_id,
                "evidence_refs": references,
                "epistemic_status": "hypothetical",
            }
        )
    for index, assumption_id in enumerate(assumption_refs, start=1):
        relations.append(
            {
                "id": f"rel:possibility-{slug}-assumes-{index}",
                "subject": possibility_id,
                "predicate": "references",
                "object": assumption_id,
                "evidence_refs": references,
                "epistemic_status": "hypothetical",
                "attributes": {
                    "conceptual_relation": "assumes",
                    "establishment": "authored",
                },
            }
        )
    for index, contradiction_id in enumerate(contradiction_refs, start=1):
        relations.append(
            {
                "id": f"rel:possibility-{slug}-contradicts-{index}",
                "subject": possibility_id,
                "predicate": "contradicts",
                "object": contradiction_id,
                "evidence_refs": references,
                "epistemic_status": "hypothetical",
                "attributes": {
                    "conceptual_relation": "conflicts_with",
                    "establishment": "authored",
                },
            }
        )

    proposed_claims = [claim]
    if value_frame is not None:
        # Preserve the agent's actual hypothesis and criterion; never generate an
        # assessment or infer that the episode was written before an outcome.
        proposed_claims.append({
            "id": prediction_id,
            "kind": "hypothesis",
            "statement": value_hypothesis,
            "authority_kind": "hypothesis",
            "authority_ref": episode_relative,
            "evidence_refs": references,
            "epistemic_status": "hypothetical",
            "attributes": {
                "concept": "ConsequenceHypothesis",
                "source_possibility": possibility_id,
                "category": "benefit",
                "analysis_ref": episode_relative,
                "source_revision": source_revision,
                "origin": {"ref": episode_relative, "date": origin_date, "author": actor},
                "value_frame": value_frame,
                "assumptions": assumption_refs,
                "mechanism": synthesis_basis,
                "counterevidence": counterevidence,
                "would_change_decision_if": value_frame["would_change_decision_if"],
                "claim_ceiling": ceiling,
            },
        })
        relations.append({
            "id": f"rel:possibility-{slug}-value-prediction",
            "subject": prediction_id,
            "predicate": "references",
            "object": possibility_id,
            "evidence_refs": references,
            "epistemic_status": "hypothetical",
        })
    for proposed in proposed_claims:
        read_authored_claim(
            proposed, source_ref="file:" + output_relative, schema_version=2
        )
    for relation in relations:
        read_authored_relation(
            relation, source_ref="file:" + output_relative, schema_version=2
        )

    if origin_pack is not None:
        origin_relation_ids = {item["id"] for item in origin_pack["relations"]}
        if origin_relation_ids & {item["id"] for item in relations}:
            raise ValueError("new relations collide with source_draft relations")
        # Retain the parents' actual records, not a rewritten conclusion. The
        # combined draft is still a candidate; joint endpoints require preflight.
        proposed_claims = [*origin_pack["claims"], *proposed_claims]
        relations = [*origin_pack["relations"], *relations]
    proposal = {"schema_version": 2, "claims": proposed_claims, "relations": relations}
    output_file.parent.mkdir(parents=True, exist_ok=True)
    with output_file.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(proposal, stream, indent=2, ensure_ascii=False)
        stream.write("\n")

    return {
        "code": "SEMANTIC_POSSIBILITY_SYNTHESIS_CREATED",
        "created": True,
        "path": output_relative,
        "possibility_id": possibility_id,
        "source_revision": source_revision,
        "goal_refs": goal_refs,
        "source_candidate_refs": source_refs,
        **({"source_drafts": origin_witnesses, "retained_origin_records": True}
           if "source_drafts" in data else
           {"source_draft": origin_witnesses[0], "retained_origin_records": True}
           if origin_witnesses else {}),
        **({"source_capability_refs": source_capability_refs} if source_capability_refs else {}),
        **({"source_condition_refs": source_condition_refs} if source_condition_refs else {}),
        "capability_refs": capability_refs,
        "assumption_refs": assumption_refs,
        "contradicts_refs": contradiction_refs,
        "proposed_claim_ids": [item["id"] for item in proposed_claims],
        **({"value_prediction_id": prediction_id} if value_frame is not None else {}),
        "proposed_relation_ids": [item["id"] for item in relations],
        "evidence_paths_not_in_source_revision": missing_at_source,
        "review_state": "UNREVIEWED_DRAFT",
        **({"detached_draft": True, "inside_active_knowledge": False} if draft_only else {}),
        "semantic_truth_established": False,
        "action_authorized": False,
        "next": (
            ("Run knowledge-proposal-check with an explicit new --destination, then "
             "review and copy the checked bytes to the destination and preflight again; "
             if draft_only else "Run knowledge-proposal-check, ")
            + "inspect the cited goals/candidates/capabilities/assumptions and evidence, "
            "then use normal Git review; the new possibility remains hypothetical "
            "and does not select or authorize construction."
        ),
    }

def record_possibility_value(
    repo: Path, episode_path: str, output_path: str, *, draft_only: bool = False,
) -> dict[str, Any]:
    """Materialize a new hypothetical value frame for one existing possibility.

    An explicitly nominated prior prediction is an intellectual origin,
    not an assessment, supersession or proof that the criterion improved.
    """
    root, episode_relative, output_file, output_relative, data = _proposal_episode(
        repo, episode_path, output_path, draft_only=draft_only,
    )
    accepted = {
        "prediction_id", "actor", "source_revision", "origin_date",
        "source_possibility", "source_draft", "prior_prediction_ref", "value_hypothesis",
        "value_prediction", "frame_basis", "assumption_refs", "mechanism",
        "counterevidence", "claim_ceiling", "evidence_refs",
    }
    unknown = set(data) - accepted
    if unknown:
        raise ValueError(f"unknown episode fields: {sorted(unknown)}")
    slug = _string(data, "prediction_id", maximum=72)
    if not _SLUG.fullmatch(slug):
        raise ValueError("prediction_id must be a lowercase slug (3..71 characters)")
    identifier = "conseq:" + slug
    actor, source_revision, origin_date = _episode_origin(root, data)
    possibility = _string(data, "source_possibility", maximum=128)
    if not possibility.startswith("poss:"):
        raise ValueError("source_possibility must name an authored poss: opportunity")
    prior = _string(data, "prior_prediction_ref", maximum=128) if "prior_prediction_ref" in data else ""
    if prior and not prior.startswith("conseq:"):
        raise ValueError("prior_prediction_ref must name an authored conseq: hypothesis")
    hypothesis = _string(data, "value_hypothesis")
    frame = _value_frame(data)
    basis = _string(data, "frame_basis")
    mechanism = _string(data, "mechanism")
    counterevidence = _string(data, "counterevidence")
    ceiling = _string(data, "claim_ceiling")
    assumptions = _refs(data, "assumption_refs", minimum=0, maximum=_MAX_REFS)
    tracked, references = _episode_evidence(root, episode_relative, data, label="value")
    source_relations: list[dict] = []
    claims = _claims_at_revision(root, source_revision, relations=source_relations)
    origin_pack, origin_witness = _include_draft_origin(
        root, data, source_revision, tracked, claims, references, draft_only=draft_only,
    )
    if origin_pack is not None:
        if possibility not in origin_witness["claim_ids"]:
            raise ValueError("source_possibility must nominate an opportunity in source_draft")
        source_relations.extend(origin_pack["relations"])
    if (claims.get(possibility) or {}).get("kind") != "opportunity":
        raise ValueError("source_possibility must be an authored opportunity at source_revision")
    if prior:
        record = claims.get(prior) or {}
        attrs = record.get("attributes") or {}
        if (record.get("kind") != "hypothesis"
                or attrs.get("source_possibility") != possibility
                or "source_option" in attrs
                or not any(edge.get("subject") == prior and edge.get("predicate") == "references"
                           and edge.get("object") == possibility for edge in source_relations)):
            raise ValueError("prior_prediction_ref must explicitly belong to the same source_possibility at source_revision")
    for assumption in assumptions:
        if (claims.get(assumption) or {}).get("kind") not in _ASSUMPTION_KINDS:
            raise ValueError(f"assumption_ref is not an authored assumption-like claim at source_revision: {assumption}")
    head = _git(root, "rev-parse", "HEAD")
    current_claims = claims if head == source_revision else _claims_at_revision(root, head)
    if identifier in claims or identifier in current_claims or identifier in _known_claim_ids(root, tracked):
        raise ValueError("value prediction identifier already exists in reviewed knowledge")
    source_paths = set(filter(None, _git(
        root, "ls-tree", "-r", "-z", "--name-only", source_revision, "--",
    ).split(chr(0))))
    claim = {
        "id": identifier,
        "kind": "hypothesis",
        "statement": hypothesis,
        "authority_kind": "hypothesis",
        "authority_ref": episode_relative,
        "evidence_refs": references,
        "epistemic_status": "hypothetical",
        "attributes": {
            "concept": "ConsequenceHypothesis",
            "source_possibility": possibility,
            "category": "benefit",
            "analysis_ref": episode_relative,
            "source_revision": source_revision,
            "origin": {"ref": episode_relative, "date": origin_date, "author": actor},
            "value_frame": frame,
            "frame_basis": basis,
            **({"prior_prediction_ref": prior} if prior else {}),
            "assumptions": assumptions,
            "mechanism": mechanism,
            "counterevidence": counterevidence,
            "would_change_decision_if": frame["would_change_decision_if"],
            "claim_ceiling": ceiling,
        },
    }
    relations = [{
        "id": f"rel:value-{slug}-references-possibility",
        "subject": identifier,
        "predicate": "references",
        "object": possibility,
        "evidence_refs": references,
        "epistemic_status": "hypothetical",
    }]
    if prior:
        relations.append({
            "id": f"rel:value-{slug}-derived-from-prediction",
            "subject": identifier,
            "predicate": "derived_from",
            "object": prior,
            "evidence_refs": references,
            "epistemic_status": "hypothetical",
            "attributes": {"establishment": "authored"},
        })
    read_authored_claim(claim, source_ref="file:" + output_relative, schema_version=2)
    for relation in relations:
        read_authored_relation(relation, source_ref="file:" + output_relative, schema_version=2)
    proposed_claims = [claim]
    if origin_pack is not None:
        if set(origin_witness["relation_ids"]) & {item["id"] for item in relations}:
            raise ValueError("new relations collide with source_draft relations")
        proposed_claims = [*origin_pack["claims"], claim]
        relations = [*origin_pack["relations"], *relations]
    output_file.parent.mkdir(parents=True, exist_ok=True)
    with output_file.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump({"schema_version": 2, "claims": proposed_claims, "relations": relations},
                  stream, indent=2, ensure_ascii=False)
        stream.write("\n")
    return {
        "code": "SEMANTIC_POSSIBILITY_VALUE_CREATED",
        "created": True,
        "path": output_relative,
        "source_revision": source_revision,
        "source_possibility": possibility,
        "value_prediction_id": identifier,
        **({"prior_prediction_ref": prior} if prior else {}),
        "assumption_refs": assumptions,
        **({"source_draft": origin_witness, "retained_origin_records": True}
           if origin_witness is not None else {}),
        "proposed_claim_ids": [item["id"] for item in proposed_claims],
        "proposed_relation_ids": [item["id"] for item in relations],
        "evidence_paths_not_in_source_revision": sorted(
            {ref[5:] for ref in references if ref[5:] not in source_paths}
        ),
        "review_state": "UNREVIEWED_DRAFT",
        **({"detached_draft": True, "inside_active_knowledge": False} if draft_only else {}),
        "semantic_truth_established": False,
        "action_authorized": False,
        "next": (
            ("Run knowledge-proposal-check with an explicit new --destination, "
             if draft_only else "Run knowledge-proposal-check, ")
            + "review the original possibility, any prior prediction and the new value frame. "
            "The new hypothesis neither replaces the prior frame nor establishes benefit."
        ),
    }
