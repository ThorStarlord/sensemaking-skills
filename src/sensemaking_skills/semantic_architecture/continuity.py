"""Typed intellectual continuity profile of the existing authored knowledge store.

The agent interprets evidence; the mechanical substrate pins excerpts, validates
standing and links, and returns the retained records. No authority is inferred.
"""
from __future__ import annotations

from graphlib import CycleError, TopologicalSorter
import hashlib
import json
import re
from pathlib import Path

from .source_access import committed_file_bytes

PROFILE = "continuity_v1"
INTENT_KINDS = {
    "purpose": "goal", "value": "goal", "goal": "goal", "preference": "goal",
    "constraint": "constraint", "non_goal": "non_goal", "commitment": "decision",
    "question": "hypothesis", "tension": "hypothesis", "commission": "goal",
}
INTENT_STANDING = {
    "direct_owner_statement": ("declared", "owner"),
    "recorded_ratification": ("declared", "document"),
    "agent_inference": ("hypothetical", "hypothesis"),
    "suspected_drift": ("contested", "hypothesis"),
    "unresolved": ("contested", "hypothesis"),
}
PENDING = {"agent_inference", "suspected_drift", "unresolved"}
DIMENSIONS = {"capability", "architecture", "adequacy", "evidence", "possibility", "risk"}
STAGES = {"understanding", "design", "build", "verification", "review", "reconcile"}
STATE_STANDING = {"proposed", "observed", "verified", "reviewed", "blocked", "unassessed"}
FORWARD_STAGES = {"product-definition", "product-design", "product-architecture", "development-roadmap"}
FORWARD_STANDING = {"active", "deferred", "rejected"}
ADAPTIVE_DISPOSITIONS = {
    "advance-forward", "execute", "reconsider-alternative", "return-upstream", "owner-question",
}
ADAPTIVE_TARGETS = {
    "owner-intent", "product-definition", "product-design", "product-architecture",
    "development-roadmap", "construction", "verification",
}
ADAPTIVE_STANDING = {"selected"}
SHA = re.compile(r"[0-9a-f]{40}")
DIGEST = re.compile(r"[0-9a-f]{64}")
IDENTITY = re.compile(r"[a-z][a-z0-9-]{1,70}")
COMMIT_PIN_FIELDS = {"revision", "path", "quote", "line", "sha256"}
FILE_PIN_FIELDS = {"path", "quote", "line", "content_sha256"}
EVIDENCE_PREFIX = ".sensemaking/evidence/"
# Optional plain-language reasoning for a Forward option or Adaptive selection.
# Absent in packs written before it existed; when present every part is required.
RATIONALE_FIELDS = {
    "intent_fit",      # how the option advances or strains current Owner Intent
    "definition_fit",  # how it advances or strains the Product Definition (Stage 2: how it differs)
    "prerequisites",   # verified codebase prerequisites, dependencies and risks
    "comparison",      # why it wins, or why it lost and what reopens it
}
RATIONALE_OPTIONAL = {"forward_stage", "adaptive_selection"}
# Stage 5 multi-horizon completion roadmap and Adaptive diagnostic sections.
# Optional when reading (older packs lack them); required by prepare_pack for a
# newly prepared active Development Roadmap or Adaptive selection.
HORIZONS = ("horizon-1", "horizon-2", "completion")
HORIZON_FIELDS = {"horizon", "outcome", "steps", "builds_toward"}
CEILING_FIELDS = {"adapter_debt_risk", "harder_later", "pivot_condition"}
TRAJECTORY_FIELDS = {"name", "steps", "rationale", "ceiling"}
ROADMAP_FIELDS = {"horizons", "trajectories", "selected_trajectory"}
REALITY_VERDICTS = {"compounding", "hard-gains", "mixed"}
AUDIT_CHECKS = {"assumption", "reconsider_when"}
AUDIT_STATUS = {"held", "strained", "broken", "fired", "unverified"}
DIAGNOSTIC_FIELDS = {"reality_check", "outcome_evidence", "assumption_audit",
                     "competing_moves", "guardrail"}
# A successor that only adds these fields where absent (and adds sources) is an
# enrichment of the same decision, not a new decision: downstream records that
# consumed its predecessor remain valid (see enrichment_aliases).
ENRICHMENT_FIELDS = {"rationale", "completion_roadmap", "diagnostics", "previous_state", "sources"}
VAGUE = {"tbd", "todo", "open", "none", "n/a", "na", "unknown", "later", "same", "nothing",
         "none observed", "not applicable", "see above", "-", "various", "etc"}
MIN_SUBSTANTIVE = 20


def _substantive(value):
    """Concrete prose: present, not a placeholder, and long enough to say something."""
    return (_nonempty(value) and value.strip().lower().rstrip(".") not in VAGUE
            and len(value.strip()) >= MIN_SUBSTANTIVE)


def _rationale_ok(rationale):
    return (isinstance(rationale, dict) and set(rationale) == RATIONALE_FIELDS
            and all(_substantive(rationale[k]) for k in RATIONALE_FIELDS))


def _steps_ok(steps, minimum):
    return (isinstance(steps, list) and len(steps) >= minimum
            and all(_substantive(step) for step in steps)
            and len(set(steps)) == len(steps))


