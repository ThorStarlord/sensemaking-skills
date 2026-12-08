"""Path-scoped architecture and ontology queries over reviewed knowledge (ADR 0033).

Pure functions over the claim and relation payloads already read from an
indexed revision. They retrieve explicitly declared links only. A path that no
component covers is reported NOT ASSESSED, never as "no rules apply".
"""

from __future__ import annotations

import re
from typing import Any, Iterable, Mapping

from .consequence_standing import assessment_supersession, possibility_value_feedback
from .knowledge import (
    CONSEQUENCE_ASSESSMENT_KEYS, POSSIBILITY_SOURCE_CONDITION_KINDS,
    _valid_repo_path, is_path_scope,
)
from .source_access import _local_evidence_path

OPERATIONS = frozenset({"rules-for", "term", "orientation-summary", "product-outline",
                        "possibility-ecology", "context-for"})
NOT_ASSESSED_NOTE = (
    "NOT ASSESSED: no declared component covers this path. Absence here is not evidence "
    "that no rule applies; inspect the code and governing documents before editing."
)


def glob_to_regex(glob: str) -> re.Pattern[str]:
    """Repository-relative glob: `**` crosses directories, `*` and `?` do not."""
    out: list[str] = []
    index = 0
    while index < len(glob):
        char = glob[index]
        if glob.startswith("**/", index):
            out.append("(?:.*/)?")
            index += 3
            continue
        if glob.startswith("**", index):
            out.append(".*")
            index += 2
            continue
        if char == "*":
            out.append("[^/]*")
        elif char == "?":
            out.append("[^/]")
        else:
            out.append(re.escape(char))
        index += 1
    return re.compile("^" + "".join(out) + "$")


def _scope_matches(scope: str, path: str) -> bool:
    if is_path_scope(scope):
        return bool(glob_to_regex(scope).match(path))
    return False


def _components_for_path(claims: Mapping[str, dict], path: str) -> list[str]:
    """A citation is provenance, not ownership."""
    return sorted(cid for cid, claim in claims.items()
                  if claim["kind"] == "component"
                  and path in claim.get("attributes", {}).get("owned_paths", []))


def _rule_applies(rule_id: str, rule: Mapping[str, Any], path: str,
                  targets: set[str], relations: Iterable[dict]) -> list[str]:
    reasons = [f"path scope {scope}" for scope in rule["attributes"].get("applies_to", [])
               if _scope_matches(scope, path)]
    reasons.extend(f"declared graph target {rel['object']}" for rel in relations
                   if rel["predicate"] == "applies_to" and rel["subject"] == rule_id
                   and rel["object"] in targets)
    return sorted(set(reasons))


def rules_for(claims: Mapping[str, dict], relations: Iterable[dict], *, path: str, limit: int) -> dict:
    """Retrieve declared architecture guidance while preserving its evidence limits."""
    edges = list(relations)
    owners = _components_for_path(claims, path)
    owner_set = set(owners)
    layers = sorted({r["object"] for r in edges if r["predicate"] == "belongs_to"
                     and r["subject"] in owner_set and claims.get(r["object"], {}).get("kind") == "layer"})
    contexts = sorted({r["object"] for r in edges if r["predicate"] == "belongs_to"
                       and r["subject"] in owner_set and claims.get(r["object"], {}).get("kind") == "bounded_context"})
    tests = sorted({r["object"] for r in edges if r["predicate"] == "tested_by" and r["subject"] in owner_set})
    targets = owner_set | set(layers) | set(contexts)
    applicable = []
    for cid, claim in sorted(claims.items()):
        if claim["kind"] != "architecture_rule":
            continue
        reasons = _rule_applies(cid, claim, path, targets, edges)
        if reasons:
            applicable.append({
                "claim_id": cid, "rule_type": claim["attributes"].get("rule_type"),
                "severity": claim["attributes"].get("severity"),
                "epistemic_status": claim.get("epistemic_status"),
                "authority_kind": claim.get("authority_kind"),
                "authority_ref": claim.get("authority_ref"),
                "evidence_refs": claim.get("evidence_refs", []),
                "matched_by": reasons, "statement": claim["statement"],
            })
    return {
        "path": path, "coverage_status": "COVERED" if owners else "NOT_ASSESSED",
        "ownership_ambiguous": len(owners) > 1,
        "owning_components": owners[:limit],
        "layers": layers[:limit], "bounded_contexts": contexts[:limit],
        "applicable_rules": applicable[:limit], "tests": tests[:limit],
        "truncated": any(len(a) > limit for a in (owners, layers, contexts, applicable, tests)),
        "note": None if owners else NOT_ASSESSED_NOTE,
    }


HISTORY_KINDS = frozenset({"incident", "lesson", "observation"})
INACTIVE_STATUSES = frozenset({"superseded", "contested", "invalidated"})
CONTEXT_NOTE = (
    "Explicit links only: an item appears because a reviewed relation or a declared path "
    "scope names it, never because its name or a neighbouring file looks similar. Relevance "
    "does not establish semantic truth or action authority. A linked alternative "
    "is not automatically endorsed or rejected."
)
CONSTRAINT_KINDS = frozenset({"invariant", "constraint"})
_EMPTY_CATEGORY_NOTES = {
    "contracts": "No explicitly linked contract is recorded for the owning components. "
                 "Absence here is not evidence that no contract applies.",
    "constraints": "No explicitly linked invariant or constraint is recorded for the owners, "
                   "rules or linked decisions. Constraints may exist outside the indexed "
                   "revision; this is not a clearance.",
    "decisions": "No explicitly linked decision is recorded for the owners or rules. "
                 "Decisions may exist outside the indexed revision.",
    "alternatives": "No alternative is explicitly linked to a decision in this "
                    "bounded task context; other viable options may exist.",
    "history": "No explicitly linked incident, lesson or observation is recorded. "
               "Prior occurrences may exist outside the indexed revision.",
    "verification_refs": "No linked verification record is recorded. Tests may exist in the "
                         "repository and were not assessed here.",
}


def is_repository_file_path(value: str) -> bool:
    """Validate path syntax only, without checking whether a file exists."""
    return _valid_repo_path(value, glob=False) and not value.endswith("/")


# Limits a record states about itself. Returned as written on every context item, so a reader can
# judge applicability at retrieval time; the system does not establish that they apply here.
RECORDED_CONDITION_KEYS = (
    "scope", "claim_ceiling", "known_limits", "exclusion_condition", "revisit_when",
    "staleness_condition", "decision_changed", "operationalized_by", "revised",
    "counterevidence",
)


def _context_item(cid: str, claim: Mapping[str, Any], matched_by: set[str]) -> dict:
    item = {
        "claim_id": cid, "kind": claim["kind"], "statement": claim["statement"],
        "epistemic_status": claim.get("epistemic_status"),
        "authority_kind": claim.get("authority_kind"),
        "authority_ref": claim.get("authority_ref"),
        "evidence_refs": claim.get("evidence_refs", []),
        "matched_by": sorted(matched_by),
    }
    attributes = claim.get("attributes") or {}
    conditions = {key: attributes[key] for key in RECORDED_CONDITION_KEYS if key in attributes}
    if conditions:
        item["recorded_conditions"] = conditions
    if "assessment_status" in attributes:
        # Authored consequence assessment carried by the existing context item.
        # The status is an observation of consistency, never a verdict.
        item["consequence_assessment"] = {
            key: attributes[key] for key in CONSEQUENCE_ASSESSMENT_KEYS if key in attributes
        }
    return item


def _annotate_assessment_supersession(
    items: Iterable[dict],
    *,
    superseded_by: Mapping[str, set[str]],
    cyclic: set[str],
) -> None:
    """Mark consequence assessments active or superseded without rewriting status."""
    for item in items:
        assessment = item.get("consequence_assessment")
        if not assessment:
            continue
        assessment_id = item["claim_id"]
        authored_superseded = assessment.get("assessment_status") == "SUPERSEDED"
        assessment["active"] = (
            not authored_superseded
            and (assessment_id in cyclic or assessment_id not in superseded_by)
        )
        if assessment_id in cyclic:
            assessment["supersession_integrity"] = "CYCLE"
        elif assessment_id in superseded_by:
            assessment["superseded_by"] = sorted(superseded_by[assessment_id])


def _test_evidence_verifications(claims: Mapping[str, dict], path: str) -> dict[str, list[str]]:
    """Verification records that explicitly name this file as authority or evidence.

    A reviewed verification claim whose ``authority_ref`` is the file, or whose
    ``evidence_refs`` identify the file (plain, line-qualified or fragment-
    qualified), is verification context for it when the file is unowned.
    This is provenance, never ownership: no component is created, and claim kinds
    other than verification that merely cite the file do not qualify.
    """
    found: dict[str, list[str]] = {}
    for cid, claim in claims.items():
        if claim.get("kind") != "verification":
            continue
        reasons = []
        if claim.get("authority_ref") == path:
            reasons.append("authority_ref: this file is the authority of this verification claim")
        if any(
            isinstance(reference, str) and _local_evidence_path(reference) == path
            for reference in claim.get("evidence_refs", [])
        ):
            reasons.append("evidence_ref: this file is cited in this verification claim's evidence")
        if reasons:
            found[cid] = reasons
    return found


RELEVANCE_NOTE = (
    "Candidates only. Each record reaches this file through a capability that an owning "
    "component implements, or by citing the file as evidence or authority. Neither route "
    "establishes that the record applies to this file: a capability can hold constraints "
    "that bind other implementation files, and a citation is provenance, not ownership. "
    "Inspect the route and the original source; a record that does apply is anchored to "
    "the owner through reviewed knowledge, not by this listing."
)
_CANDIDATE_CATEGORY = {
    "contract": "contracts", "invariant": "constraints", "constraint": "constraints",
    "decision": "decisions", "alternative": "alternatives", "incident": "history",
    "lesson": "history", "observation": "history", "verification": "verification_refs",
}
_CATEGORY_ORDER = ("contracts", "constraints", "decisions", "alternatives", "history",
                   "verification_refs")
_CAPABILITY_TARGET_KINDS = {
    "constrained_by": CONSTRAINT_KINDS, "decided_by": frozenset({"decision"}),
    "tested_by": frozenset({"verification"}),
}
_HISTORY_PREDICATES = frozenset({"references", "learned_from", "contradicts"})


def lesson_citing_records(
    lesson_id: object,
    claims: Mapping[str, Mapping[str, Any]],
    relations: Iterable[Mapping[str, Any]],
) -> list[dict]:
    """Reviewed incident, lesson and observation records that link to a lesson.

    Typically these are later applications, adaptations, narrowings or rejections that a
    later agent should read before reuse. A link does not say which of those it is; that
    stays NOT_ESTABLISHED until the record itself is read. Callers that scan several
    lessons must pass a reusable sequence, not a one-shot iterator.
    """
    records: list[dict] = []
    for relation in relations:
        subject = relation.get("subject")
        if (relation.get("object") != lesson_id or subject == lesson_id
                or relation.get("predicate") not in _HISTORY_PREDICATES):
            continue
        kind = (claims.get(subject) or {}).get("kind")
        if kind not in HISTORY_KINDS:
            continue
        relation_attributes = relation.get("attributes")
        scope = (relation_attributes.get("scope")
                 if isinstance(relation_attributes, Mapping) else None)
        records.append({
            "id": subject,
            "kind": kind,
            "predicate": relation.get("predicate"),
            "relation": relation.get("id"),
            "relation_scope": scope if scope not in (None, "", []) else "NOT_RECORDED",
        })
    return records


def _evidence_paths(claim: Mapping[str, Any]) -> set[str]:
    """Supported file evidence identities; retain original citations in the record."""
    paths: set[str] = set()
    for reference in claim.get("evidence_refs", []):
        if isinstance(reference, str):
            path = _local_evidence_path(reference)
            if path is not None:
                paths.add(path)
    return paths


def _mechanical(record: Mapping[str, Any]) -> bool:
    return record.get("authority_kind") == "mechanical" or record.get("derivation") == "mechanical"


