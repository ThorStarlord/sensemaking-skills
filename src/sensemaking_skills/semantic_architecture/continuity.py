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
    if not (common | specific) <= set(p) <= common | specific | optional:
        raise ValueError(f"invalid continuity fields: {identifier}")
    _validate_rationale(p, identifier)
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


def prepare_pack(root: Path, ref: str, findings: list, previous: dict | None = None) -> dict:
    from .knowledge import read_authored_claim, stable_id
    pack = json.loads(json.dumps(previous)) if previous is not None else {"schema_version": 2, "claims": [], "relations": []}
    if set(pack) != {"schema_version", "claims", "relations"} or pack["schema_version"] != 2:
        raise ValueError("continuity requires an authored v2 pack")
    if not isinstance(findings, list) or not findings:
        raise ValueError("continuity requires a nonempty findings array")
    for finding in findings:
        profile = dict(finding)
        statement = profile.pop("statement")
        profile["sources"] = [
            pin_file_source(root, ref, source["path"], source["quote"])
            if source["path"].startswith(EVIDENCE_PREFIX)
            else pin_source(root, ref, source["path"], source["quote"])
            for source in profile["sources"]
        ]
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