def validate_completion_roadmap(roadmap, identifier):
    """Stage 5: horizons to a complete product plus 2-3 multi-step trajectories."""
    def fail(why):
        raise ValueError(f"invalid Stage 5 completion roadmap ({why}): {identifier}")
    if not isinstance(roadmap, dict) or set(roadmap) != ROADMAP_FIELDS:
        fail("needs horizons, trajectories and selected_trajectory")
    horizons = roadmap["horizons"]
    if (not isinstance(horizons, list)
            or [h.get("horizon") if isinstance(h, dict) else None for h in horizons] != list(HORIZONS)):
        fail("horizons must be exactly horizon-1, horizon-2 and completion, in order")
    for horizon in horizons:
        if (set(horizon) != HORIZON_FIELDS or not _substantive(horizon["outcome"])
                or not _substantive(horizon["builds_toward"]) or not _steps_ok(horizon["steps"], 1)):
            fail(f"horizon {horizon.get('horizon')} needs a concrete outcome, steps and how it"
                 " builds toward completion")
    trajectories = roadmap["trajectories"]
    if not isinstance(trajectories, list) or not 2 <= len(trajectories) <= 3:
        fail("compare two or three distinct multi-step trajectories to completion")
    names = []
    for trajectory in trajectories:
        if not isinstance(trajectory, dict) or set(trajectory) != TRAJECTORY_FIELDS:
            fail("each trajectory needs name, steps, rationale and ceiling")
        if not isinstance(trajectory["name"], str) or not IDENTITY.fullmatch(trajectory["name"]):
            fail("trajectory name must be a lowercase identity")
        if not _steps_ok(trajectory["steps"], 2):
            fail(f"trajectory {trajectory['name']} needs at least two concrete steps")
        if not _rationale_ok(trajectory["rationale"]):
            fail(f"trajectory {trajectory['name']} needs a full four-part rationale")
        ceiling = trajectory["ceiling"]
        if (not isinstance(ceiling, dict) or set(ceiling) != CEILING_FIELDS
                or not all(_substantive(ceiling[k]) for k in CEILING_FIELDS)):
            fail(f"trajectory {trajectory['name']} needs an architectural-ceiling check: adapter-debt"
                 " risk, what gets harder in later horizons, and the pivot condition")
        names.append(trajectory["name"])
    if len(set(names)) != len(names):
        fail("trajectory names must be distinct")
    if len({json.dumps(t["steps"]) for t in trajectories}) != len(trajectories):
        fail("trajectories must differ in their steps")
    if roadmap["selected_trajectory"] not in names:
        fail("selected_trajectory must name a compared trajectory")


def validate_diagnostics(diagnostics, profile, identifier):
    """Adaptive: the five forcing diagnostic sections."""
    def fail(why):
        raise ValueError(f"invalid Adaptive diagnostics ({why}): {identifier}")
    if not isinstance(diagnostics, dict) or set(diagnostics) != DIAGNOSTIC_FIELDS:
        fail("needs reality_check, outcome_evidence, assumption_audit, competing_moves and guardrail")
    reality = diagnostics["reality_check"]
    if (not isinstance(reality, dict) or set(reality) != {"verdict", "evidence"}
            or reality["verdict"] not in REALITY_VERDICTS or not _steps_ok(reality["evidence"], 1)):
        fail("reality and hard-gains health check needs a verdict (compounding, hard-gains or mixed)"
             " and concrete code or state evidence")
    outcome = diagnostics["outcome_evidence"]
    if (not isinstance(outcome, dict)
            or set(outcome) != {"code_verification", "real_outcome_data", "real_outcome_observations"}
            or not _substantive(outcome["code_verification"])
            or not _substantive(outcome["real_outcome_data"])
            or type(outcome["real_outcome_observations"]) is not int
            or outcome["real_outcome_observations"] < 0):
        fail("empirical outcome evidence audit must separate code/unit-test verification from real"
             " user, beneficiary or external-evaluator outcome data and count the real observations")
    audit = diagnostics["assumption_audit"]
    if not isinstance(audit, list) or not audit:
        fail("upstream assumption and reconsider_when audit is empty")
    seen = set()
    for item in audit:
        if (not isinstance(item, dict) or set(item) != {"subject", "check", "status", "evidence"}
                or not _nonempty(item["subject"]) or item["check"] not in AUDIT_CHECKS
                or item["status"] not in AUDIT_STATUS or not _substantive(item["evidence"])):
            fail("each audit entry needs subject, check (assumption or reconsider_when), status"
                 " (held, strained, broken, fired or unverified) and concrete evidence")
        key = (item["subject"], item["check"])
        if key in seen:
            fail(f"duplicate audit entry for {item['subject']}")
        seen.add(key)
    moves = diagnostics["competing_moves"]
    if not isinstance(moves, list) or len(moves) < 2:
        fail("evaluate at least two genuinely distinct stage moves")
    pairs = []
    for move in moves:
        if (not isinstance(move, dict) or set(move) != {"disposition", "target", "move", "rationale"}
                or move["disposition"] not in ADAPTIVE_DISPOSITIONS
                or move["target"] not in ADAPTIVE_TARGETS or not _substantive(move["move"])
                or not _rationale_ok(move["rationale"])):
            fail("each competing move needs a disposition, target, plain description and full"
                 " four-part rationale")
        pairs.append((move["disposition"], move["target"]))
    if len(set(pairs)) != len(pairs) or len({d for d, _ in pairs}) < 2:
        fail("competing moves must be distinct and span at least two dispositions")
    if pairs[0] != (profile["disposition"], profile["target"]):
        fail("the first competing move is the #1 move and must equal the selected disposition"
             " and target")
    guardrail = diagnostics["guardrail"]
    if (not isinstance(guardrail, dict) or set(guardrail) != {"condition", "response"}
            or not _substantive(guardrail["condition"]) or not _substantive(guardrail["response"])):
        fail("next-cycle stop/pivot guardrail needs an observable condition and the response")