def relevance_candidates(
    claims: Mapping[str, dict], relations: Iterable[dict], *, path: str,
    owners: set[str], excluded: set[str], limit: int,
) -> dict:
    """Indexed records that reach a file without a link the context categories follow.

    Two explicit routes, both read from record fields and never from names or
    neighbouring files: a capability that an owning component implements
    (``implemented_by``) and its constraint, decision, verification and history
    links; and a claim whose ``evidence_refs`` or ``authority_ref`` name the file.
    Mechanical claims and relations never qualify, and records the context
    categories already hold are excluded. The result is a separate candidate
    section: it adds no owner, and applicability to the file stays unestablished.
    The caller's own returned claim and relation IDs are not changed by it.
    """
    edges = [rel for rel in relations if not _mechanical(rel)]

    def kind(cid: str) -> str | None:
        return claims.get(cid, {}).get("kind")

    implementers: dict[str, set[str]] = {}
    owner_links: dict[str, dict[str, set[str]]] = {}
    for rel in edges:
        if (rel["predicate"] == "implemented_by" and kind(rel["subject"]) == "capability"
                and kind(rel["object"]) == "component"):
            implementers.setdefault(rel["subject"], set()).add(rel["object"])
            if rel["object"] in owners:
                owner_links.setdefault(rel["subject"], {}).setdefault(rel["object"], set()).add(rel["id"])

    reasons: dict[str, set[str]] = {}
    routes: dict[str, set[str]] = {}
    route_relations: dict[str, set[str]] = {}
    route_capabilities: dict[str, set[str]] = {}

    def capability_candidate(target: str, capability: str, rel: Mapping[str, Any]) -> None:
        if target in excluded or kind(target) not in _CANDIDATE_CATEGORY or _mechanical(claims[target]):
            return
        shared = len(implementers[capability])
        for owner, link_ids in sorted(owner_links[capability].items()):
            text = (f"capability route: {capability} implemented_by {owner} "
                    f"({', '.join(sorted(link_ids))}); relation {rel['id']}: "
                    f"{rel['subject']} {rel['predicate']} {rel['object']}")
            if shared > 1:
                text += f"; {shared} components implement this capability"
            reasons.setdefault(target, set()).add(text)
            route_relations.setdefault(target, set()).update(link_ids)
        routes.setdefault(target, set()).add("capability")
        route_relations.setdefault(target, set()).add(rel["id"])
        route_capabilities.setdefault(target, set()).add(capability)

    for rel in edges:
        s, p, o = rel["subject"], rel["predicate"], rel["object"]
        if s in owner_links:
            if kind(o) in _CAPABILITY_TARGET_KINDS.get(p, ()):
                capability_candidate(o, s, rel)
            elif p in _HISTORY_PREDICATES and kind(o) in HISTORY_KINDS:
                capability_candidate(o, s, rel)
        elif o in owner_links:
            if p == "decided_by" and kind(s) == "decision":
                capability_candidate(s, o, rel)
            elif p in _HISTORY_PREDICATES and kind(s) in HISTORY_KINDS:
                capability_candidate(s, o, rel)

    other_citing: dict[str, int] = {}
    for cid, claim in claims.items():
        if cid in excluded or _mechanical(claim):
            continue
        cited_as = []
        if claim.get("authority_ref") == path:
            cited_as.append("citation route: authority_ref of this record is this file")
        if path in _evidence_paths(claim):
            cited_as.append("citation route: evidence_refs of this record cite this file")
        if not cited_as:
            continue
        if claim["kind"] not in _CANDIDATE_CATEGORY:
            other_citing[claim["kind"]] = other_citing.get(claim["kind"], 0) + 1
            continue
        reasons.setdefault(cid, set()).update(cited_as)
        routes.setdefault(cid, set()).add("citation")

    def category(cid: str) -> str:
        return _CANDIDATE_CATEGORY[claims[cid]["kind"]]

    ordered = sorted(reasons, key=lambda cid: (_CATEGORY_ORDER.index(category(cid)), cid))
    shown = ordered[:limit]
    by_category: dict[str, int] = {}
    returned_by_category: dict[str, int] = {}
    for position, cid in enumerate(ordered):
        by_category[category(cid)] = by_category.get(category(cid), 0) + 1
        if position < limit:
            returned_by_category[category(cid)] = returned_by_category.get(category(cid), 0) + 1
    items = [{
        **_context_item(cid, claims[cid], reasons[cid]),
        "category": category(cid),
        "routes": sorted(routes[cid]),
        "applicability": "NOT_ESTABLISHED",
    } for cid in shown]
    capabilities = [{
        "claim_id": capability,
        "epistemic_status": claims[capability].get("epistemic_status"),
        "implemented_by": sorted(owner_links[capability]),
        "relation_ids": sorted({rid for ids in owner_links[capability].values() for rid in ids}),
        "implementing_component_total": len(implementers[capability]),
    } for capability in sorted(owner_links)]
    if ordered:
        note = RELEVANCE_NOTE
    else:
        note = ("No indexed record of a context kind reaches this file through an implemented "
                "capability or a citation beyond the context above. This is not evidence that "
                "nothing else applies.")
        if other_citing:
            note += " Records of other kinds cite the file; see other_citing_kinds."
    return {
        "status": "CANDIDATES_NOT_ESTABLISHED" if ordered else "NONE_RECORDED",
        "items": items, "total": len(ordered), "omitted": max(0, len(ordered) - limit),
        "by_category": by_category, "returned_by_category": returned_by_category,
        "route_relation_ids": sorted({rid for cid in shown for rid in route_relations.get(cid, ())}),
        "route_capability_ids": sorted({cap for cid in shown for cap in route_capabilities.get(cid, ())}),
        "implemented_capabilities": capabilities[:limit],
        "implemented_capabilities_omitted": max(0, len(capabilities) - limit),
        "other_citing_kinds": dict(sorted(other_citing.items())),
        "note": note,
    }


def _disclose_relevance_candidates(context: dict, section: Mapping[str, Any], *, limit: int) -> None:
    """Record candidates in the context's own gap, omission and truncation fields."""
    gaps = context["knowledge_gaps"]
    total, omitted = section["total"], section["omitted"]
    if total:
        for gap in gaps:
            category = "verification_refs" if gap["category"] == "owner_verification" else gap["category"]
            count = section["by_category"].get(category, 0)
            if gap["status"] == "NOT_ASSESSED" and count:
                returned = section["returned_by_category"].get(category, 0)
                gap["note"] += (f" {count} relevance candidate(s) of this kind exist ({returned} returned "
                                "under relevance_candidates); their applicability to this file is not "
                                "established.")
        caveats = sorted(item["claim_id"] for item in section["items"]
                         if item["epistemic_status"] in INACTIVE_STATUSES | {"hypothetical"})
        note = (f"{total} indexed record(s) reach this file only through an implemented capability "
                f"or a citation; {len(section['items'])} are returned under relevance_candidates, not "
                "in the categories above. Applicability to this file is NOT established.")
        if caveats:
            note += (f" {len(caveats)} returned candidate(s) are hypothetical, superseded, contested "
                     f"or invalidated: {', '.join(caveats[:8])}.")
        gaps.append({"category": "relevance_candidates", "status": "CANDIDATES_NOT_ESTABLISHED",
                     "note": note})
    capabilities_omitted = section["implemented_capabilities_omitted"]
    context["omitted"]["relevance_candidates"] = omitted
    if omitted or capabilities_omitted:
        context["truncated"] = True
        cut = [f"{count} {label}" for count, label in (
            (omitted, "relevance candidate(s)"),
            (capabilities_omitted, "implemented capability record(s)")) if count]
        gaps.append({"category": "relevance_candidates", "status": "TRUNCATED",
                     "note": f"{' and '.join(cut)} beyond the limit of {limit} are not returned. "
                             "Omitted candidates are neither listed nor checked for source overlap."})


def context_for(
    claims: Mapping[str, dict], relations: Iterable[dict], *, path: str, limit: int,
) -> tuple[dict, list[str], list[str]]:
    """Task context for one repository file, each item tied to the explicit link behind it.

    Ownership and path-scoped rules come from rules_for. Contracts, constraints,
    decisions, history, verification and recorded alternatives enter only through
    explicit relations from an owning component, an applicable rule, or a linked
    decision. Constraints are invariant or constraint claims reached by
    constrained_by. Bounded second hops recover decision -> derived_from ->
    observation, directly linked decision -> references/contradicts -> alternative
    records, and linked decision -> constrained_by -> constraint. Returns the context
    and the claim and relation IDs grounding the visible, bounded result, both
    in deterministic order. Category totals may include omitted records.

    A file that no component owns can also reach verification records that name it
    as authority or evidence, and the components those records verify. Both are
    relevance, never ownership, and are reported as such.
    """
    edges = list(relations)
    base = rules_for(claims, edges, path=path, limit=len(claims) + len(edges) + 1)
    owners = set(base["owning_components"])
    rule_ids = {rule["claim_id"] for rule in base["applicable_rules"]}
    layer_ids = set(base["layers"]) | set(base["bounded_contexts"])
    # Verification relevance applies only to a file no component owns, so owned paths
    # keep their existing response. A component verified by such a record anchors its
    # decisions, constraints and history; it never becomes an owner of contracts or rules.
    test_verifications = {} if owners else _test_evidence_verifications(claims, path)
    base_anchors = owners | rule_ids
    buckets: dict[str, dict[str, set[str]]] = {
        "contracts": {}, "constraints": {}, "decisions": {}, "alternatives": {},
        "history": {}, "verification_refs": {},
    }
    # Retain link provenance by category item. A per-category limit may omit an
    # item, so its edges must not displace evidence for items actually returned.
    link_relation_ids: dict[str, dict[str, set[str]]] = {name: {} for name in buckets}
    structural_relation_ids: set[str] = set()

    def link(bucket: str, target: str, rel: Mapping[str, Any], via: str = "") -> None:
        text = f"{via}relation {rel['subject']} {rel['predicate']} {rel['object']}"
        buckets[bucket].setdefault(target, set()).add(text)
        link_relation_ids[bucket].setdefault(target, set()).add(rel["id"])

    # The verification bucket has two sources: file matches, and tested_by links from
    # owners and applicable rules. Only owners and rules expand to their verification
    # records; a verified component adds its decisions, constraints and history, not
    # every test of it. Built before the verified-component derivation below, because
    # that derivation must read the bucket's displayed selection.
    for cid, reasons in test_verifications.items():
        buckets["verification_refs"][cid] = set(reasons)
    for rel in edges:
        if (rel["predicate"] == "tested_by" and rel["subject"] in base_anchors
                and claims.get(rel["object"], {}).get("kind") == "verification"):
            link("verification_refs", rel["object"], rel)
    # A verified component is returned only with a supporting verification record that
    # this response displays: the first `limit` of the whole verification bucket in
    # deterministic order. A rule-added record can sort before a file match and displace
    # it, so visibility comes from that displayed selection, not from file matches alone.
    # Components supported only by hidden records are counted as omitted, never returned.
    displayed_verifications = set(sorted(buckets["verification_refs"])[:limit])
    verified_all: set[str] = set()
    supported_text: dict[str, set[str]] = {}
    supported_rel_ids: dict[str, set[str]] = {}
    for rel in edges:
        if (rel["predicate"] == "tested_by" and rel["object"] in test_verifications
                and claims.get(rel["subject"], {}).get("kind") == "component"):
            verified_all.add(rel["subject"])
            if rel["object"] in displayed_verifications:
                supported_text.setdefault(rel["subject"], set()).add(
                    f"relation {rel['id']}: {rel['subject']} tested_by {rel['object']} "
                    "(this component is verified by the file's verification record; not ownership)")
                supported_rel_ids.setdefault(rel["subject"], set()).add(rel["id"])
    verified_components = sorted(supported_text)[:limit]
    verified_text = {cid: supported_text[cid] for cid in verified_components}
    verified_rel_ids = {cid: supported_rel_ids[cid] for cid in verified_components}
    anchors = base_anchors | set(verified_components)

    for rel in edges:
        s, p, o = rel["subject"], rel["predicate"], rel["object"]
        s_kind, o_kind = claims.get(s, {}).get("kind"), claims.get(o, {}).get("kind")
        if p == "exposes" and s in owners and o_kind == "contract":
            link("contracts", o, rel)
        elif p == "flows_to" and (s in owners or o in owners):
            carried = rel.get("attributes", {}).get("carries")
            if claims.get(carried, {}).get("kind") == "contract":
                link("contracts", carried, rel)
        elif p == "decided_by" and (s in anchors or o in anchors):
            target = o if s in anchors else s
            if claims.get(target, {}).get("kind") == "decision":
                link("decisions", target, rel)
        elif p == "constrained_by" and s in anchors and o_kind in CONSTRAINT_KINDS:
            link("constraints", o, rel)
        elif p in {"references", "learned_from", "contradicts"}:
            if s in anchors and o_kind in HISTORY_KINDS:
                link("history", o, rel)
            elif o in anchors and s_kind in HISTORY_KINDS:
                link("history", s, rel)
        elif p == "belongs_to" and s in owners and o in layer_ids:
            structural_relation_ids.add(rel["id"])
        elif p == "applies_to" and s in rule_ids and o in owners | layer_ids:
            structural_relation_ids.add(rel["id"])
    for rel in edges:
        s, p, o = rel["subject"], rel["predicate"], rel["object"]
        if (p == "derived_from" and s in buckets["decisions"]
                and claims.get(o, {}).get("kind") in HISTORY_KINDS):
            link("history", o, rel, via="second hop through linked decision: ")
        elif p in {"references", "contradicts"}:
            if s in buckets["decisions"] and claims.get(o, {}).get("kind") == "alternative":
                link("alternatives", o, rel, via="second hop through linked decision: ")
            elif o in buckets["decisions"] and claims.get(s, {}).get("kind") == "alternative":
                link("alternatives", s, rel, via="second hop through linked decision: ")
        elif (p == "constrained_by" and s in buckets["decisions"]
                and claims.get(o, {}).get("kind") in CONSTRAINT_KINDS):
            link("constraints", o, rel, via="second hop through linked decision: ")

    def items(bucket: str) -> list[dict]:
        return [_context_item(cid, claims[cid], buckets[bucket][cid]) for cid in sorted(buckets[bucket])]

    contracts, decisions = items("contracts"), items("decisions")
    constraints = items("constraints")
    alternatives = items("alternatives")
    history, verification = items("history"), items("verification_refs")
    superseded_by, cyclic = assessment_supersession(claims, edges)
    _annotate_assessment_supersession(
        history, superseded_by=superseded_by, cyclic=cyclic
    )
    for item in history:
        # A linked lesson can be adapted, narrowed or contested by records that link to the
        # lesson but not to this file; list them so the reader knows what else to read.
        if item["kind"] == "lesson":
            item["citing_records"] = lesson_citing_records(item["claim_id"], claims, edges)
    lists = {"contracts": contracts, "constraints": constraints, "decisions": decisions,
             "alternatives": alternatives, "history": history,
             "verification_refs": verification}
    verified_list = [_context_item(cid, claims[cid], verified_text[cid]) for cid in verified_components]
    totals = {
        "owning_components": len(owners), "architecture_rules": len(rule_ids),
        "layers": len(base["layers"]), "bounded_contexts": len(base["bounded_contexts"]),
        "verified_components": len(verified_all),
        **{name: len(group) for name, group in lists.items()},
    }
    omitted = {name: max(0, total - limit) for name, total in totals.items()}
    # Every verified component not returned counts, including components supported
    # only by an omitted verification record; the limit arithmetic would undercount.
    omitted["verified_components"] = len(verified_all) - len(verified_list)
    truncated = any(omitted.values())

    gaps: list[dict] = []
    if not owners:
        gaps.append({"category": "ownership", "status": "NOT_ASSESSED", "note": NOT_ASSESSED_NOTE})
    elif len(owners) > 1:
        shown = min(len(owners), limit)
        gaps.append({"category": "ownership", "status": "AMBIGUOUS",
                     "note": f"{len(owners)} reviewed components declare this path; "
                             f"{shown} shown, {len(owners) - shown} omitted by limit."})
    if test_verifications:
        gaps.append({"category": "verification_relevance", "status": "NOT_AN_OWNER",
                     "note": f"No component owns this file. {len(test_verifications)} verification "
                             "record(s) name it as authority or evidence; those links show relevance only. "
                             "They do not establish ownership, architectural dependency or runtime behaviour."})
        if not verified_all:
            gaps.append({"category": "verified_components", "status": "NOT_ASSESSED",
                         "note": "No component records a tested_by relation to the verification "
                                 "record(s) above, so no verified component context is available."})
        elif len(verified_all) > len(verified_list):
            gaps.append({"category": "verified_components", "status": "TRUNCATED",
                         "note": f"{len(verified_all) - len(verified_list)} verified component(s) are "
                                 "not returned: beyond the limit, or supported only by verification "
                                 "record(s) the limit omitted. Their decisions, constraints and history "
                                 "are not expanded."})
    if not rule_ids:
        gaps.append({"category": "architecture_rules", "status": "NOT_ASSESSED",
                     "note": "No rule matched this path by declared scope or graph link. "
                             "This is not evidence that no rule applies."})
    for name, group in lists.items():
        if not group:
            note = (_EMPTY_CATEGORY_NOTES[name] if anchors else
                    "Cannot assess: no owning component or applicable rule anchors this path.")
            gaps.append({"category": name, "status": "NOT_ASSESSED", "note": note})
    # Include owner and layer claims as well as the expanded linked categories:
    # a hypothetical owner or constraint is not an established obligation.
    considered_ids = owners | layer_ids | rule_ids | set(verified_components) | {
        item["claim_id"] for group in lists.values() for item in group
    }
    inactive = sorted(cid for cid in considered_ids
                      if claims[cid].get("epistemic_status") in INACTIVE_STATUSES)
    if inactive:
        gaps.append({"category": "epistemic_status", "status": "EPISTEMIC_CAVEAT",
                     "note": f"{len(inactive)} contextual record(s) are superseded, contested or "
                             f"invalidated: {', '.join(inactive[:8])}. "
                             "They are not current obligations."})
    hypothetical = sorted(cid for cid in considered_ids
                          if claims[cid].get("epistemic_status") == "hypothetical")
    if hypothetical:
        gaps.append({"category": "epistemic_status", "status": "HYPOTHETICAL_CAVEAT",
                     "note": f"{len(hypothetical)} contextual record(s) are hypothetical: "
                             f"{', '.join(hypothetical[:8])}. "
                             "These are unconfirmed possibilities, not established architectural obligations."})
    if truncated:
        gaps.append({"category": "limits", "status": "TRUNCATED",
                     "note": f"Categories above the limit of {limit} are cut; see omitted counts."})

    owner_list = sorted(owners)[:limit]
    layer_list = base["layers"][:limit]
    context_list = base["bounded_contexts"][:limit]
    rule_list = base["applicable_rules"][:limit]
    context = {
        "target_path": path,
        "ownership": {
            "coverage_status": base["coverage_status"], "components": owner_list,
            "ambiguous": base["ownership_ambiguous"],
            "layers": layer_list, "bounded_contexts": context_list,
        },
        "architecture_rules": rule_list,
        "contracts": contracts[:limit], "constraints": constraints[:limit],
        "decisions": decisions[:limit],
        "alternatives": alternatives[:limit],
        "history": history[:limit], "verification_refs": verification[:limit],
        "verified_components": verified_list[:limit],
        "knowledge_gaps": gaps, "omitted": omitted, "truncated": truncated,
        "note": CONTEXT_NOTE,
    }
    returned: set[str] = {*owner_list, *layer_list, *context_list, *(r["claim_id"] for r in rule_list)}
    for group in (contracts, constraints, decisions, alternatives, history, verification):
        returned.update(item["claim_id"] for item in group[:limit])
    returned.update(item["claim_id"] for item in verified_list[:limit])

    # The global relation envelope should describe visible context, not entries
    # omitted by the independent category limits. Keep every link for a shown
    # item, including labelled second hops and flows_to-carried contracts.
    selected_relations = {
        rid for name in lists for item in context[name]
        for rid in link_relation_ids[name].get(item["claim_id"], ())
    }
    selected_relations.update(rid for item in verified_list[:limit]
                              for rid in verified_rel_ids.get(item["claim_id"], ()))
    selected_relations.update(
        rel["id"] for rel in edges
        if rel["id"] in structural_relation_ids
        and rel["subject"] in returned and rel["object"] in returned
    )

    # A rule's own test can fill the verification category for every file the rule
    # applies to. That says nothing about tests of the owning component, so say so.
    if owners and verification and not any(
        rel["predicate"] == "tested_by" and rel["subject"] in owners
        and claims.get(rel["object"], {}).get("kind") == "verification" for rel in edges
    ):
        gaps.append({"category": "owner_verification", "status": "NOT_ASSESSED",
                     "note": "Every verification record above is linked from an applicable rule. "
                             "No verification record is linked from an owning component, so tests "
                             "of the owner itself are NOT ASSESSED here."})
    # Records that reach the file without a link the categories follow stay outside them:
    # listing must not turn a capability relation or a citation into established
    # applicability. The returned claim and relation IDs below stay those of the context
    # categories; the section carries its own IDs for the caller to append.
    candidates = relevance_candidates(
        claims, edges, path=path, owners=owners,
        excluded=owners | layer_ids | rule_ids | {cid for group in buckets.values() for cid in group},
        limit=limit,
    )
    _annotate_assessment_supersession(
        candidates["items"], superseded_by=superseded_by, cyclic=cyclic
    )
    context["relevance_candidates"] = candidates
    _disclose_relevance_candidates(context, candidates, limit=limit)
    return context, sorted(returned), sorted(selected_relations)


def term(claims: Mapping[str, dict], relations: Iterable[dict], *, name: str, limit: int) -> dict:
    """Definition, synonyms and confusable neighbours of a domain term."""
    needle = name.strip().lower()
    matches = [
        cid for cid, claim in sorted(claims.items())
        if claim["kind"] in {"domain_concept", "lifecycle_state", "invariant", "constraint"}
        and (cid.split(":", 1)[-1].lower() == needle or needle in claim["statement"].lower())
    ]
    rel_list = list(relations)
    synonyms = sorted({rel["subject"] if rel["object"] in matches else rel["object"]
                       for rel in rel_list if rel["predicate"] == "synonym_of"
                       and (rel["subject"] in matches or rel["object"] in matches)})
    distinct = sorted({rel["subject"] if rel["object"] in matches else rel["object"]
                       for rel in rel_list if rel["predicate"] == "distinct_from"
                       and (rel["subject"] in matches or rel["object"] in matches)})
    return {
        "term": name,
        "match_quality": "exact_id" if any(cid.split(":", 1)[-1].lower() == needle for cid in matches) else "statement_substring",
        "multiple_matches": len(matches) > 1,
        "matched_claims": matches[:limit],
        "synonyms": synonyms[:limit],
        "distinct_from": distinct[:limit],
        "coverage_status": "COVERED" if matches else "NOT_ASSESSED",
        "note": None if matches else "NOT ASSESSED: no reviewed definition matches this term.",
        "truncated": any(len(items) > limit for items in (matches, synonyms, distinct)),
    }


def required_capability_route_operands(
    claims: Mapping[str, dict], relations: Iterable[dict], *,
    opportunity_ids: Iterable[str],
) -> dict[str, list[tuple[dict, tuple[dict, ...]]]]:
    """Collect explicit requirement and component edges before display limits.

    Consumers choose their own source scope and presentation. This projection
    establishes neither necessity nor actual implementation.
    """
    requested = set(opportunity_ids)
    requirements: dict[str, list[dict]] = {identifier: [] for identifier in requested}
    implementations: dict[str, list[dict]] = {}
    for edge in relations:
        subject, obj = edge["subject"], edge["object"]
        if (edge["predicate"] == "requires_capability" and subject in requested
                and claims.get(obj, {}).get("kind") == "capability"):
            requirements[subject].append(edge)
        elif (edge["predicate"] == "implemented_by"
              and claims.get(subject, {}).get("kind") == "capability"
              and claims.get(obj, {}).get("kind") == "component"):
            implementations.setdefault(subject, []).append(edge)
    by_capability = {
        identifier: tuple(sorted(rows, key=lambda r: (r["object"], r["id"])))
        for identifier, rows in implementations.items()
    }
    return {
        identifier: [
            (edge, by_capability.get(edge["object"], ()))
            for edge in sorted(requirements[identifier], key=lambda r: (r["object"], r["id"]))
        ]
        for identifier in sorted(requested)
    }