def require_audit_coverage(diagnostics, context_records, identifier):
    """Refuse an audit that omits an active upstream stage or deferred trigger.

    ``context_records`` maps current record ID -> continuity profile.
    """
    covered = {(i["subject"], i["check"]) for i in diagnostics["assumption_audit"]}
    missing = []
    for record_id, profile in sorted(context_records.items()):
        if profile.get("record_type") != "forward_stage":
            continue
        check = "assumption" if profile["standing"] == "active" else "reconsider_when"
        if (record_id, check) not in covered:
            missing.append(f"{record_id} ({check})")
    if missing:
        raise ValueError("Adaptive assumption audit omits active upstream assumptions or"
                         " deferred-alternative reconsider_when triggers: " + ", ".join(missing)
                         + f": {identifier}")


def is_enrichment(prev_statement, prev_profile, statement, profile):
    """True when a successor keeps the decision and only adds reasoning/sources.

    Additive only: a reasoning field may be added where the predecessor had
    none, never rewritten. Rewriting a rationale, completion roadmap or
    diagnostics can reverse the reasoning, so it is a substantive change.
    """
    if statement != prev_statement or not isinstance(prev_profile, dict):
        return False
    def core(p):
        return {k: v for k, v in p.items() if k not in ENRICHMENT_FIELDS}
    if core(prev_profile) != core(profile):
        return False
    for field in ENRICHMENT_FIELDS - {"previous_state", "sources"}:
        if field in prev_profile and prev_profile[field] != profile.get(field):
            return False
    old = {(s["path"], s["quote"]) for s in prev_profile.get("sources", [])}
    new = {(s["path"], s["quote"]) for s in profile.get("sources", [])}
    return old <= new


def enrichment_aliases(records, record_id):
    """IDs a record stands for: itself plus predecessors it only enriched.

    ``records`` maps ID -> (statement, profile).
    """
    aliases = {record_id}
    node = record_id
    while node in records:
        statement, profile = records[node]
        previous = profile.get("previous_state")
        if not previous or previous in aliases or previous not in records:
            break
        if not is_enrichment(*records[previous], statement, profile):
            break
        aliases.add(previous)
        node = previous
    return aliases


def enrichment_head(records, record_id):
    """Follow enrichment-only successors from ``record_id`` to the newest one."""
    successors = {p.get("previous_state"): i for i, (_, p) in records.items() if p.get("previous_state")}
    node = record_id
    while node in successors and node in enrichment_aliases(records, successors[node]):
        node = successors[node]
    return node


def _validate_rationale(profile, identifier):
    if "rationale" not in profile:
        return
    rationale = profile["rationale"]
    if (not isinstance(rationale, dict) or set(rationale) != RATIONALE_FIELDS
            or not all(_nonempty(rationale[k]) for k in RATIONALE_FIELDS)):
        raise ValueError(f"invalid continuity rationale: {identifier}")


def _pin_digest(pin):
    return pin["content_sha256"] if "content_sha256" in pin else pin["sha256"]


def _nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def _path(value):
    return (_nonempty(value) and not value.startswith("/") and "\\" not in value
            and all(part not in {"", ".", ".."} for part in value.split("/"))
            and not any(ord(c) < 32 for c in value))


def _pinned_excerpt(root, ref, path, quote):
    if not isinstance(ref, str) or not SHA.fullmatch(ref) or not _path(path) or not _nonempty(quote):
        raise ValueError("continuity requires an exact commit, safe repository path and literal excerpt")
    raw = committed_file_bytes(root, ref, path)
    source = raw.decode("utf-8")
    if source.count(quote) != 1:
        raise ValueError(f"continuity excerpt must occur exactly once: {path}")
    start = source.index(quote)
    return {
        "path": path,
        "quote": quote,
        "line": source.count("\n", 0, start) + 1,
        "raw": raw,
    }


def pin_source(root: Path, ref: str, path: str, quote: str) -> dict:
    """Pin a historical source to the exact bytes at its durable commit."""
    excerpt = _pinned_excerpt(root, ref, path, quote)
    return {
        "revision": ref,
        "path": excerpt["path"],
        "quote": excerpt["quote"],
        "line": excerpt["line"],
        "sha256": hashlib.sha256(excerpt["raw"]).hexdigest(),
    }


def pin_file_source(root: Path, ref: str, path: str, quote: str) -> dict:
    """Pin an immutable evidence file to the committed tree at the target ref."""
    excerpt = _pinned_excerpt(root, ref, path, quote)
    return {
        "path": excerpt["path"],
        "quote": excerpt["quote"],
        "line": excerpt["line"],
        "content_sha256": hashlib.sha256(excerpt["raw"]).hexdigest(),
    }


def evidence_ref(pin):
    if "revision" in pin:
        return f"git:{pin['revision']}:{pin['path']}:line:{pin['line']}"
    return f"file:{pin['path']}:line:{pin['line']}"


TRANSFORMATIONS = {
    "refine", "generalize", "specialize", "combine", "decompose",
    "recontextualize", "reinterpret", "revive", "supersede",
}


def _validate_development(profile, identifier):
    step = profile["development"]
    fields = {"origins", "operation", "change", "recipient", "revisit_when"}
    if (profile["standing"] != "proposed" or profile["dimension"] != "possibility"
            or not isinstance(step, dict) or set(step) != fields
            or not all(_nonempty(step[k]) for k in fields - {"origins"})
            or step["operation"] not in TRANSFORMATIONS):
        raise ValueError(f"invalid proposed development: {identifier}")
    origins = step["origins"]
    if (not isinstance(origins, list) or not origins or not all(map(_nonempty, origins))
            or identifier in origins or len(set(origins)) != len(origins)
            or (step["operation"] == "combine" and len(origins) < 2)):
        raise ValueError(f"invalid development origins: {identifier}")