def possibility_ecology(
    claims: Mapping[str, dict], relations: Iterable[dict], *, subject: str, limit: int = 25,
) -> tuple[dict, list[str], list[str]]:
    """Project one goal, possibility, capability or source condition's authored candidate ecology.

    For a goal, direct candidates remain flat and one explicit specialized-goal
    ``serves_goal`` hop is surfaced separately as descendant candidates. This is
    a deliberately narrow prospective-reasoning projection over the existing
    reviewed records. It reads only authored dimensions, disposition history and
    explicit relations; it does not infer a relationship, shared premise,
    feasibility, priority, implementation or selection. Missing dimensions and
    relations remain NOT_ASSESSED.
    """
    if subject not in claims:
        raise ValueError(f"possibility-ecology subject is not an indexed claim: {subject}")
    focus = claims[subject]
    focus_kind = focus.get("kind")
    condition_focus = focus_kind in POSSIBILITY_SOURCE_CONDITION_KINDS
    if focus_kind not in {"goal", "opportunity", "capability"} and not condition_focus:
        raise ValueError("possibility-ecology subject must be a goal, opportunity or capability claim, or a source condition")
    edges = tuple(relations)

    def candidate_record(claim: dict) -> dict:
        attrs = claim.get("attributes", {})
        raw_dimensions = attrs.get("dimensions")
        dimensions: dict[str, dict] = {}
        if isinstance(raw_dimensions, dict):
            for name, value in raw_dimensions.items():
                if not isinstance(value, dict):
                    continue
                item = {"value": value.get("value"), "basis": value.get("basis")}
                if value.get("establishment"):
                    item["establishment"] = value["establishment"]
                history = value.get("history")
                if isinstance(history, list) and history:
                    item["history"] = history[-2:]
                dimensions[str(name)] = item
        realization = dimensions.get("realization") or {
            "value": "NOT_ASSESSED",
            "basis": "No authored realization dimension was recorded.",
        }
        disposition = attrs.get("disposition_history")
        return {
            "claim_id": claim["id"], "kind": claim["kind"], "statement": claim["statement"],
            "epistemic_status": claim["epistemic_status"],
            "authority_kind": claim["authority_kind"],
            "authority_ref": claim["authority_ref"],
            "source_ref": claim["source_ref"],
            "evidence_refs": list(claim["evidence_refs"]),
            "dimensions": dimensions,
            "realization": realization,
            "value_hypothesis": attrs.get("value_hypothesis"),
            "revisit_when": attrs.get("revisit_when"),
            "assessed_ref": attrs.get("assessed_ref"),
            "disposition_history": (
                disposition[-3:] if isinstance(disposition, list) else []
            ),
        }

    def goal_link(relation: dict) -> dict:
        goal = claims[relation["object"]]
        return {
            "goal_claim_id": goal["id"], "goal_statement": goal["statement"],
            "relation_id": relation["id"],
            "relation_epistemic_status": relation["epistemic_status"],
            "relation_evidence_refs": list(relation["evidence_refs"]),
        }

    def relationships(candidate_id: str) -> tuple[list[dict], int]:
        items: list[dict] = []
        for relation in edges:
            predicate = relation["predicate"]
            if predicate == "candidate_opportunity_for" or predicate not in {
                "derived_from", "requires_capability", "contradicts", "relates_to",
                "distinct_from", "references",
            }:
                continue
            if candidate_id not in (relation["subject"], relation["object"]):
                continue
            outgoing = relation["subject"] == candidate_id
            other_id = relation["object"] if outgoing else relation["subject"]
            other = claims.get(other_id)
            if other is None:
                continue
            attributes = relation.get("attributes", {})
            conceptual = attributes.get("conceptual_relation") if isinstance(attributes, dict) else None
            if predicate == "references" and not (
                conceptual
                or other["kind"] in {"opportunity", "hypothesis", "alternative", "decision", "capability"}
            ):
                continue
            item = {
                "relation_id": relation["id"], "predicate": predicate,
                "direction": "outgoing" if outgoing else "incoming",
                "other_claim_id": other_id, "other_kind": other["kind"],
                "other_statement": other["statement"],
                "relation_epistemic_status": relation["epistemic_status"],
                "relation_evidence_refs": list(relation["evidence_refs"]),
                "other_epistemic_status": other["epistemic_status"],
                "other_authority_kind": other["authority_kind"],
            }
            if conceptual:
                item["conceptual_relation"] = conceptual
            item["establishment"] = attributes.get("establishment", "authored")
            items.append(item)
        return items[:8], len(items)

    candidate_edges = []
    capability_links: dict[str, dict[str, list[dict]]] = {}
    condition_links: dict[str, dict[str, list[dict]]] = {}
    if focus_kind == "goal":
        candidate_edges = sorted(
            (r for r in edges
             if r["predicate"] == "candidate_opportunity_for"
             and r["object"] == subject
             and r["subject"] in claims
             and claims[r["subject"]]["kind"] == "opportunity"),
            key=lambda r: (r["subject"], r["id"]),
        )
        candidate_ids = [r["subject"] for r in candidate_edges][:limit]
    elif focus_kind == "capability":
        # Invert only explicitly authored opportunity-to-capability edges.
        # Deduplicate candidate identities, not independent role witnesses.
        for relation in sorted(edges, key=lambda row: row["id"]):
            if (relation["predicate"] in {"derived_from", "requires_capability"}
                    and relation["object"] == subject
                    and relation["subject"] in claims
                    and claims[relation["subject"]]["kind"] == "opportunity"):
                links = capability_links.setdefault(relation["subject"], {
                    "derived_from": [], "requires_capability": [],
                })
                links[relation["predicate"]].append(relation)
        candidate_ids = sorted(capability_links)[:limit]
    elif condition_focus:
        # Preserve explicit opportunity-to-condition origin and assumption roles.
        for relation in sorted(edges, key=lambda row: row["id"]):
            if (relation["object"] != subject
                    or relation["subject"] not in claims
                    or claims[relation["subject"]]["kind"] != "opportunity"):
                continue
            attributes = relation.get("attributes", {})
            conceptual = attributes.get("conceptual_relation") if isinstance(attributes, dict) else None
            if relation["predicate"] == "derived_from":
                role = "origin"
            elif relation["predicate"] == "references" and conceptual == "assumes":
                role = "assumption"
            else:
                continue
            links = condition_links.setdefault(relation["subject"], {
                "origin": [], "assumption": [],
            })
            links[role].append(relation)
        candidate_ids = sorted(condition_links)[:limit]
    else:
        candidate_ids = [subject]
    candidate_total = (len(candidate_edges) if focus_kind == "goal" else
                       len(capability_links) if focus_kind == "capability" else
                       len(condition_links) if condition_focus else 1)
    candidate_omitted = candidate_total - len(candidate_ids)

    candidates = []
    relationship_total = 0
    relationship_omitted = 0
    selected_claims: list[str] = [subject]
    selected_relations: list[str] = []
    capability_relation_omitted = 0
    condition_relation_omitted = 0
    for cid in candidate_ids:
        item = candidate_record(claims[cid])
        links = [
            goal_link(r) for r in edges
            if r["predicate"] == "candidate_opportunity_for" and r["subject"] == cid
            and r["object"] in claims and claims[r["object"]]["kind"] == "goal"
        ][:8]
        related, total = relationships(cid)
        relationship_total += total
        relationship_omitted += max(0, total - len(related))
        item["goal_links"] = links
        item["relationships"] = related
        item["relationship_total"] = total
        item["relationship_omitted"] = max(0, total - len(related))
        item["relationships_not_assessed"] = total == 0
        item["candidate_scope"] = "direct"
        if focus_kind == "capability":
            role_links = capability_links[cid]
            role_context = {}
            for predicate, role in (("derived_from", "origin"),
                                    ("requires_capability", "prerequisite")):
                role_edges = role_links[predicate]
                visible = role_edges[:8]
                omitted = len(role_edges) - len(visible)
                capability_relation_omitted += omitted
                role_context[role + "_relations"] = visible
                role_context[role + "_relation_total"] = len(role_edges)
                role_context[role + "_relation_omitted"] = omitted
                selected_relations.extend(row["id"] for row in visible)
            item["capability_links"] = role_context
            item["candidate_scope"] = "capability_linked"
        elif condition_focus:
            role_context = {}
            for role, role_edges in condition_links[cid].items():
                visible = role_edges[:8]
                omitted = len(role_edges) - len(visible)
                condition_relation_omitted += omitted
                role_context[role + "_relations"] = visible
                role_context[role + "_relation_total"] = len(role_edges)
                role_context[role + "_relation_omitted"] = omitted
                selected_relations.extend(row["id"] for row in visible)
            item["condition_links"] = role_context
            item["candidate_scope"] = "condition_linked"
            item["synthesis_basis"] = claims[cid].get("attributes", {}).get("synthesis_basis")
        candidates.append(item)
        selected_claims.append(cid)
        selected_claims.extend(link["goal_claim_id"] for link in links)
        selected_claims.extend(rel["other_claim_id"] for rel in related)
        selected_relations.extend(link["relation_id"] for link in links)
        selected_relations.extend(rel["relation_id"] for rel in related)
    if focus_kind == "goal":
        selected_relations.extend(r["id"] for r in candidate_edges)

    descendant_candidates: list[dict] = []
    descendant_total = 0
    if focus_kind == "goal":
        direct_ids = {r["subject"] for r in candidate_edges}
        via_by_candidate: dict[str, dict] = {}
        for via in sorted(
            (
                r for r in edges
                if r["predicate"] == "serves_goal" and r["object"] == subject
                and r["subject"] in claims and claims[r["subject"]]["kind"] == "goal"
            ),
            key=lambda r: (r["subject"], r["id"]),
        ):
            for candidate_edge in sorted(
                (
                    r for r in edges
                    if r["predicate"] == "candidate_opportunity_for"
                    and r["object"] == via["subject"] and r["subject"] in claims
                    and claims[r["subject"]]["kind"] == "opportunity"
                ),
                key=lambda r: (r["subject"], r["id"]),
            ):
                cid = candidate_edge["subject"]
                if cid in direct_ids:
                    continue
                entry = via_by_candidate.setdefault(cid, {
                    "candidate_edge": candidate_edge,
                    "via": [],
                })
                entry["via"].append(via)
        descendant_total = len(via_by_candidate)
        for cid, entry in sorted(via_by_candidate.items()):
            item = candidate_record(claims[cid])
            links = [
                goal_link(r) for r in edges
                if r["predicate"] == "candidate_opportunity_for" and r["subject"] == cid
                and r["object"] in claims and claims[r["object"]]["kind"] == "goal"
            ][:8]
            related, total = relationships(cid)
            item["goal_links"] = links
            item["relationships"] = related
            item["relationship_total"] = total
            item["relationship_omitted"] = max(0, total - len(related))
            item["relationships_not_assessed"] = total == 0
            item["candidate_scope"] = "descendant_goal"
            item["via_goals"] = [
                {
                    "goal_claim_id": via["subject"],
                    "goal_statement": claims[via["subject"]]["statement"],
                    "goal_epistemic_status": claims[via["subject"]]["epistemic_status"],
                    "goal_source_ref": claims[via["subject"]]["source_ref"],
                    "goal_evidence_refs": list(claims[via["subject"]]["evidence_refs"]),
                    "serves_goal_relation_id": via["id"],
                    "serves_goal_relation_epistemic_status": via["epistemic_status"],
                    "serves_goal_relation_evidence_refs": list(via["evidence_refs"]),
                }
                for via in entry["via"]
            ]
            item["intermediate_goal_hops"] = 1
            descendant_candidates.append(item)
            selected_claims.append(cid)
            selected_claims.extend(link["goal_claim_id"] for link in links)
            selected_claims.extend(rel["other_claim_id"] for rel in related)
            selected_claims.extend(via["subject"] for via in entry["via"])
            selected_relations.extend(link["relation_id"] for link in links)
            selected_relations.extend(rel["relation_id"] for rel in related)
            selected_relations.extend(via["id"] for via in entry["via"])
            selected_relations.append(entry["candidate_edge"]["id"])
    descendant_visible = descendant_candidates[:limit]
    descendant_omitted = max(0, descendant_total - len(descendant_visible))
    value_feedback, feedback_claims, feedback_relations = possibility_value_feedback(
        claims, edges,
        possibility_ids=(item["claim_id"] for item in [*candidates, *descendant_visible]),
    )
    selected_claims.extend(feedback_claims)
    selected_relations.extend(feedback_relations)

    shared: dict[str, dict] = {}
    for item in [*candidates, *descendant_visible]:
        for relation in item["relationships"]:
            other_id = relation["other_claim_id"]
            entry = shared.setdefault(other_id, {
                "other_claim_id": other_id,
                "other_kind": relation["other_kind"],
                "other_statement": relation["other_statement"],
                "other_epistemic_status": relation["other_epistemic_status"],
                "other_authority_kind": relation["other_authority_kind"],
                "candidates": [],
                "evidence_refs": [],
            })
            entry["candidates"].append({
                "claim_id": item["claim_id"],
                "candidate_scope": item.get("candidate_scope", "direct"),
                "predicate": relation["predicate"],
                "direction": relation["direction"],
                "relation_id": relation["relation_id"],
                "conceptual_relation": relation.get("conceptual_relation"),
                "relation_evidence_refs": relation["relation_evidence_refs"],
            })
            entry["evidence_refs"] = sorted(
                set(entry["evidence_refs"]) | set(relation["relation_evidence_refs"])
            )
    shared_links = [
        entry for entry in shared.values()
        if len({link["claim_id"] for link in entry["candidates"]}) >= 2
    ]
    shared_links.sort(
        key=lambda entry: (
            -len({link["claim_id"] for link in entry["candidates"]}),
            entry["other_claim_id"],
        )
    )
    shared_total = len(shared_links)
    shared_visible = shared_links[:10]

    # A selected opportunity can name the capabilities it requires. Surface
    # those explicit edges with each capability's explicitly implemented_by
    # components, so a construction bridge does not have to cross-reference
    # a separate product outline and lose required links to the relationship
    # bound. This remains a documentary one-hop projection, not an
    # implementation or readiness verdict.
    required_capability_routes: list[dict] = []
    required_capability_total = 0
    required_capability_omitted = 0
    if focus_kind == "opportunity":
        operands = required_capability_route_operands(
            claims, edges, opportunity_ids=(subject,),
        )[subject]
        required_capability_total = len(operands)
        visible_requires = operands[:8]
        required_capability_omitted = max(
            0, required_capability_total - len(visible_requires)
        )
        for requires, implementations in visible_requires:
            capability = claims[requires["object"]]
            visible_implementations = implementations[:4]
            implementation_components: list[dict] = []
            for implementation in visible_implementations:
                component = claims[implementation["object"]]
                implementation_components.append({
                    "component_claim_id": component["id"],
                    "component_statement": component["statement"],
                    "component_epistemic_status": component["epistemic_status"],
                    "component_authority_kind": component["authority_kind"],
                    "component_authority_ref": component["authority_ref"],
                    "component_source_ref": component["source_ref"],
                    "component_evidence_refs": list(component["evidence_refs"]),
                    "component_owned_paths": list(
                        component.get("attributes", {}).get("owned_paths", [])
                    ),
                    "component_claim_ceiling": component.get(
                        "attributes", {}
                    ).get("claim_ceiling"),
                    "component_scope": component.get("attributes", {}).get("scope"),
                    "implemented_by_relation_id": implementation["id"],
                    "implemented_by_relation_epistemic_status": implementation["epistemic_status"],
                    "implemented_by_relation_evidence_refs": list(implementation["evidence_refs"]),
                    "implementation_verified": False,
                })
                selected_claims.append(component["id"])
                selected_relations.append(implementation["id"])
            required_capability_routes.append({
                "capability_claim_id": capability["id"],
                "capability_statement": capability["statement"],
                "capability_epistemic_status": capability["epistemic_status"],
                "capability_authority_kind": capability["authority_kind"],
                "capability_authority_ref": capability["authority_ref"],
                "capability_source_ref": capability["source_ref"],
                "capability_evidence_refs": list(capability["evidence_refs"]),
                "capability_claim_ceiling": capability.get(
                    "attributes", {}
                ).get("claim_ceiling"),
                "capability_scope": capability.get("attributes", {}).get("scope"),
                "requires_capability_relation_id": requires["id"],
                "requires_capability_relation_epistemic_status": requires["epistemic_status"],
                "requires_capability_relation_evidence_refs": list(requires["evidence_refs"]),
                "implementation_components": implementation_components,
                "implementation_component_total": len(implementations),
                "implementation_component_omitted": max(
                    0, len(implementations) - len(visible_implementations)
                ),
                "implementation_link_not_assessed": not implementations,
            })
            selected_claims.append(capability["id"])
            selected_relations.append(requires["id"])

    payload = {
        "focus_kind": focus_kind,
        "focus": candidate_record(focus) if focus_kind == "opportunity" else {
            "claim_id": focus["id"], "kind": focus["kind"], "statement": focus["statement"],
            "epistemic_status": focus["epistemic_status"],
            "authority_kind": focus["authority_kind"],
            "authority_ref": focus["authority_ref"],
            "source_ref": focus["source_ref"],
            "evidence_refs": list(focus["evidence_refs"]),
        },
        "candidates": candidates,
        "candidate_total": candidate_total,
        "candidate_omitted": candidate_omitted,
        "candidate_link_not_assessed": candidate_total == 0,
        "descendant_goal_candidates": descendant_visible,
        "descendant_candidate_total": descendant_total,
        "descendant_candidate_omitted": descendant_omitted,
        "descendant_candidate_link_not_assessed": descendant_total == 0,
        "family_candidate_total": candidate_total + descendant_total,
        "family_candidate_link_not_assessed": candidate_total + descendant_total == 0,
        "shared_links": shared_visible,
        "shared_link_total": shared_total,
        "shared_link_omitted": max(0, shared_total - len(shared_visible)),
        "relationship_total": relationship_total,
        "relationship_omitted": relationship_omitted,
        "value_feedback": value_feedback,
        "coverage_complete": False,
        "truncated": bool(candidate_omitted or descendant_omitted or relationship_omitted
                          or shared_total > len(shared_visible)
                          or required_capability_omitted or value_feedback["truncated"]
                          or any(route["implementation_component_omitted"]
                                 for route in required_capability_routes)),
        "explicit_limits": [
            "Projects only authored possibility dimensions, disposition history and explicit "
            "relations; it does not infer relationships, shared premises, feasibility, "
            "priority, implementation, recommendation or selection.",
            "Hypothetical claims remain hypothetical. Missing dimensions, realization states "
            "and relations are NOT_ASSESSED, not evidence that none exist.",
            "candidate_opportunity_for links are documentary; they do not establish goal "
            "service, product value or authority to build.",
            "descendant_goal_candidates include exactly one explicitly declared serves_goal "
            "link from a specialized goal to the focus goal. Direct candidates are not "
            "repeated; via_goals preserves the authored path. No arbitrary transitive "
            "closure, inferred hierarchy, ranking or selection occurs.",
            "shared_links group claims that two or more visible direct or descendant "
            "candidates explicitly relate to. The grouping does not establish a shared "
            "premise, complement, conflict, dependency, feasibility or priority; candidates "
            "omitted by either candidate limit are not counted.",
            "The view follows one explicit relationship hop from each candidate; inspect "
            "original sources or explain/knowledge-view-export for deeper traversal.",
            "required_capability_routes (opportunity focus only) follow explicit "
            "requires_capability edges from the focused opportunity and explicit "
            "implemented_by edges from each named capability to components. They do not "
            "inspect code, establish a working consumer, sufficiency, applicability, "
            "priority or readiness, and a missing route is NOT ASSESSED.",
        ],
    }
    if focus_kind == "capability":
        origin_count = sum(bool(links["derived_from"]) for links in capability_links.values())
        prerequisite_count = sum(bool(links["requires_capability"]) for links in capability_links.values())
        payload["capability_origin_context"] = {
            "origin_candidate_total": origin_count,
            "prerequisite_candidate_total": prerequisite_count,
            "both_roles_candidate_total": origin_count + prerequisite_count - candidate_total,
            "distinct_candidate_total": candidate_total,
            "visible_candidate_total": len(candidates),
            "candidate_omitted": candidate_omitted,
            "origin_relation_total": sum(len(links["derived_from"]) for links in capability_links.values()),
            "prerequisite_relation_total": sum(len(links["requires_capability"]) for links in capability_links.values()),
            "visible_candidate_relations_omitted": capability_relation_omitted,
            "implementation_verified": False,
            "action_authorized": False,
        }
        payload["truncated"] = bool(payload["truncated"] or capability_relation_omitted)
        payload["explicit_limits"].append(
            "Capability focus includes only explicit incoming opportunity derived_from and "
            "requires_capability edges, deduplicated by candidate. Counts cover the matching "
            "indexed edges before candidate bounds; per-candidate role witnesses are independently "
            "bounded to eight. An origin is not a prerequisite, neither establishes necessity "
            "or implementation, and the two authored roles may coexist. No inferred emergence, "
            "goal membership, other relation traversal or absent-candidate inference."
        )
    if condition_focus:
        origin_count = sum(bool(links["origin"]) for links in condition_links.values())
        assumption_count = sum(bool(links["assumption"]) for links in condition_links.values())
        payload["condition_origin_context"] = {
            "origin_candidate_total": origin_count,
            "assumption_candidate_total": assumption_count,
            "both_roles_candidate_total": origin_count + assumption_count - candidate_total,
            "distinct_candidate_total": candidate_total,
            "visible_candidate_total": len(candidates),
            "candidate_omitted": candidate_omitted,
            "origin_relation_total": sum(len(links["origin"]) for links in condition_links.values()),
            "assumption_relation_total": sum(len(links["assumption"]) for links in condition_links.values()),
            "visible_candidate_relations_omitted": condition_relation_omitted,
            "implementation_verified": False,
            "action_authorized": False,
        }
        payload["truncated"] = bool(payload["truncated"] or condition_relation_omitted)
        payload["explicit_limits"].append(
            "Source-condition focus includes only explicit incoming opportunity derived_from "
            "and references with conceptual_relation assumes. Counts cover matching indexed "
            "edges before candidate bounds; role witnesses are independently bounded to eight. "
            "Origin is neither an assumption nor evidence that the candidate avoids dependence; "
            "the two authored roles may coexist. A missing assumption link is NOT ASSESSED, "
            "not proof of independence. Read the original synthesis and its conditions."
        )
    if focus_kind == "opportunity":
        payload.update({
            "required_capability_routes": required_capability_routes,
            "required_capability_total": required_capability_total,
            "required_capability_omitted": required_capability_omitted,
            "required_capability_link_not_assessed": required_capability_total == 0,
        })
    return payload, list(dict.fromkeys(selected_claims)), list(dict.fromkeys(selected_relations))


def product_outline(
    claims: Mapping[str, dict], relations: Iterable[dict], *, limit: int,
    include_candidates: bool = False,
    candidate_changed_paths: frozenset[str] | None = None,
    focus_goal: str | None = None,
) -> tuple[dict, list[str], list[str]]:
    """Project explicit reviewed product goals, non-goals and declared links.

    A recorded serves_goal edge is a documentary relationship, not proof of
    implementation, outcome or the adequacy of the modeled product. Missing
    edges and goals remain NOT ASSESSED. Optional candidate links remain
    separate from declared goal service, selection and implementation; indirect
    candidates follow exactly one explicit specialized-goal hop.
    """
    goal_ids = sorted(cid for cid, claim in claims.items() if claim["kind"] == "goal")
    non_goal_ids = sorted(cid for cid, claim in claims.items() if claim["kind"] == "non_goal")
    if focus_goal is not None and focus_goal not in goal_ids:
        raise ValueError("product-outline subject must name an exact reviewed goal; NOT ASSESSED")
    visible_goals = [focus_goal] if focus_goal is not None else goal_ids[:limit]
    visible_non_goals = [] if focus_goal is not None else non_goal_ids[:limit]
    goal_set = set(goal_ids)
    visible_goal_set = set(visible_goals)

    if candidate_changed_paths is not None and not include_candidates:
        raise ValueError("candidate changed paths require include_candidates")
    edges = tuple(relations)
    serving = sorted(
        (r for r in edges if r["predicate"] == "serves_goal"
         and r["object"] in goal_set and r["subject"] in claims),
        key=lambda r: (r["object"], r["subject"], r["id"]),
    )
    constrained = sorted(
        (r for r in edges if r["predicate"] == "constrained_by"
         and r["subject"] in goal_set and r["object"] in claims
         and claims[r["object"]]["kind"] in {"constraint", "invariant"}),
        key=lambda r: (r["subject"], r["object"], r["id"]),
    )
    # This is a documentary path, not a code-inspection or implementation verdict:
    # goal <- serves_goal - capability - implemented_by -> component.
    implementation_edges = sorted(
        (r for r in edges if r["predicate"] == "implemented_by"
         and r["subject"] in claims and claims[r["subject"]]["kind"] == "capability"
         and r["object"] in claims and claims[r["object"]]["kind"] == "component"),
        key=lambda r: (r["subject"], r["object"], r["id"]),
    )
    implementations_by_capability: dict[str, list[dict]] = {}
    for relation in implementation_edges:
        implementations_by_capability.setdefault(relation["subject"], []).append(relation)
    implementation_routes = [
        (serve, implementation)
        for serve in serving if claims[serve["subject"]]["kind"] == "capability"
        for implementation in implementations_by_capability.get(serve["subject"], ())
    ]
    visible_routes = [
        route for route in implementation_routes
        if route[0]["object"] in visible_goal_set
    ][:limit]
    # A specialized goal can serve a broader goal. Follow exactly one such
    # authored link, then the same direct capability-to-component route.
    routes_by_goal: dict[str, list[tuple[dict, dict]]] = {}
    for serve, implementation in implementation_routes:
        routes_by_goal.setdefault(serve["object"], []).append((serve, implementation))
    indirect_routes = [
        (higher_goal_service, serve, implementation)
        for higher_goal_service in serving
        if claims[higher_goal_service["subject"]]["kind"] == "goal"
        for serve, implementation in routes_by_goal.get(higher_goal_service["subject"], ())
    ]
    visible_indirect_routes = [
        route for route in indirect_routes
        if route[0]["object"] in visible_goal_set
    ][:limit]
    candidates = sorted(
        (r for r in edges if r["predicate"] == "candidate_opportunity_for"
         and r["object"] in goal_set and r["subject"] in claims
         and claims[r["subject"]]["kind"] == "opportunity"),
        key=lambda r: (r["object"], r["subject"], r["id"]),
    ) if include_candidates else []
    candidate_visible = [r for r in candidates if r["object"] in visible_goal_set][:limit]
    indirect_candidates_by_goal: dict[str, dict[str, dict]] = {}
    if include_candidates:
        serving_goals_by_higher: dict[str, list[dict]] = {}
        for relation in serving:
            if claims[relation["subject"]]["kind"] == "goal":
                serving_goals_by_higher.setdefault(relation["object"], []).append(relation)
        candidates_by_goal: dict[str, list[dict]] = {}
        for relation in candidates:
            candidates_by_goal.setdefault(relation["object"], []).append(relation)
        for higher_goal in goal_ids:
            direct_ids = {r["subject"] for r in candidates_by_goal.get(higher_goal, [])}
            by_candidate: dict[str, dict] = {}
            for via in serving_goals_by_higher.get(higher_goal, []):
                for candidate_edge in candidates_by_goal.get(via["subject"], []):
                    candidate_id = candidate_edge["subject"]
                    if candidate_id in direct_ids:
                        continue
                    entry = by_candidate.setdefault(candidate_id, {
                        "candidate_edge": candidate_edge,
                        "via": [],
                    })
                    entry["via"].append(via)
            indirect_candidates_by_goal[higher_goal] = by_candidate
    # Goal-to-goal service is the goal hierarchy; capability service is implementation
    # evidence. Under one shared bound the hierarchy is shown first, so an alphabetically
    # late goal does not lose its purpose link to capability edges. Omitted counts still apply.
    served_visible = [
        r for r in sorted(serving, key=lambda r: claims[r["subject"]]["kind"] != "goal")
        if r["object"] in visible_goal_set
    ][:limit]
    constrained_visible = [r for r in constrained if r["subject"] in visible_goal_set][:limit]

    def record(cid: str) -> dict:
        claim = claims[cid]
        return {
            "claim_id": cid, "kind": claim["kind"], "statement": claim["statement"],
            "epistemic_status": claim["epistemic_status"],
            "authority_kind": claim["authority_kind"], "source_ref": claim["source_ref"],
        }

    def link(r: dict, other: str) -> dict:
        claim = claims[other]
        return {
            "claim_id": other, "kind": claim["kind"], "relation_id": r["id"],
            "relation_epistemic_status": r["epistemic_status"],
        }

    def implementation_route(serve: dict, implementation: dict) -> dict:
        capability = claims[serve["subject"]]
        component = claims[implementation["object"]]
        return {
            "capability_claim_id": serve["subject"],
            "capability_statement": capability["statement"],
            "capability_epistemic_status": capability["epistemic_status"],
            "capability_source_ref": capability["source_ref"],
            "capability_evidence_refs": list(capability["evidence_refs"]),
            "serves_goal_relation_id": serve["id"],
            "serves_goal_relation_epistemic_status": serve["epistemic_status"],
            "serves_goal_relation_evidence_refs": list(serve["evidence_refs"]),
            "component_claim_id": implementation["object"],
            "component_statement": component["statement"],
            "component_epistemic_status": component["epistemic_status"],
            "component_authority_kind": component["authority_kind"],
            "component_authority_ref": component["authority_ref"],
            "component_source_ref": component["source_ref"],
            "component_evidence_refs": list(component["evidence_refs"]),
            "component_owned_paths": list(component.get("attributes", {}).get("owned_paths", [])),
            "implemented_by_relation_id": implementation["id"],
            "implemented_by_relation_epistemic_status": implementation["epistemic_status"],
            "implemented_by_relation_evidence_refs": list(implementation["evidence_refs"]),
            "implementation_verified": False,
        }

    def indirect_implementation_route(
        higher_goal_service: dict, serve: dict, implementation: dict,
    ) -> dict:
        specialized_goal = claims[higher_goal_service["subject"]]
        return {
            **implementation_route(serve, implementation),
            "via_goal_claim_id": higher_goal_service["subject"],
            "via_goal_statement": specialized_goal["statement"],
            "via_goal_epistemic_status": specialized_goal["epistemic_status"],
            "via_goal_source_ref": specialized_goal["source_ref"],
            "via_goal_evidence_refs": list(specialized_goal["evidence_refs"]),
            "via_goal_serves_goal_relation_id": higher_goal_service["id"],
            "via_goal_serves_goal_relation_epistemic_status": higher_goal_service["epistemic_status"],
            "via_goal_serves_goal_relation_evidence_refs": list(higher_goal_service["evidence_refs"]),
            "intermediate_goal_hops": 1,
        }

    def candidate_link(r: dict) -> dict:
        claim = claims[r["subject"]]
        item = {
            **link(r, r["subject"]),
            "claim_epistemic_status": claim["epistemic_status"],
            "authority_kind": claim["authority_kind"],
            "authority_ref": claim["authority_ref"],
            "source_ref": claim["source_ref"],
            "statement": claim["statement"],
            "claim_evidence_refs": list(claim["evidence_refs"]),
            "relation_evidence_refs": list(r["evidence_refs"]),
        }
        if candidate_changed_paths is not None:
            fingerprint_paths: set[str] = set()
            missing_fingerprints = 0
            record_containers: set[str] = set()
            for record in (claim, r):
                hashes = record.get("attributes", {}).get("source_sha256")
                if isinstance(hashes, dict) and hashes:
                    fingerprint_paths.update(hashes)
                else:
                    missing_fingerprints += 1
                source_ref = record.get("source_ref", "")
                if isinstance(source_ref, str) and source_ref.startswith("file:"):
                    record_containers.add(source_ref[5:].split(":line:", 1)[0])
            matched = sorted(fingerprint_paths & candidate_changed_paths)
            item["committed_change_reinspection"] = {
                "changed_cited_paths": matched,
                "changed_record_containers": sorted(set(matched) & record_containers),
                "changed_supporting_paths": sorted(set(matched) - record_containers),
                "unfingerprinted_record_count": missing_fingerprints,
                "reinspection_candidate": bool(matched),
                "semantic_change_established": False,
            }
        return item

    def indirect_candidate_link(entry: dict) -> dict:
        primary = entry["via"][0]
        specialized_goal = claims[primary["subject"]]
        item = candidate_link(entry["candidate_edge"])
        item.update({
            "via_goal_claim_id": specialized_goal["id"],
            "via_goal_statement": specialized_goal["statement"],
            "via_goal_epistemic_status": specialized_goal["epistemic_status"],
            "via_goal_source_ref": specialized_goal["source_ref"],
            "via_goal_evidence_refs": list(specialized_goal["evidence_refs"]),
            "via_goal_serves_goal_relation_id": primary["id"],
            "via_goal_serves_goal_relation_epistemic_status": primary["epistemic_status"],
            "via_goal_serves_goal_relation_evidence_refs": list(primary["evidence_refs"]),
            "via_goal_claim_ids": sorted({via["subject"] for via in entry["via"]}),
            "via_goal_relations": [
                {"goal_claim_id": via["subject"], "relation_id": via["id"]}
                for via in entry["via"]
            ],
            "intermediate_goal_hops": 1,
        })
        return item

    # Assessed standing: observation claims that reference a goal. These are attributed
    # observations of a standing, not verdicts that the goal is achieved; a goal with none
    # is NOT ASSESSED, never unsupported.
    standing_edges = sorted(
        (r for r in edges if r["predicate"] == "references"
         and r["object"] in goal_set and r["subject"] in claims
         and claims[r["subject"]]["kind"] == "observation"),
        key=lambda r: (r["object"], r["subject"], r["id"]),
    )

    def standing_link(r: dict) -> dict:
        observation = claims[r["subject"]]
        observation_attributes = observation.get("attributes") or {}
        relation_attributes = r.get("attributes") or {}
        return {
            "claim_id": observation["id"], "statement": observation["statement"],
            "epistemic_status": observation["epistemic_status"],
            "claim_ceiling": observation_attributes.get("claim_ceiling"),
            "assessed_at_revision": observation_attributes.get("assessed_at_revision"),
            "authority_kind": observation.get("authority_kind"),
            "authority_ref": observation.get("authority_ref"),
            "source_ref": observation.get("source_ref"),
            "claim_evidence_refs": list(observation.get("evidence_refs", [])),
            "recorded_conditions": {
                key: observation_attributes[key] for key in RECORDED_CONDITION_KEYS
                if key in observation_attributes
            },
            "relation_id": r["id"], "relation_epistemic_status": r["epistemic_status"],
            "relation_source_ref": r.get("source_ref"),
            "relation_evidence_refs": list(r.get("evidence_refs", [])),
            "relation_establishment": relation_attributes.get("establishment"),
            "conceptual_relation": relation_attributes.get("conceptual_relation"),
        }

    goals = []
    for cid in visible_goals:
        linked = [link(r, r["subject"]) for r in served_visible if r["object"] == cid]
        bounds = [link(r, r["object"]) for r in constrained_visible if r["subject"] == cid]
        total_linked = sum(r["object"] == cid for r in serving)
        total_bounds = sum(r["subject"] == cid for r in constrained)
        shown_routes = [
            implementation_route(serve, implementation)
            for serve, implementation in visible_routes if serve["object"] == cid
        ]
        route_total = sum(serve["object"] == cid for serve, _ in implementation_routes)
        shown_indirect_routes = [
            indirect_implementation_route(higher_goal_service, serve, implementation)
            for higher_goal_service, serve, implementation in visible_indirect_routes
            if higher_goal_service["object"] == cid
        ]
        indirect_route_total = sum(
            higher_goal_service["object"] == cid
            for higher_goal_service, _, _ in indirect_routes
        )
        goal = {
            **record(cid),
            "serving_records": linked, "serving_total": total_linked,
            "serving_omitted": total_linked - len(linked),
            "governing_constraints": bounds, "constraint_total": total_bounds,
            "constraint_omitted": total_bounds - len(bounds),
            "serving_link_not_assessed": total_linked == 0,
            "implementation_routes": shown_routes,
            "implementation_route_total": route_total,
            "implementation_route_omitted": route_total - len(shown_routes),
            "implementation_link_not_assessed": route_total == 0,
            "indirect_implementation_routes": shown_indirect_routes,
            "indirect_implementation_route_total": indirect_route_total,
            "indirect_implementation_route_omitted": indirect_route_total - len(shown_indirect_routes),
            "indirect_implementation_link_not_assessed": indirect_route_total == 0,
        }
        shown_standing = [standing_link(r) for r in standing_edges if r["object"] == cid][:limit]
        standing_total = sum(r["object"] == cid for r in standing_edges)
        goal["assessed_standing"] = shown_standing
        goal["assessed_standing_total"] = standing_total
        goal["assessed_standing_omitted"] = standing_total - len(shown_standing)
        goal["assessed_standing_not_assessed"] = standing_total == 0
        if include_candidates:
            future = [r for r in candidate_visible if r["object"] == cid]
            goal["candidate_opportunities"] = [candidate_link(r) for r in future]
            total_candidates = sum(r["object"] == cid for r in candidates)
            goal["candidate_total"] = total_candidates
            goal["candidate_omitted"] = total_candidates - len(future)
            goal["candidate_link_not_assessed"] = total_candidates == 0
            indirect_entries = sorted(indirect_candidates_by_goal.get(cid, {}).items())
            shown_indirect = [
                indirect_candidate_link(entry) for _, entry in indirect_entries[:limit]
            ]
            goal["indirect_candidate_opportunities"] = shown_indirect
            goal["indirect_candidate_total"] = len(indirect_entries)
            goal["indirect_candidate_omitted"] = max(
                0, len(indirect_entries) - len(shown_indirect)
            )
            goal["indirect_candidate_link_not_assessed"] = not indirect_entries
            goal["family_candidate_total"] = total_candidates + len(indirect_entries)
            goal["family_candidate_link_not_assessed"] = (
                total_candidates + len(indirect_entries) == 0
            )
        goals.append(goal)

    omitted = {
        "goals": len(goal_ids) - len(visible_goals),
        "non_goals": len(non_goal_ids) - len(visible_non_goals),
        "serves_goal_edges": len(serving) - len(served_visible),
        "goal_constraint_edges": len(constrained) - len(constrained_visible),
        "implementation_routes": len(implementation_routes) - len(visible_routes),
        "indirect_implementation_routes": len(indirect_routes) - len(visible_indirect_routes),
        "assessed_standing_edges": len(standing_edges) - sum(
            len(goal["assessed_standing"]) for goal in goals
        ),
    }
    if include_candidates:
        omitted["candidate_opportunity_edges"] = len(candidates) - len(candidate_visible)
        total_indirect = sum(len(entries) for entries in indirect_candidates_by_goal.values())
        visible_indirect = sum(
            len(goal.get("indirect_candidate_opportunities", [])) for goal in goals
        )
        omitted["indirect_candidate_opportunity_edges"] = total_indirect - visible_indirect
    selected_claim_ids = list(dict.fromkeys([
        *visible_goals, *visible_non_goals,
        *(r["subject"] for r in served_visible),
        *(r["object"] for r in constrained_visible),
        *(r["subject"] for r in candidate_visible),
        *(item["claim_id"] for goal in goals for item in goal["assessed_standing"]),
        *(item["claim_id"] for goal in goals
          for item in goal.get("indirect_candidate_opportunities", [])),
        *(via for goal in goals
          for item in goal.get("indirect_candidate_opportunities", [])
          for via in item.get("via_goal_claim_ids", [])),
        *(serve["subject"] for serve, _ in visible_routes),
        *(implementation["object"] for _, implementation in visible_routes),
        *(higher["subject"] for higher, _, _ in visible_indirect_routes),
        *(serve["subject"] for _, serve, _ in visible_indirect_routes),
        *(implementation["object"] for _, _, implementation in visible_indirect_routes),
    ]))
    selected_relation_ids = [
        *(r["id"] for r in served_visible),
        *(r["id"] for r in constrained_visible),
        *(r["id"] for r in candidate_visible),
        *(item["relation_id"] for goal in goals for item in goal["assessed_standing"]),
        *(item["relation_id"] for goal in goals
          for item in goal.get("indirect_candidate_opportunities", [])),
        *(relation["relation_id"] for goal in goals
          for item in goal.get("indirect_candidate_opportunities", [])
          for relation in item.get("via_goal_relations", [])),
        *(serve["id"] for serve, _ in visible_routes),
        *(implementation["id"] for _, implementation in visible_routes),
        *(higher["id"] for higher, _, _ in visible_indirect_routes),
        *(serve["id"] for _, serve, _ in visible_indirect_routes),
        *(implementation["id"] for _, _, implementation in visible_indirect_routes),
    ]
    result = {
        "goals": goals, "non_goals": [record(cid) for cid in visible_non_goals],
        "total_counts": {
            "goals": len(goal_ids), "non_goals": len(non_goal_ids),
            "serves_goal_edges": len(serving), "goal_constraint_edges": len(constrained),
            "implementation_routes": len(implementation_routes),
            "indirect_implementation_routes": len(indirect_routes),
        },
        "omitted_counts": omitted,
        "truncated": any(omitted.values()),
        "coverage_complete": False,
        "explicit_limits": [
            "Default coverage includes reviewed goals/non-goals, direct serves_goal "
            "and goal constrained_by edges, and observation claims that reference a goal "
            "as assessed_standing; optional candidates are separate.",
            "An assessed_standing record is an attributed observation of a goal's standing "
            "at a recorded revision, not a verdict that the goal is achieved; a goal with none "
            "is NOT ASSESSED.",
            "Standing rows retain authored source and evidence locators and recorded "
            "conditions even when their full records are omitted from the flat envelope. "
            "The claim's evidence and the relation's evidence are distinct; neither "
            "establishes present applicability, supersession or goal completion.",
            "A serving record can be a capability or opportunity, but a declared edge "
            "does not prove implementation, value, applicability or priority.",
            "Unlinked goals, absent goals and unrecorded relationships are NOT ASSESSED, "
            "never evidence of no need, no support or no product intent.",
            "Implementation routes show only an explicit goal-to-capability-to-component "
            "path via serves_goal and implemented_by. They neither inspect code nor "
            "establish a working consumer, goal completion, user benefit or priority. "
            "A missing route is NOT ASSESSED, not an implementation gap verdict.",
            "Indirect implementation routes include exactly one explicitly declared "
            "serves_goal link from a specialized goal to its broader goal, then a "
            "direct capability-to-component route. No arbitrary transitive closure "
            "or inferred implementation occurs; longer paths remain NOT ASSESSED.",
            "Independent per-category and global record limits can omit references; "
            "inspect original source evidence before choosing engineering work.",
            "coverage_complete is always false: even an untruncated projection "
            "with zero omitted records cannot establish semantic coverage of the "
            "actual product. Inspect truncation and omission counts separately.",
        ],
    }
    if include_candidates:
        result["total_counts"]["candidate_opportunity_edges"] = len(candidates)
        result["total_counts"]["indirect_candidate_opportunity_edges"] = sum(
            len(entries) for entries in indirect_candidates_by_goal.values()
        )
        result["explicit_limits"].append(
            "Candidate links are recorded possible futures, not goal service, "
            "strategic selection, implementation priority or authorization."
        )
        result["explicit_limits"].append(
            "Indirect candidate opportunities include exactly one explicitly "
            "declared serves_goal link from a specialized goal to its broader "
            "goal. Direct candidates are not repeated; via_goal_claim_ids and "
            "via_goal_relations preserve the authored path. No arbitrary "
            "transitive closure, ranking or inferred goal hierarchy occurs."
        )
    if focus_goal is not None:
        # Keep the full reviewed graph available for one-hop indirect routes,
        # but scope display totals to the nominated goal, not unrelated goals.
        focal = goals[0]
        scoped_totals = {
            "goals": 1, "non_goals": 0,
            "serves_goal_edges": focal["serving_total"],
            "goal_constraint_edges": focal["constraint_total"],
            "implementation_routes": focal["implementation_route_total"],
            "indirect_implementation_routes": focal["indirect_implementation_route_total"],
            "assessed_standing_edges": focal["assessed_standing_total"],
        }
        omitted = {
            "goals": 0, "non_goals": 0,
            "serves_goal_edges": focal["serving_omitted"],
            "goal_constraint_edges": focal["constraint_omitted"],
            "implementation_routes": focal["implementation_route_omitted"],
            "indirect_implementation_routes": focal["indirect_implementation_route_omitted"],
            "assessed_standing_edges": focal["assessed_standing_omitted"],
        }
        if include_candidates:
            for name, field in (("candidate_opportunity_edges", "candidate"),
                                ("indirect_candidate_opportunity_edges", "indirect_candidate")):
                scoped_totals[name] = focal[f"{field}_total"]
                omitted[name] = focal[f"{field}_omitted"]
        # Preserve the purpose served by this goal and explicit developmental
        # references that are not observations of standing. References are not
        # dependency, obligation or achievement judgments.
        purpose_edges = [r for r in serving if r["subject"] == focus_goal
                         and r["object"] != focus_goal]
        reference_edges = sorted(
            (r for r in edges if r["predicate"] == "references"
             and focus_goal in (r["subject"], r["object"])
             and r["subject"] in claims and r["object"] in claims
             and not (r["object"] == focus_goal and claims[r["subject"]]["kind"] == "observation")),
            key=lambda r: r["id"],
        )
        def contextual_link(r: dict) -> dict:
            other = r["object"] if r["subject"] == focus_goal else r["subject"]
            return {
                **record(other),
                "claim_evidence_refs": list(claims[other]["evidence_refs"]),
                "relation_id": r["id"], "predicate": r["predicate"],
                "subject": r["subject"], "object": r["object"],
                "relation_epistemic_status": r["epistemic_status"],
                "relation_source_ref": r.get("source_ref"),
                "relation_evidence_refs": list(r["evidence_refs"]),
                "relation_conceptual_role": r.get("attributes", {}).get("conceptual_relation"),
            }
        for name, rows in (("broader_goal_links", purpose_edges), ("explicit_references", reference_edges)):
            shown = rows[:limit]
            focal[name] = [contextual_link(r) for r in shown]
            scoped_totals[name] = len(rows)
            omitted[name] = len(rows) - len(shown)
            selected_claim_ids.extend(item["claim_id"] for item in focal[name])
            selected_relation_ids.extend(r["id"] for r in shown)
        selected_claim_ids = list(dict.fromkeys(selected_claim_ids))
        result.update({
            "focus_goal": focus_goal,
            "scope": "one explicitly nominated reviewed goal; unrelated goals and non-goals are outside scope",
            "total_counts": scoped_totals, "omitted_counts": omitted,
            "truncated": any(omitted.values()),
        })
        result["explicit_limits"].append(
            "Focused counts concern only the nominated goal and the displayed relation families. "
            "Broader goal links and explicit references are explicit authored links, not "
            "inferred dependencies, outstanding obligations, standing or priorities. "
            "Use the unscoped outline for wider goals/non-goals and explain for other incident links."
        )
    if candidate_changed_paths is not None:
        visible = [
            item
            for goal in goals
            for key in ("candidate_opportunities", "indirect_candidate_opportunities")
            for item in goal.get(key, [])
        ]
        affected = [
            item for item in visible
            if item["committed_change_reinspection"]["reinspection_candidate"]
        ]
        result["candidate_reinspection"] = {
            "visible_candidate_edge_total": len(visible),
            "candidate_edges_omitted": (
                omitted["candidate_opportunity_edges"]
                + omitted.get("indirect_candidate_opportunity_edges", 0)
            ),
            "changed_source_candidate_edge_total": len(affected),
            "changed_source_candidate_claim_ids": sorted({
                item["claim_id"] for item in affected
            }),
            "unfingerprinted_candidate_edge_total": sum(
                bool(item["committed_change_reinspection"]["unfingerprinted_record_count"])
                for item in visible
            ),
            "committed_changed_paths_assessed": len(candidate_changed_paths),
            "semantic_change_established": False,
            "note": (
                "Indexed BASE fingerprints are matched to committed changed path names, "
                "not compared source contents. Shared authored packs can flag many "
                "unrelated candidates; omitted or unfingerprinted candidates remain "
                "NOT ASSESSED. Re-inspect original sources before reconsideration."
            ),
        }
    return result, selected_claim_ids, selected_relation_ids