def development_context(claims, relations, subject, limit):
    """Contributions for a recipient, plus direct origins and version history."""
    steps = {key: c["attributes"].get(PROFILE, {}).get("development")
             for key, c in claims.items()}
    steps = {key: step for key, step in steps.items() if step}
    if not subject:
        raise ValueError("development-context requires a claim ID or recipient:<skill>")
    if subject.startswith("recipient:") and subject[10:]:
        selected = {key for key, step in steps.items() if step["recipient"] == subject[10:]}
        focus = []
    elif subject in claims and (subject in steps or _product_possibility(claims[subject])):
        selected = {key for key, step in steps.items() if subject in step["origins"] or key == subject}
        focus = [subject]
    else:
        raise ValueError("expected indexed possibility, development or recipient:<skill>")
    origins = {origin for key in selected for origin in steps[key]["origins"]}
    previous = {key: c["attributes"].get(PROFILE, {}).get("previous_state")
                for key, c in claims.items()}
    history = []
    seen = set(focus) | selected | origins
    frontier = sorted(seen)
    while frontier:
        prior = previous.get(frontier.pop())
        if prior and prior not in seen and prior in claims:
            seen.add(prior)
            history.append(prior)
            frontier.append(prior)
    ids = (focus + sorted(selected - set(focus)) + sorted(history)
           + sorted(origins - selected - set(focus) - set(history)))
    edges = [r for r in relations if r["predicate"] == "derived_from"
             and r["subject"] in selected and r["object"] in steps[r["subject"]]["origins"]]
    historical = {c["attributes"].get(PROFILE, {}).get("previous_state")
                  for c in claims.values()}
    delivered = set(ids[:limit])
    missing = {key: [origin for origin in steps[key]["origins"] if origin not in delivered]
               for key in ids[:limit] if key in steps}
    return [claims[key] for key in ids], edges, {
        "subject": subject, "contributions": len(selected), "action_authorized": False,
        "historical_ids": sorted(delivered & historical), "missing_inputs": missing,
        "scope": "Authored developments, their direct inputs and version predecessors only. No ranking or selection.",
    }


def _product_possibility(claim):
    return claim["kind"] == "opportunity" and claim["attributes"].get("concept") == "ProductPossibility"