def orientation_summary(claims: Mapping[str, dict], relations: Iterable[dict], *, max_lines: int = 200) -> dict:
    """A bounded map of layers, components, contexts and rules, with what was cut."""
    rel_list = list(relations)
    by_kind: dict[str, list[str]] = {}
    for cid, claim in sorted(claims.items()):
        by_kind.setdefault(claim["kind"], []).append(cid)
    lines: list[str] = []
    for kind in ("layer", "bounded_context", "component", "architecture_rule", "contract"):
        for cid in by_kind.get(kind, []):
            lines.append(f"{kind}: {cid}")
    for rel in rel_list:
        if rel["predicate"] in {"belongs_to", "applies_to", "flows_to", "exposes"}:
            lines.append(f"{rel['subject']} {rel['predicate']} {rel['object']}")
    cut = max(0, len(lines) - max_lines)
    return {
        "counts": {kind: len(ids) for kind, ids in sorted(by_kind.items())},
        "lines": lines[:max_lines],
        "lines_omitted": cut,
        "coverage_note": (
            "Only modeled constructs appear. A component absent here is NOT ASSESSED, not absent."
        ),
    }


# -- warning-only rule checker (Phase 3) -----------------------------------------

def _module_file(module: str, tracked: set[str]) -> str | None:
    """Map a dotted module under src/ or scripts/ to a tracked Python file, if any."""
    parts = module.split(".")
    for root in ("src/", ""):
        for end in (len(parts), len(parts) - 1):
            if end <= 0:
                continue
            candidate = root + "/".join(parts[:end]) + ".py"
            if candidate in tracked:
                return candidate
            package = root + "/".join(parts[:end]) + "/__init__.py"
            if package in tracked:
                return package
    return None