def validate_profile(kind, status, authority, attrs, refs, identifier):
    if PROFILE not in attrs:
        return
    p = attrs[PROFILE]
    if not isinstance(p, dict):
        raise ValueError(f"invalid continuity profile: {identifier}")
    common = {"object_id", "record_type", "standing", "sources", "producer", "consumes"}
    if p.get("record_type") == "owner_intent":
        specific = {"role", "ratification_question", "owner_attribution", "revises"}
    elif p.get("record_type") == "developmental_state":
        specific = {"dimension", "stage", "effect", "claim_ceiling", "previous_state"}
        if "development" in p:
            specific.add("development")
            _validate_development(p, identifier)
    elif p.get("record_type") == "forward_stage":
        specific = {"stage", "effect", "claim_ceiling", "previous_state",
                    "alternative_to", "reconsider_when"}
    elif p.get("record_type") == "adaptive_selection":
        specific = {"disposition", "target", "alternative_ref", "effect", "claim_ceiling",
                    "previous_state", "reconsider_when"}
    else:
        raise ValueError(f"unknown continuity record type: {identifier}")
    optional = {"rationale"} if p.get("record_type") in RATIONALE_OPTIONAL else set()
    if p.get("record_type") == "forward_stage" and p.get("stage") == "development-roadmap":
        optional.add("completion_roadmap")
    if p.get("record_type") == "adaptive_selection":
        optional.add("diagnostics")
    if not (common | specific) <= set(p) <= common | specific | optional:
        raise ValueError(f"invalid continuity fields: {identifier}")
    _validate_rationale(p, identifier)
    if "completion_roadmap" in p:
        validate_completion_roadmap(p["completion_roadmap"], identifier)
    if "diagnostics" in p:
        validate_diagnostics(p["diagnostics"], p, identifier)
    if not isinstance(p["object_id"], str) or not IDENTITY.fullmatch(p["object_id"]):
        raise ValueError(f"invalid continuity object identity: {identifier}")
    if not _nonempty(p["producer"]) or not isinstance(p["consumes"], list) or any(
        not _nonempty(x) for x in p["consumes"]
    ) or len(set(p["consumes"])) != len(p["consumes"]):
        raise ValueError(f"invalid continuity producer/consumes: {identifier}")
    if identifier in p["consumes"]:
        raise ValueError(f"continuity cannot consume itself: {identifier}")
    if not isinstance(p["sources"], list) or not p["sources"]:
        raise ValueError(f"continuity needs pinned sources: {identifier}")
    for pin in p["sources"]:
        if not isinstance(pin, dict):
            raise ValueError(f"invalid continuity evidence pin: {identifier}")
        commit_pin = set(pin) == COMMIT_PIN_FIELDS
        file_pin = set(pin) == FILE_PIN_FIELDS
        if not (commit_pin or file_pin):
            raise ValueError(f"invalid continuity evidence pin: {identifier}")
        if (commit_pin and (not isinstance(pin["revision"], str)
                            or not SHA.fullmatch(pin["revision"])
                            or not isinstance(pin["sha256"], str)
                            or not DIGEST.fullmatch(pin["sha256"]))):
            raise ValueError(f"invalid continuity evidence pin: {identifier}")
        if (file_pin and (not isinstance(pin["content_sha256"], str)
                          or not DIGEST.fullmatch(pin["content_sha256"]))):
            raise ValueError(f"invalid continuity evidence pin: {identifier}")
        if (not _path(pin["path"]) or not _nonempty(pin["quote"])
                or type(pin["line"]) is not int or pin["line"] < 1
                or evidence_ref(pin) not in refs):
            raise ValueError(f"invalid continuity evidence pin: {identifier}")
    if p["record_type"] == "owner_intent":
        if (p["role"] not in INTENT_KINDS or kind != INTENT_KINDS[p["role"]]
                or p["standing"] not in INTENT_STANDING
                or (status, authority) != INTENT_STANDING[p["standing"]]
                or not _nonempty(p["owner_attribution"])
                or (p["standing"] in PENDING and not _nonempty(p["ratification_question"]))
                or (p["standing"] not in PENDING and p["ratification_question"] is not None)
                or (p["role"] in {"question", "tension"} and p["standing"] not in PENDING)
                or (p["revises"] is not None and not _nonempty(p["revises"]))):
            raise ValueError(f"invalid intent standing/role/ratification: {identifier}")
    elif p["record_type"] == "developmental_state":
        expected = "observed" if p["standing"] in {"observed", "verified", "reviewed"} else "hypothetical"
        if (kind != "lifecycle_state" or status != expected
                or authority != ("document" if expected == "observed" else "hypothesis")
                or p["standing"] not in STATE_STANDING or p["dimension"] not in DIMENSIONS
                or p["stage"] not in STAGES or not _nonempty(p["effect"]) or not _nonempty(p["claim_ceiling"])
                or (p["previous_state"] is not None and not _nonempty(p["previous_state"]))):
            raise ValueError(f"invalid developmental state: {identifier}")
    elif p["record_type"] == "forward_stage":
        if (p["standing"] not in FORWARD_STANDING or p["stage"] not in FORWARD_STAGES
                or not _nonempty(p["effect"]) or not _nonempty(p["claim_ceiling"])
                or not p["consumes"]):
            raise ValueError(f"invalid forward stage: {identifier}")
        if p["standing"] == "active":
            if (kind != "decision" or status != "declared" or authority != "delegated"
                    or p["alternative_to"] is not None or p["reconsider_when"] is not None
                    or (p["previous_state"] is not None and not _nonempty(p["previous_state"]))):
                raise ValueError(f"invalid active forward stage: {identifier}")
        else:
            if (kind != "alternative" or status != "hypothetical" or authority != "hypothesis"
                    or not _nonempty(p["alternative_to"]) or not _nonempty(p["reconsider_when"])
                    or (p["previous_state"] is not None and not _nonempty(p["previous_state"]))
                    or p["alternative_to"] not in p["consumes"]):
                raise ValueError(f"invalid forward stage alternative: {identifier}")
    elif p["record_type"] == "adaptive_selection":
        forward_targets = {"product-definition", "product-design",
                           "product-architecture", "development-roadmap"}
        disposition = p["disposition"]
        target = p["target"]
        if (kind != "decision" or status != "declared" or authority != "delegated"
                or p["standing"] not in ADAPTIVE_STANDING
                or disposition not in ADAPTIVE_DISPOSITIONS
                or target not in ADAPTIVE_TARGETS
                or not _nonempty(p["effect"]) or not _nonempty(p["claim_ceiling"])
                or not _nonempty(p["reconsider_when"]) or not p["consumes"]
                or (p["previous_state"] is not None and not _nonempty(p["previous_state"]))
                or (disposition == "advance-forward" and target not in forward_targets)
                or (disposition == "return-upstream"
                    and target not in {"product-definition", "product-design", "product-architecture"})
                or (disposition == "execute" and target not in {"construction", "verification"})
                or (disposition == "reconsider-alternative" and target not in forward_targets)
                or (disposition == "reconsider-alternative"
                    and (not _nonempty(p["alternative_ref"])
                         or p["alternative_ref"] not in p["consumes"]))
                or (disposition != "reconsider-alternative" and p["alternative_ref"] is not None)):
            raise ValueError(f"invalid adaptive selection: {identifier}")
    else:
        raise ValueError(f"unknown continuity record type: {identifier}")


def verify_pins(root, profile, target_ref=None):
    """Verify original bytes, not today's similarly named document.

    A historical commit pin is checked at its cited commit. An immutable file
    pin is checked against the committed tree at ``target_ref``, so the same
    evidence remains verifiable after squash-merge, branch deletion or in a
    shallow clone that has only the target commit.
    """
    for source in profile["sources"]:
        if "revision" in source:
            current = pin_source(root, source["revision"], source["path"], source["quote"])
        else:
            if target_ref is None:
                raise ValueError("continuity file pin verification requires a target ref")
            current = pin_file_source(root, target_ref, source["path"], source["quote"])
        if current != source:
            raise ValueError("continuity source pin mismatch: " + evidence_ref(source))


def validate_links(claims, relations, existence_only_ids):
    by_id = {c.id: c for c in claims}
    triples = {(r.subject, r.predicate, r.object) for r in relations}
    parents = {}
    for c in claims:
        p = c.attributes.get(PROFILE)
        if not p or c.id in existence_only_ids:
            continue
        if "development" in p:
            parents[c.id] = p["development"]["origins"]
            for origin in parents[c.id]:
                if (c.id, "derived_from", origin) not in triples:
                    raise ValueError(f"missing development edge: {c.id}")
                if origin in existence_only_ids:
                    continue  # Partial pack preflight cannot inspect external targets.
                target = by_id.get(origin)
                if target is None or not (
                    _product_possibility({"kind": target.kind, "attributes": target.attributes})
                    or target.attributes.get(PROFILE, {}).get("development")
                ):
                    raise ValueError(f"invalid development origin: {origin}")
        for consumed in p["consumes"]:
            if (c.id, "references", consumed) not in triples:
                raise ValueError(f"continuity consumption missing references edge: {c.id}")
            if p["record_type"] == "forward_stage" and (c.id, "derived_from", consumed) not in triples:
                raise ValueError(f"forward stage causal edge missing: {c.id}")
            if consumed not in existence_only_ids and PROFILE not in by_id[consumed].attributes:
                raise ValueError(f"continuity consumption requires typed continuity record: {c.id}")
        previous = p.get("previous_state") or p.get("revises")
        if previous:
            relation = ((previous, "transitions_to", c.id) if p["record_type"] == "developmental_state"
                        else (c.id, "supersedes", previous))
            if relation not in triples or previous == c.id:
                raise ValueError(f"continuity predecessor edge missing: {c.id}")
            if previous not in existence_only_ids:
                pred = by_id[previous].attributes.get(PROFILE, {})
                # An Adaptive selection may rename its object when the selected
                # responsibility changes; supersedes/previous_state keep lineage.
                renamable = p["record_type"] == "adaptive_selection"
                if (pred.get("record_type") != p["record_type"]
                        or (pred.get("object_id") != p["object_id"] and not renamable)
                        or pred.get("dimension") != p.get("dimension")
                        or (p["record_type"] == "forward_stage" and pred.get("stage") != p.get("stage"))):
                    raise ValueError(f"continuity predecessor object mismatch: {c.id}")
                if p["record_type"] == "owner_intent" and pred.get("standing") in PENDING:
                    if p["standing"] == "recorded_ratification":
                        raise ValueError(f"pending owner intent needs direct human evidence, not recorded ratification: {c.id}")
                    if p["standing"] == "direct_owner_statement":
                        old_sources = {(_pin_digest(source), source["quote"]) for source in pred["sources"]}
                        if not any((_pin_digest(source), source["quote"]) not in old_sources for source in p["sources"]):
                            raise ValueError(f"pending owner intent needs newly sourced human evidence: {c.id}")
    # Branches and cycles would make the current projection ambiguous.
    if not existence_only_ids:
        active = {}
        forward_active = {}
        old = {p for c in claims if PROFILE in c.attributes for p in
               (c.attributes[PROFILE].get("previous_state"), c.attributes[PROFILE].get("revises")) if p}
        for c in claims:
            if PROFILE not in c.attributes or c.id in old:
                continue
            p = c.attributes[PROFILE]
            key = (p["record_type"], p["object_id"])
            if key in active:
                raise ValueError(f"continuity object has multiple current records: {key}")
            active[key] = c.id
            if p["record_type"] == "forward_stage" and p["standing"] == "active":
                if p["stage"] in forward_active:
                    raise ValueError(f"forward stage has multiple active records: {p['stage']}")
                forward_active[p["stage"]] = c.id
        for c in claims:
            p = c.attributes.get(PROFILE, {})
            if (c.id in old or p.get("record_type") != "forward_stage"
                    or p.get("standing") not in {"deferred", "rejected"}):
                continue
            target = p.get("alternative_to")
            if target in old:
                lineage = {x.id: (x.statement, x.attributes.get(PROFILE, {})) for x in claims
                           if PROFILE in x.attributes}
                target = enrichment_head(lineage, target)
            target_claim = by_id.get(target)
            if target_claim is None:
                raise ValueError(f"forward stage alternative target missing: {c.id}")
            tp = target_claim.attributes.get(PROFILE, {})
            if (target in old or tp.get("record_type") != "forward_stage"
                    or tp.get("standing") != "active" or tp.get("stage") != p.get("stage")):
                raise ValueError(f"forward stage alternative target mismatch: {c.id}")
    for field in ("previous_state", "revises"):
        predecessors = {}
        for c in claims:
            p = c.attributes.get(PROFILE, {})
            if c.id not in existence_only_ids and p.get(field):
                if p[field] in predecessors.values():
                    raise ValueError(f"continuity has divergent successors: {p[field]}")
                predecessors[c.id] = p[field]
        for node in predecessors:
            seen = set()
            while node in predecessors:
                if node in seen:
                    raise ValueError("continuity predecessor cycle")
                seen.add(node)
                node = predecessors[node]

    # Only declared intellectual origins participate, never decision/feedback edges.
    try:
        tuple(TopologicalSorter(parents).static_order())
    except CycleError as exc:
        raise ValueError("cyclic development origins") from exc


def _repin(root, ref, source):
    """Pin a cited source; a complete historical commit pin is re-verified and kept.

    Keeping it lets an enrichment re-cite its predecessor's original sources
    at their durable revisions instead of re-pinning them to a new commit.
    """
    if set(source) == COMMIT_PIN_FIELDS:
        current = pin_source(root, source["revision"], source["path"], source["quote"])
        if current != source:
            raise ValueError("continuity source pin mismatch: " + evidence_ref(source))
        return current
    if source["path"].startswith(EVIDENCE_PREFIX):
        return pin_file_source(root, ref, source["path"], source["quote"])
    return pin_source(root, ref, source["path"], source["quote"])


def _current_profiles(claims):
    profiles = {c["id"]: c.get("attributes", {}).get(PROFILE) for c in claims}
    profiles = {i: p for i, p in profiles.items() if isinstance(p, dict)}
    old = {p.get(f) for p in profiles.values() for f in ("previous_state", "revises") if p.get(f)}
    return {i: p for i, p in profiles.items() if i not in old}