def _module_namespace(path: str) -> list[str]:
    """Resolve source-relative modules for Python's relative import syntax."""
    local = path.removeprefix("src/").removesuffix(".py").split("/")
    return local[:-1] if local[-1] != "__init__" else local[:-1]


def _python_imports_with_issues(source: str, module_of_file: str) -> tuple[list[str], list[str]]:
    """Return statically resolvable imports and parser/dynamic-import limitations."""
    import ast

    try:
        tree = ast.parse(source)
    except SyntaxError as exc:
        return [], [f"Python syntax error at line {exc.lineno}; imports not assessed"]
    found: list[str] = []
    issues: list[str] = []
    namespace = _module_namespace(module_of_file)
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            found.extend(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                up = node.level - 1
                if up >= len(namespace):
                    issues.append(f"unresolvable relative import at line {node.lineno}")
                    continue
                base = namespace[:len(namespace) - up]
                if node.module:
                    base += node.module.split(".")
                module = ".".join(base)
            else:
                module = node.module or ""
            if module:
                found.append(module)
                found.extend(module + "." + name.name for name in node.names if name.name != "*")
            else:
                issues.append(f"unresolvable import-from at line {node.lineno}")
        elif isinstance(node, ast.Call) and isinstance(node.func, (ast.Name, ast.Attribute)):
            is_import = (
                isinstance(node.func, ast.Name) and node.func.id == "__import__"
            ) or (
                isinstance(node.func, ast.Attribute) and node.func.attr == "import_module"
                and isinstance(node.func.value, ast.Name) and node.func.value.id == "importlib"
            )
            if is_import:
                if node.args and isinstance(node.args[0], ast.Constant) and isinstance(node.args[0].value, str):
                    found.append(node.args[0].value)
                else:
                    issues.append(f"dynamic import target unknown at line {node.lineno}")
    return sorted(set(found)), issues


def _python_imports(source: str, module_of_file: str) -> list[str]:
    """Compatibility reader: import syntax only, without assessment metadata."""
    return _python_imports_with_issues(source, module_of_file)[0]


def _component_files(claim: Mapping[str, Any]) -> set[str]:
    """Only explicit reviewed ownership locates component code; citations are not ownership."""
    paths = set(claim.get("attributes", {}).get("owned_paths", []))
    return {p.rsplit("/", 1)[0] + "/" if p.endswith("/__init__.py") else p for p in paths}


def _matches_file(target: str, scopes: Iterable[str]) -> bool:
    return any(target == p or (p.endswith("/") and target.startswith(p)) for p in scopes)


def _rule_scoped_files(rule_id: str, rule: Mapping[str, Any], claims: Mapping[str, dict],
                       relations: Iterable[dict], tracked: set[str]) -> set[str]:
    scopes = rule["attributes"].get("applies_to", [])
    files = {p for p in tracked if any(_scope_matches(scope, p) for scope in scopes)}
    targets = {r["object"] for r in relations if r["predicate"] == "applies_to" and r["subject"] == rule_id}
    for target in targets:
        if claims.get(target, {}).get("kind") == "component":
            for p in claims[target].get("attributes", {}).get("owned_paths", []):
                if p in tracked:
                    files.add(p)
        elif claims.get(target, {}).get("kind") in {"layer", "bounded_context"}:
            members = {r["subject"] for r in relations if r["predicate"] == "belongs_to" and r["object"] == target}
            for cid in members:
                for p in claims.get(cid, {}).get("attributes", {}).get("owned_paths", []):
                    if p in tracked:
                        files.add(p)
    return files


def check_rule_findings(
    claims: Mapping[str, dict], *, read_source, tracked: set[str], limit: int = 200,
    relations: Iterable[dict] = (),
) -> dict:
    """Warning-only Python dependency checker with explicit per-rule assessment.

    Unsupported rules, unresolved imports, non-Python scopes and parser errors
    never masquerade as zero-violation checks.
    """
    findings: list[dict] = []
    not_assessed: list[str] = []
    assessments: list[dict] = []
    assessed_scope_files: set[str] = set()
    edges = list(relations)
    manifest_modules: set[str] | None = None
    stable_modules: set[str] | None = None
    if "release-v1.0.yaml" in tracked:
        try:
            import yaml

            release = yaml.safe_load(read_source("release-v1.0.yaml")) or {}
            manifest_modules = set(release.get("package_boundary", {}).get("source_only_modules", []))
            stable_modules = set(release.get("public_surface", {}).get("stable_python_modules", []))
        except (ValueError, KeyError, TypeError, yaml.YAMLError) as exc:
            not_assessed.append(f"release manifest could not be read: {exc}")
    for rule_id, rule in sorted(claims.items()):
        if rule["kind"] != "architecture_rule":
            continue
        attrs = rule.get("attributes", {})
        reasons: list[str] = []
        in_scope = _rule_scoped_files(rule_id, rule, claims, edges, tracked)
        python_files = sorted(p for p in in_scope if p.endswith(".py"))
        if attrs.get("rule_type") == "dependency_direction":
            assessed_scope_files.update(python_files)
        if not in_scope:
            reasons.append("no tracked files match the declared scope")
        if len(python_files) != len(in_scope):
            reasons.append("non-Python files not evaluated")
        if attrs.get("rule_type") != "dependency_direction":
            reasons.append(f"rule type {attrs.get('rule_type')} has no executable checker")
            status = "NOT_ASSESSED"
            assessments.append({"rule_id": rule_id, "assessment_status": status, "files_examined": 0,
                                "scope_files_total": len(in_scope), "not_assessed_reasons": reasons})
            not_assessed.extend(f"{rule_id}: {reason}" for reason in reasons)
            continue
        forbidden = list(attrs.get("forbidden_targets") or [])
        allowed = list(attrs.get("allowed_targets") or [])
        forbidden_files: set[str] = set()
        allowed_files: set[str] = set()
        for target, dest in [(x, forbidden_files) for x in forbidden] + [(x, allowed_files) for x in allowed]:
            claim = claims.get(target)
            if claim is None:
                reasons.append(f"target {target} is not a claim")
                continue
            owned = _component_files(claim)
            if not owned:
                reasons.append(f"target {target} has no explicit owned_paths")
            dest.update(owned)
        if manifest_modules is not None and forbidden:
            recorded_packages = {p for p in forbidden_files if p.endswith("/")}
            expected_packages = {"src/" + module.replace(".", "/") + "/" for module in manifest_modules}
            if expected_packages and not expected_packages.issubset(recorded_packages):
                reasons.append("forbidden targets do not cover every source-only package in release manifest")
        if not python_files:
            reasons.append("no tracked Python file matches its scope")
        examined = 0
        for path in python_files:
            imported, parse_issues = _python_imports_with_issues(read_source(path), path)
            if parse_issues:
                reasons.extend(f"{path}: {issue}" for issue in parse_issues)
            if any("syntax error" in issue for issue in parse_issues):
                continue
            examined += 1
            for module in imported:
                target_file = _module_file(module, tracked)
                if target_file is None:
                    continue
                if _matches_file(target_file, forbidden_files):
                    findings.append({"rule_id": rule_id, "severity": attrs.get("severity"),
                                     "file": path, "imports": module, "resolves_to": target_file,
                                     "note": "Possible violation; import syntax only, for review."})
                if allowed and not _matches_file(target_file, allowed_files):
                    # Only judge modules that have reviewed owners; unmodeled
                    # source modules cannot prove an allowlist breach.
                    owners = [cid for cid, claim in claims.items() if claim["kind"] == "component"
                              and _matches_file(target_file, _component_files(claim))]
                    if owners:
                        findings.append({"rule_id": rule_id, "severity": attrs.get("severity"),
                                         "file": path, "imports": module, "resolves_to": target_file,
                                         "note": "Import of modeled component outside allowed_targets; for review."})
                    else:
                        reasons.append(f"{path}: imported {module} has no modeled target for allowlist")
        status = "NOT_ASSESSED" if examined == 0 else ("PARTIALLY_ASSESSED" if reasons else "ASSESSED")
        assessments.append({"rule_id": rule_id, "assessment_status": status,
                            "files_examined": examined, "scope_files_total": len(in_scope),
                            "not_assessed_reasons": sorted(set(reasons))})
        not_assessed.extend(f"{rule_id}: {reason}" for reason in sorted(set(reasons)))
    if stable_modules is not None:
        for module in sorted(stable_modules):
            stem = "src/" + module.replace(".", "/")
            stable_files = {p for p in tracked if p.endswith(".py") and (
                p == stem + ".py" or p.startswith(stem + "/")
            )}
            if not stable_files:
                not_assessed.append(f"stable manifest module has no tracked Python source: {module}")
            for uncovered in sorted(stable_files - assessed_scope_files):
                not_assessed.append(f"stable module not covered by a dependency rule: {uncovered}")
    unique_findings: dict[tuple[str, str, str, str], dict] = {}
    for item in findings:
        key = (item["rule_id"], item["file"], item["resolves_to"], item["note"])
        unique_findings.setdefault(key, item)
    findings = list(unique_findings.values())
    return {
        "warning_only": True, "findings": findings[:limit], "findings_total": len(findings),
        "not_assessed": not_assessed, "rule_assessments": assessments,
        "rules_total": len(assessments),
        "truncated": len(findings) > limit,
        "limits": [
            "Python AST imports and literal import calls only; runtime coupling is NOT ASSESSED.",
            "Unmodeled code, unsupported rule types, and unresolved import syntax cannot establish compliance.",
            "Findings are evidence for review, not proof of a defect; this check never fails CI in v1.",
        ],
    }