def prepare_pack(root: Path, ref: str, findings: list, previous: dict | None = None,
                 context: list | None = None, *, require_forcing: bool = True) -> dict:
    """Compile findings into an authored pack.

    ``context`` optionally lists claims from the repository's other packs, so an
    Adaptive assumption audit is checked against every current upstream record.
    ``require_forcing=False`` reproduces packs prepared before the Stage 5
    completion and Adaptive diagnostic contracts (backward-compatibility
    fixtures only); the CLI always requires them.
    """
    from .knowledge import read_authored_claim, stable_id
    pack = json.loads(json.dumps(previous)) if previous is not None else {"schema_version": 2, "claims": [], "relations": []}
    if set(pack) != {"schema_version", "claims", "relations"} or pack["schema_version"] != 2:
        raise ValueError("continuity requires an authored v2 pack")
    if not isinstance(findings, list) or not findings:
        raise ValueError("continuity requires a nonempty findings array")
    for finding in findings:
        profile = dict(finding)
        statement = profile.pop("statement")
        profile["sources"] = [_repin(root, ref, source) for source in profile["sources"]]
        # Identity includes meaning, provenance, standing, producer and predecessors.
        prefix = {"owner_intent": "intent", "forward_stage": "stage",
                  "adaptive_selection": "adaptive"}.get(profile["record_type"], "devstate")
        identifier = stable_id(prefix, json.dumps(profile, sort_keys=True), statement)
        if profile["record_type"] == "owner_intent":
            kind = INTENT_KINDS[profile["role"]]
            status, authority = INTENT_STANDING[profile["standing"]]
        elif profile["record_type"] == "forward_stage":
            if profile["standing"] == "active":
                kind, status, authority = "decision", "declared", "delegated"
            else:
                kind, status, authority = "alternative", "hypothetical", "hypothesis"
        elif profile["record_type"] == "adaptive_selection":
            kind, status, authority = "decision", "declared", "delegated"
        else:
            kind = "lifecycle_state"
            status = "observed" if profile["standing"] in {"observed", "verified", "reviewed"} else "hypothetical"
            authority = "document" if status == "observed" else "hypothesis"
        if (profile["record_type"] == "forward_stage" and profile["stage"] == "product-definition"
                and profile["standing"] in {"deferred", "rejected"} and "rationale" not in profile):
            raise ValueError("a new Product Definition alternative needs a rationale: how it differs in"
                             " identity, beneficiary or boundary, its fit with Owner Intent, verified"
                             " prerequisites, and why it lost and what reopens it")
        if (require_forcing and profile["record_type"] == "forward_stage"
                and profile["stage"] == "development-roadmap"
                and profile["standing"] == "active" and "completion_roadmap" not in profile):
            raise ValueError("a new Stage 5 Development Roadmap needs a completion_roadmap: horizon-1,"
                             " horizon-2 and completion horizons to a usable product, and two or three"
                             " multi-step trajectories each with a four-part rationale and an"
                             " architectural-ceiling / throwaway-adapter check")
        if profile["record_type"] == "adaptive_selection" and (require_forcing or "diagnostics" in profile):
            if "diagnostics" not in profile:
                raise ValueError("a new Adaptive selection needs diagnostics: reality/hard-gains check,"
                                 " empirical outcome evidence audit, upstream assumption and"
                                 " reconsider_when audit, competing stage moves and a next-cycle"
                                 " stop/pivot guardrail")
            known = {c["id"]: c for c in (context or [])}
            known.update({c["id"]: c for c in pack["claims"]})
            validate_diagnostics(profile["diagnostics"], profile, statement)
            require_audit_coverage(profile["diagnostics"], _current_profiles(list(known.values())),
                                   profile["object_id"])
        refs = [evidence_ref(pin) for pin in profile["sources"]]
        claim = {"id": identifier, "kind": kind, "statement": statement, "epistemic_status": status,
                 "authority_kind": authority, "authority_ref": refs[0], "evidence_refs": refs,
                 "attributes": {PROFILE: profile}}
        read_authored_claim(claim, source_ref="continuity proposal", schema_version=2)
        if claim in pack["claims"]:
            continue
        if any(c["id"] == identifier for c in pack["claims"]):
            raise ValueError("continuity record identity collision")
        pack["claims"].append(claim)
        links = [(identifier, "references", c) for c in profile["consumes"]]
        links.extend((identifier, "derived_from", origin)
                     for origin in profile.get("development", {}).get("origins", []))
        if profile["record_type"] == "forward_stage":
            links.extend((identifier, "derived_from", c) for c in profile["consumes"])
        if profile.get("previous_state"):
            if profile["record_type"] == "developmental_state":
                links.append((profile["previous_state"], "transitions_to", identifier))
            else:
                links.append((identifier, "supersedes", profile["previous_state"]))
        if profile.get("revises"):
            links.append((identifier, "supersedes", profile["revises"]))
        for subject, predicate, obj in links:
            pack["relations"].append({"id": stable_id("continuity-edge", subject, predicate, obj),
                                     "subject": subject, "predicate": predicate, "object": obj,
                                     "epistemic_status": status, "derivation": "authored",
                                     "evidence_refs": [claim["authority_ref"]]})
    return compact_pack(pack)


PACK_ROLLOVER_BYTES = 448 * 1024


def compact_pack(pack: dict) -> dict:
    """Drop evidence lists that relations copied from their subject claim.

    Earlier continuity packs repeated every subject claim's full evidence list
    on each of its edges, which made edges most of a pack's bytes. The claim
    keeps the full pinned sources that verify_pins checks; an edge cites the
    claim's authority reference. Edges with their own distinct evidence, and
    edges whose subject is in another pack, are left unchanged. Relation and
    claim identities do not depend on evidence lists, so nothing is renamed.
    """
    claims = {claim["id"]: claim for claim in pack["claims"]}
    for relation in pack["relations"]:
        subject = claims.get(relation["subject"])
        if (subject is not None and PROFILE in subject.get("attributes", {})
                and len(relation["evidence_refs"]) > 1
                and relation["evidence_refs"] == subject["evidence_refs"]):
            relation["evidence_refs"] = [subject["authority_ref"]]
    return pack


def select_context(claims, relations):
    records = sorted((c for c in claims.values() if PROFILE in c["attributes"]), key=lambda c: c["id"])
    ids = {c["id"] for c in records}
    edges = [r for r in relations if r["subject"] in ids and r["object"] in ids]
    historical = {p for c in records for p in
                  [c["attributes"][PROFILE].get("previous_state"), c["attributes"][PROFILE].get("revises")] if p}
    queue = [{"id": c["id"], "question": c["attributes"][PROFILE]["ratification_question"]}
             for c in records if c["id"] not in historical and c["attributes"][PROFILE]["standing"] in PENDING]
    return records, edges, {"current_ids": sorted(ids - historical), "owner_ratification_queue": queue}


_DIGEST_FIELDS = (
    "object_id", "record_type", "role", "stage", "dimension", "standing", "disposition", "target",
    "alternative_ref", "alternative_to", "claim_ceiling", "reconsider_when", "ratification_question",
)


def current_digest(records, context):
    """Current records only, each with its limit, reopening condition and replaced inputs.

    "Current" means no later record supersedes it, not that it is still true. An
    input counts as replaced when a later record changed it; a successor that only
    added reasoning keeps its predecessor's standing (see ``enrichment_aliases``).
    """
    by_id = {c["id"]: c for c in records}
    lineage = {i: (c["statement"], c["attributes"][PROFILE]) for i, c in by_id.items()}
    current = context["current_ids"]
    aliases = {i: enrichment_aliases(lineage, i) for i in current}
    standing_ids = {alias: i for i in current for alias in aliases[i]}
    entries = []
    for identifier in current:
        profile = by_id[identifier]["attributes"][PROFILE]
        entry = {"id": identifier, "statement": by_id[identifier]["statement"],
                 **{k: profile[k] for k in _DIGEST_FIELDS if profile.get(k)}}
        target = profile.get("alternative_to")
        if target in standing_ids and target != standing_ids[target]:
            entry["enriched_incumbent"] = standing_ids[target]
        # A revision normally cites the record it revises; that is lineage, not a changed input.
        revised = {lineage[i][1].get(k) for i in aliases[identifier] for k in ("previous_state", "revises")}
        inputs = [i for i in profile["consumes"] if i not in revised]
        replaced = [i for i in inputs if i in by_id and i not in standing_ids]
        missing = [i for i in inputs if i not in by_id]
        if replaced:
            entry["rests_on_replaced"] = replaced
        if missing:
            entry["rests_on_missing"] = missing
        if roadmap := profile.get("completion_roadmap"):
            entry["immediate_steps"] = roadmap["horizons"][0]["steps"]
        if diagnostics := profile.get("diagnostics"):
            entry["guardrail"] = diagnostics["guardrail"]
        entries.append(entry)
    marked = {e["id"] for e in entries if "rests_on_replaced" in e or "rests_on_missing" in e}
    by_entry = {e["id"]: e for e in entries}
    for identifier, entry in by_entry.items():
        profile = by_id[identifier]["attributes"][PROFILE]
        if check := [i for i in profile["consumes"] if i in marked and i != identifier]:
            entry["inputs_to_check"] = check
        for item in (profile.get("diagnostics") or {}).get("assumption_audit", []):
            if item["status"] != "held" and item["subject"] in standing_ids:
                by_entry[standing_ids[item["subject"]]].setdefault("audit_warnings", []).append(
                    {"check": item["check"], "status": item["status"], "recorded_by": identifier})
    entries.sort(key=lambda e: (e["record_type"], e.get("stage", ""), e["object_id"], e["id"]))
    return {
        "current_records": entries,
        "superseded_records_omitted": len(by_id) - len(entries),
        "reading": [
            "Current means not superseded by another record; it does not mean still true.",
            "rests_on_replaced names direct inputs that a later record changed. Check whether the "
            "conclusion still holds; for a past review or observation it may be expected.",
            "inputs_to_check names current inputs that are themselves marked. Longer chains are not expanded.",
            "audit_warnings repeats what a current stage selection recorded about a record when it was made.",
            "Reasoning, sources and history are omitted. Use --operation explain --subject ID for one record.",
        ],
    }


def revisit_candidates(digest, observations):
    """Pair a dormant alternative with its incumbent without deciding relevance."""
    terms = list(dict.fromkeys(s.strip().casefold() for s in observations))
    if not terms or "" in terms:
        raise ValueError("supply nonempty --revisit phrases")
    current = {item["id"]: item for item in digest["current_records"]}
    candidates = []
    eligible = missing = 0
    for item in current.values():
        if item["standing"] not in ("deferred", "rejected"):
            continue
        condition = item.get("reconsider_when")
        if not condition:
            missing += 1
            continue
        eligible += 1
        matches = [term for term in terms if term in condition.casefold()]
        if matches:
            candidates.append({
                "alternative": item,
                "incumbent": current.get(item.get("enriched_incumbent", item.get("alternative_to"))),
                "matched_phrases": matches,
                "condition_satisfied": None,
            })
    return {
        "conditions_searched": eligible,
        "pending_questions": [item for item in current.values() if item.get("ratification_question")],
        "without_condition": missing,
        "candidates": candidates,
        "scope": "Literal phrases in current deferred/rejected continuity conditions only. "
                 "A missing incumbent means no current or reasoning-enriched match. No match rules nothing out.",
        "next": "Check original sources and counterevidence. Compare the incumbent, alternative "
                "and an independently conceived option against the changed circumstances. "
                "No decision or authorization follows from a match.",
    }
