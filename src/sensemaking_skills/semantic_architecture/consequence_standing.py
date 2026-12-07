"""Bounded standing of authored consequence hypotheses over existing evidence.

A prediction is a `hypothesis` claim with a ``conseq:`` id. A later assessment is
an ``observation`` claim that resolves it through an existing ``references``
relation and carries the authored assessment attributes. This module joins those
authored records with the source-byte currency the audit already computed.

It never decides whether a prediction was right, and it never converts observed
consistency into causation, benefit or failure. A consequence with no assessment
is NOT ASSESSED, not refuted; a changed source is a re-inspection candidate, not
an invalid prediction.
"""

from __future__ import annotations

from typing import Any, Collection, Iterable, Mapping

from .knowledge import CONSEQUENCE_ASSESSMENT_STATUSES

NO_ASSESSMENT = "NO_ASSESSMENT"
MIXED_ASSESSMENTS = "MIXED_ASSESSMENTS"
SUPERSEDED_ASSESSMENT = "SUPERSEDED"

_MAX_SOURCE_LIST = 8
_MAX_REVIEW_LIST = 5
_MAX_REVIEW_BASIS = 20
_NO_ASSESSMENT_REASON = "NO_ASSESSMENT"
_ASSESSMENT_SOURCES_CHANGED = "ASSESSMENT_SOURCES_CHANGED"
_PREDICTION_SOURCES_CHANGED = "PREDICTION_SOURCES_CHANGED"

_NOTE = (
    "Standing joins authored consequence hypotheses with authored assessments and "
    "the audit's existing source-byte currency. It does not rank predictions, prove "
    "causation, or show that a design succeeded or failed."
)


def _assessment_status(claim: Mapping[str, Any]) -> str | None:
    if claim.get("kind") != "observation":
        return None
    attrs = claim.get("attributes")
    status = attrs.get("assessment_status") if isinstance(attrs, Mapping) else None
    return status if isinstance(status, str) and status in CONSEQUENCE_ASSESSMENT_STATUSES else None


def linked_assessment_targets(
    claims: Mapping[str, Mapping[str, Any]],
    relations: Iterable[Mapping[str, Any]],
) -> dict[str, str]:
    """Project assessment membership, not semantic validity or source currency.

    A generic observation or reference is not an assessment. Require the
    authored status, declared target and explicit one-prediction reference
    to agree, including when a producer reads historical raw authored packs.
    This is the relational membership part of the knowledge contract, not
    a substitute for full authored-record/snapshot validation.
    """
    references: dict[str, set[str]] = {}
    for edge in relations:
        if edge.get("predicate") != "references":
            continue
        subject, target = edge.get("subject"), edge.get("object")
        if not isinstance(subject, str) or not isinstance(target, str):
            continue
        if not target.startswith("conseq:"):
            continue
        if _assessment_status(claims.get(subject) or {}) is not None:
            references.setdefault(subject, set()).add(target)

    linked: dict[str, str] = {}
    for subject, targets in references.items():
        target = claims[subject]["attributes"].get("consequence_ref")
        if (isinstance(target, str) and targets == {target}
                and (claims.get(target) or {}).get("kind") == "hypothesis"):
            linked[subject] = target
    return linked


def _reaches(start: str, target: str, edges: Mapping[str, set[str]]) -> bool:
    pending = list(edges.get(start, ()))
    seen: set[str] = set()
    while pending:
        node = pending.pop()
        if node == target:
            return True
        if node in seen:
            continue
        seen.add(node)
        pending.extend(edges.get(node, ()))
    return False


def assessment_supersession(
    claims: Mapping[str, Mapping[str, Any]],
    relations: Iterable[Mapping[str, Any]],
) -> tuple[dict[str, set[str]], set[str]]:
    """Derive assessment supersession from same-prediction ``supersedes`` edges.

    An edge applies only when both endpoints are linked assessments for the
    same ``conseq:`` hypothesis. The mapping is superseded -> superseding IDs.
    The set contains assessments on an invalid supersession cycle; callers keep
    those assessments active rather than letting a cycle erase the standing.
    """
    edges = list(relations)
    return _assessment_supersession(linked_assessment_targets(claims, edges), edges)


def _assessment_supersession(
    targets: Mapping[str, str],
    relations: Iterable[Mapping[str, Any]],
) -> tuple[dict[str, set[str]], set[str]]:
    superseded_by: dict[str, set[str]] = {}
    for relation in relations:
        if relation.get("predicate") != "supersedes":
            continue
        subject, target = relation.get("subject"), relation.get("object")
        if not isinstance(subject, str) or not isinstance(target, str):
            continue
        subject_ref = targets.get(subject)
        if subject_ref is None or subject_ref != targets.get(target):
            continue
        superseded_by.setdefault(target, set()).add(subject)
    nodes = set(superseded_by)
    for subjects in superseded_by.values():
        nodes.update(subjects)
    cyclic = {node for node in nodes if _reaches(node, node, superseded_by)}
    return superseded_by, cyclic


def _currency(currency: Mapping[str, Mapping[str, Any]], identifier: str) -> dict:
    entry = currency.get(identifier) or {}
    changed = entry.get("changed") or []
    missing = entry.get("missing") or []
    return {
        "assessed": bool(entry.get("assessed")),
        "changed": sorted(value for value in changed if isinstance(value, str)),
        "missing": sorted(value for value in missing if isinstance(value, str)),
    }


def _drifted(entry: Mapping[str, Any]) -> bool:
    return bool(entry["changed"] or entry["missing"])


def consequence_standing(
    claims: Mapping[str, Mapping[str, Any]],
    relations: Iterable[Mapping[str, Any]],
    *,
    currency: Mapping[str, Mapping[str, Any]],
    limit: int,
    _include_review_basis: bool = True,
) -> dict:
    """Project standing per ``conseq:`` hypothesis from authored records only.

    Internal citation-only scopes disable review projection; an option's
    historical citation basis is never recursively expanded.
    """
    if not 1 <= limit <= 500:
        raise ValueError("consequence standing limit must be between 1 and 500")
    relations = list(relations)

    targets = linked_assessment_targets(claims, relations)
    assessments_by_consequence: dict[str, set[str]] = {}
    for subject, target in targets.items():
        assessments_by_consequence.setdefault(target, set()).add(subject)

    superseded_by, cyclic = _assessment_supersession(targets, relations)

    rows: list[dict] = []
    status_counts: dict[str, int] = {}
    not_assessed: list[str] = []
    for identifier in sorted(claims):
        claim = claims[identifier]
        if not identifier.startswith("conseq:") or claim.get("kind") != "hypothesis":
            continue
        attributes = claim.get("attributes") or {}
        assessment_ids = sorted(assessments_by_consequence.get(identifier, ()))
        history: list[dict] = []
        active_statuses: list[str] = []
        for assessment in assessment_ids:
            status = _assessment_status(claims[assessment]) or ""
            authored_superseded = status == SUPERSEDED_ASSESSMENT
            active = not authored_superseded and assessment not in superseded_by
            if assessment in cyclic:
                active = not authored_superseded
            history.append({
                "assessment_id": assessment,
                "assessment_status": status,
                "active": active,
                "superseded_by": (
                    [] if assessment in cyclic else sorted(superseded_by.get(assessment, ()))
                ),
            })
            if active:
                active_statuses.append(status)
        distinct = sorted({status for status in active_statuses if status})
        if not assessment_ids:
            standing = NO_ASSESSMENT
        elif not distinct:
            standing = SUPERSEDED_ASSESSMENT
        elif len(distinct) == 1:
            standing = distinct[0]
        else:
            standing = MIXED_ASSESSMENTS
        status_counts[standing] = status_counts.get(standing, 0) + 1

        active_assessment_ids = [
            entry["assessment_id"] for entry in history if entry["active"]
        ]
        prediction_currency = _currency(currency, identifier)
        assessment_currency = [
            _currency(currency, item) for item in active_assessment_ids
        ]
        currency_assessed = prediction_currency["assessed"] and all(
            entry["assessed"] for entry in assessment_currency
        )
        if not currency_assessed:
            not_assessed.append(identifier)
            due, reason = False, None
        elif not assessment_ids:
            due, reason = True, _NO_ASSESSMENT_REASON
        elif any(_drifted(entry) for entry in assessment_currency):
            due, reason = True, _ASSESSMENT_SOURCES_CHANGED
        elif _drifted(prediction_currency):
            due, reason = True, _PREDICTION_SOURCES_CHANGED
        else:
            due, reason = False, None

        changed = sorted({
            path for entry in [prediction_currency, *assessment_currency]
            for path in entry["changed"]
        })
        missing = sorted({
            path for entry in [prediction_currency, *assessment_currency]
            for path in entry["missing"]
        })
        legacy = attributes.get("assessments")
        rows.append({
            "consequence_id": identifier,
            "category": attributes.get("category") or "NOT_RECORDED",
            "source_option": attributes.get("source_option") or "NOT_RECORDED",
            "analysis_ref": attributes.get("analysis_ref") or "NOT_RECORDED",
            "would_change_decision_if": attributes.get("would_change_decision_if") or "NOT_RECORDED",
            "decision_changing": bool(attributes.get("decision_changing", False)),
            "feedback_outcome": attributes.get("feedback_outcome") or "NOT_RECORDED",
            "standing": standing,
            "assessment_ids": assessment_ids,
            "assessment_statuses": distinct,
            "assessment_history": history,
            "supersession_integrity": (
                "CYCLE" if any(item in cyclic for item in assessment_ids) else None
            ),
            "assessed_at_revisions": sorted({
                str((claims[item].get("attributes") or {}).get("assessed_at_revision"))
                for item in assessment_ids
                if (claims[item].get("attributes") or {}).get("assessed_at_revision")
            }),
            "due_for_recheck": due,
            "recheck_reason": reason,
            "source_currency": (
                "ASSESSED" if currency_assessed else "NOT_ASSESSED"
            ),
            "changed_sources": changed[:_MAX_SOURCE_LIST],
            "changed_sources_total": len(changed),
            "missing_sources": missing[:_MAX_SOURCE_LIST],
            "missing_sources_total": len(missing),
            "legacy_assessment_entries": len(legacy) if isinstance(legacy, list) else 0,
        })

    option_totals: dict[str, int] = {}
    option_consequences: dict[str, set[str]] = {}
    for row in rows:
        source_option = row["source_option"]
        if source_option != "NOT_RECORDED":
            option_totals[source_option] = option_totals.get(source_option, 0) + 1
            if _include_review_basis:
                option_consequences.setdefault(source_option, set()).add(row["consequence_id"])

    visible_rows = rows[:limit]
    decision_links: dict[str, dict] = {}
    for row in visible_rows:
        source_option = row["source_option"]
        if source_option == "NOT_RECORDED":
            continue
        option = claims.get(source_option) or {}
        option_attributes = option.get("attributes")
        option_attributes = option_attributes if isinstance(option_attributes, Mapping) else {}
        preference = option_attributes.get("preference")
        preference_view = None
        if isinstance(preference, Mapping):
            preference_view = {
                key: preference.get(key) for key in
                ("status", "current_scope", "scope", "attributed_to", "authority", "basis")
                if preference.get(key) is not None
            }
            preference_history = preference.get("history")
            if isinstance(preference_history, list) and preference_history:
                preference_view["history"] = preference_history[-2:]
        link = decision_links.setdefault(source_option, {
            "source_option": source_option,
            "option_title": option_attributes.get("title") or "NOT_RECORDED",
            "option_preference": preference_view,
            "analysis_refs": [],
            "consequence_ids": [],
            "consequence_total": option_totals.get(source_option, 0),
            "standings": [],
            "decision_changing_consequences": [],
            "feedback_outcomes": [],
            "reconsideration": "AGENT_OWNED",
            "note": (
                "Authored decision link for the returned consequences only; "
                "consequence_total and complete disclose omitted members. Inspect "
                "the original option, prediction and analysis before reconsidering."
            ),
        })
        if row["analysis_ref"] != "NOT_RECORDED" and row["analysis_ref"] not in link["analysis_refs"]:
            link["analysis_refs"].append(row["analysis_ref"])
        link["consequence_ids"].append(row["consequence_id"])
        link["standings"].append({
            "consequence_id": row["consequence_id"],
            "standing": row["standing"],
            "due_for_recheck": row["due_for_recheck"],
            "recheck_reason": row["recheck_reason"],
        })
        if row["decision_changing"]:
            link["decision_changing_consequences"].append(row["consequence_id"])
        if row["feedback_outcome"] != "NOT_RECORDED" and row["feedback_outcome"] not in link["feedback_outcomes"]:
            link["feedback_outcomes"].append(row["feedback_outcome"])
    reviews_by_option: dict[str, dict[str, dict]] = {}
    reference_edges: dict[str, list[Mapping[str, Any]]] = {}
    for relation in relations:
        if relation.get("predicate") != "references":
            continue
        subject, target = relation.get("subject"), relation.get("object")
        if not isinstance(subject, str) or not isinstance(target, str):
            continue
        if _include_review_basis:
            reference_edges.setdefault(target, []).append(relation)
        if target not in option_totals:
            continue
        decision = claims.get(subject) or {}
        if decision.get("kind") != "decision":
            continue
        attributes = decision.get("attributes") or {}
        if attributes.get("review_of") != target:
            continue
        disposition = attributes.get("disposition")
        if not isinstance(disposition, str) or not disposition:
            continue
        revision = attributes.get("source_revision")
        reviews_by_option.setdefault(target, {})[subject] = {
            "decision_id": subject,
            "disposition": disposition,
            "source_revision": revision if isinstance(revision, str) else "NOT_RECORDED",
        }
    for link in decision_links.values():
        returned = len(link["consequence_ids"])
        link["consequence_returned_total"] = returned
        link["consequence_omitted_total"] = max(0, link["consequence_total"] - returned)
        link["complete"] = link["consequence_omitted_total"] == 0
        reviews = sorted(
            reviews_by_option.get(link["source_option"], {}).values(),
            key=lambda item: item["decision_id"],
        )
        link["reviews"] = reviews[:_MAX_REVIEW_LIST]
        option_id = link["source_option"]
        # Use full option membership, not the displayed consequence rows.
        # Match the architectural review producer's source_option contract.
        if (_include_review_basis and option_id.startswith("arch:")
                and (claims.get(option_id) or {}).get("kind") == "alternative"):
            for review in link["reviews"]:
                review["review_evidence_basis"] = _review_basis_comparison(
                    review["decision_id"], claims, relations, reference_edges,
                    option_consequences[option_id],
                )
        link["review_total"] = len(reviews)
        link["review_omitted"] = max(0, len(reviews) - _MAX_REVIEW_LIST)
    links = sorted(decision_links.values(), key=lambda item: item["source_option"])
    total_links = len(option_totals)
    returned_links = len(links)
    partial_links = sum(1 for link in links if not link["complete"])

    due_rows = [row["consequence_id"] for row in rows if row["due_for_recheck"]]
    return {
        "consequence_total": len(rows),
        "returned_consequence_total": len(visible_rows),
        "assessed_total": sum(1 for row in rows if row["assessment_ids"]),
        "not_assessed_total": sum(1 for row in rows if not row["assessment_ids"]),
        "due_for_recheck_total": len(due_rows),
        "status_counts": dict(sorted(status_counts.items())),
        "consequences": visible_rows,
        "decision_links": links,
        "decision_link_total": total_links,
        "decision_link_returned_total": returned_links,
        "decision_link_omitted_total": max(0, total_links - returned_links),
        "decision_link_partial_total": partial_links,
        "due_for_recheck": due_rows[:limit],
        "omitted": max(0, len(rows) - limit),
        "truncated": len(rows) > limit,
        "currency_not_assessed": not_assessed[:limit],
        "currency_not_assessed_total": len(not_assessed),
        "note": _NOTE,
        "explicit_limits": [
            "A recorded assessment is an attributed observation, not a decision, authority or proof.",
            "Consistency is not causation; no status shows that the design produced the effect or a benefit.",
            "NO_ASSESSMENT is NOT ASSESSED, not refuted; a superseded prediction keeps its history.",
            "Changed or missing cited bytes make re-inspection worthwhile; they do not invalidate a prediction.",
            "The authored knowledge pack a record lives in is excluded from its own currency comparison.",
            "Decision links are authored source-option/preference references; they do not show selection, validity or that reconsideration is warranted.",
            "Source-byte currency is not experiential currentness; a new experience is represented only by a new assessment observation.",
            "Each assessment keeps its authored status in assessment_history. A same-prediction supersedes edge, or an authored SUPERSEDED status, excludes it from current standing; the original assertion is never rewritten.",
            "MIXED_ASSESSMENTS means active assessments disagree. A supersession cycle is exposed as supersession_integrity CYCLE and does not erase every assessment from current standing.",
            "decision_link_total counts distinct recorded source-option groups; decision_link_returned_total counts groups present in this bounded view. A returned link with complete false omits member consequences.",
            "Reviews are authored decision records that reference the option; they are later evidence, not automatic changes to the option or its preference. Review list order is deterministic decision-id order, not proven chronology.",
            *(
                ["Architectural review evidence basis compares explicit review citations with active/inactive indexed assessment membership for up to 20 eligible cited predictions, independently of the displayed consequence limit. It does not assess currentness, author knowledge, semantic adequacy or whether to change the decision."]
                if _include_review_basis and any(
                    "review_evidence_basis" in review for link in links for review in link["reviews"]
                ) else []
            ),
            "A revised prediction remains visible; inspect its epistemic_status and supersedes relations rather than treating a superseded prediction as current.",
        ],
    }



def _review_basis_comparison(
    review_id: str, claims: Mapping[str, Mapping[str, Any]],
    edges: list[Mapping[str, Any]],
    references: Mapping[str, list[Mapping[str, Any]]],
    linked: Collection[str],
) -> dict:
    """Compare explicit review citations with indexed assessment membership.

    Use the same qualified assessment set and standing logic as the ordinary
    value-feedback projection, independently of its display limits.
    """
    attrs = claims[review_id].get("attributes") or {}

    def cited_ids(key: str) -> tuple[set[str], int]:
        raw = attrs.get(key)
        if not isinstance(raw, list):
            return set(), 1
        valid = {item for item in raw if isinstance(item, str) and item}
        malformed = sum(1 for item in raw if not isinstance(item, str) or not item)
        return valid, malformed

    def explicitly_referenced(identifier: str) -> bool:
        return any(edge.get("subject") == review_id for edge in references.get(identifier, ()))

    def bounded(values: Iterable[str]) -> dict:
        ids = sorted(set(values))
        return {
            "ids": ids[:_MAX_REVIEW_BASIS],
            "total": len(ids),
            "omitted": max(0, len(ids) - _MAX_REVIEW_BASIS),
        }

    consequences, malformed_consequences = cited_ids("consequence_refs")
    assessments, malformed_assessments = cited_ids("assessment_refs")
    eligible = sorted(cid for cid in consequences if cid in linked and explicitly_referenced(cid))
    compared = eligible[:_MAX_REVIEW_BASIS]
    scoped = {cid: claims[cid] for cid in compared}
    for cid in compared:
        for edge in references.get(cid, ()):
            assessment = claims.get(edge["subject"]) or {}
            if (_assessment_status(assessment) is not None
                    and (assessment.get("attributes") or {}).get("consequence_ref") == cid):
                scoped[edge["subject"]] = assessment

    standing = consequence_standing(
        scoped, edges, currency={}, limit=max(1, len(compared)),
        _include_review_basis=False,
    )
    qualified_assessments: set[str] = set()
    rows = []
    for row in standing["consequences"]:
        active = {item["assessment_id"] for item in row["assessment_history"] if item["active"]}
        inactive = {item["assessment_id"] for item in row["assessment_history"] if not item["active"]}
        cited = {
            aid for aid in assessments & (active | inactive)
            if explicitly_referenced(aid)
        }
        qualified_assessments.update(cited)
        rows.append({
            "consequence_id": row["consequence_id"],
            "standing_at_indexed_revision": row["standing"],
            "supersession_integrity": row["supersession_integrity"],
            "cited_active": bounded(cited & active),
            "cited_inactive": bounded(cited & inactive),
            "active_not_cited": bounded(active - cited),
        })

    # A reference outside this bounded comparison is not an invalid citation.
    unqualified = bounded(assessments - qualified_assessments)
    unqualified_consequences = bounded(consequences - set(eligible))
    omitted_predictions = len(eligible) - len(compared)
    truncated = bool(
        omitted_predictions or unqualified["omitted"] or unqualified_consequences["omitted"]
        or any(row[key]["omitted"] for row in rows
               for key in ("cited_active", "cited_inactive", "active_not_cited"))
    )
    return {
        "scope": "explicitly cited eligible predictions and indexed assessment membership",
        "review_source_revision": attrs.get("source_revision"),
        "consequence_total": len(eligible),
        "consequence_omitted": omitted_predictions,
        "consequences": rows,
        "unqualified_consequence_refs": unqualified_consequences,
        "assessment_refs_not_qualified_in_scope": unqualified,
        "malformed_consequence_refs": malformed_consequences,
        "malformed_assessment_refs": malformed_assessments,
        "truncated": truncated,
        "source_currency": "NOT_ASSESSED",
        "decision_currentness": "NOT_ASSESSED",
        "reconsideration": "AGENT_OWNED",
    }


def possibility_value_feedback(
    claims: Mapping[str, Mapping[str, Any]],
    relations: Iterable[Mapping[str, Any]],
    *, possibility_ids: Iterable[str],
) -> tuple[dict, list[str], list[str]]:
    """Join visible possibilities to explicitly authored value predictions and reviews.

    Reuse consequence standing, including same-prediction supersession. This
    decision-time view does not perform a source-currency audit. Predictions,
    assessments and reviews have separate display bounds; no outcome score or
    change to the possibility's realization/disposition is inferred.
    """
    edges = list(relations)
    visible_ids = sorted(set(possibility_ids))
    visible_set = set(visible_ids)
    prediction_edges: dict[str, dict[str, list[Mapping[str, Any]]]] = {}
    references: dict[str, list[Mapping[str, Any]]] = {}
    origins: dict[tuple[str, str], list[Mapping[str, Any]]] = {}
    for edge in edges:
        subject, target = edge.get("subject"), edge.get("object")
        if not isinstance(subject, str) or not isinstance(target, str):
            continue
        if edge.get("predicate") == "derived_from":
            if subject.startswith("conseq:") and target.startswith("conseq:"):
                origins.setdefault((subject, target), []).append(edge)
            continue
        if edge.get("predicate") != "references":
            continue
        references.setdefault(target, []).append(edge)
        if target not in visible_set:
            continue
        prediction = claims.get(subject) or {}
        attrs = prediction.get("attributes") or {}
        if (subject.startswith("conseq:") and prediction.get("kind") == "hypothesis"
                and attrs.get("source_possibility") == target and "source_option" not in attrs):
            prediction_edges.setdefault(target, {}).setdefault(subject, []).append(edge)

    def record(identifier: str) -> dict:
        claim = claims[identifier]
        return {key: claim.get(key) for key in (
            "id", "kind", "statement", "epistemic_status", "authority_kind",
            "authority_ref", "source_ref", "evidence_refs", "attributes",
        )}

    entries = []
    selected_claims: set[str] = set()
    selected_relations: set[str] = set()
    truncated = False
    for possibility_id in visible_ids:
        linked = prediction_edges.get(possibility_id, {})
        if not linked:
            continue
        prediction_ids = sorted(linked)
        returned = prediction_ids[:8]
        scoped = {identifier: claims[identifier] for identifier in returned}
        assessment_links: dict[str, dict[str, list[Mapping[str, Any]]]] = {}
        for identifier in returned:
            for edge in references.get(identifier, ()):
                assessment = claims.get(edge["subject"]) or {}
                attrs = assessment.get("attributes") or {}
                if (_assessment_status(assessment) is not None
                        and attrs.get("consequence_ref") == identifier):
                    aid = edge["subject"]
                    scoped[aid] = assessment
                    assessment_links.setdefault(identifier, {}).setdefault(aid, []).append(edge)

        result = consequence_standing(scoped, edges, currency={}, limit=len(returned))
        predictions = []
        for row in result["consequences"]:
            identifier = row["consequence_id"]
            selected_claims.add(identifier)
            links = linked[identifier]
            selected_relations.update(edge["id"] for edge in links)
            history = row["assessment_history"]
            # Keep active assessments first, then historical inactive ones; neither
            # order is a preference or chronology claim.
            ordered = sorted(history, key=lambda item: (not item["active"], item["assessment_id"]))
            assessments = []
            for item in ordered[:8]:
                aid = item["assessment_id"]
                links_to_prediction = assessment_links[identifier][aid]
                selected_claims.add(aid)
                selected_relations.update(edge["id"] for edge in links_to_prediction)
                assessments.append({
                    **item, "record": record(aid),
                    "reference_relation_ids": sorted(edge["id"] for edge in links_to_prediction),
                })
            omitted = len(history) - len(assessments)
            truncated = truncated or bool(omitted)
            prediction_entry = {
                "prediction": record(identifier),
                "possibility_reference_relation_ids": sorted(edge["id"] for edge in links),
                "standing": row["standing"],
                "assessment_statuses": row["assessment_statuses"],
                "supersession_integrity": row["supersession_integrity"],
                "assessments": assessments,
                "assessment_total": len(history),
                "assessment_omitted": omitted,
                "source_currency": "NOT_ASSESSED",
            }

            # A later value frame may explicitly nominate a prior frame.
            # Check the declared identity against current indexed edges, not
            # the display subset or a presumed chronology. This is an origin
            # witness only: assessment standing stays prediction-local.
            attrs = claims[identifier].get("attributes") or {}
            if "prior_prediction_ref" in attrs:
                prior = attrs["prior_prediction_ref"]
                prior_id = prior if isinstance(prior, str) else None
                prior_eligible = (
                    prior_id is not None and prior_id != identifier
                    and prior_id in linked
                )
                origin_edges = origins.get((identifier, prior_id), []) if prior_id else []
                qualified = prior_eligible and bool(origin_edges)
                origin = {
                    "declared_prior_prediction_ref": prior_id,
                    "prior_eligible_in_indexed_possibility": prior_eligible,
                    "matching_origin_relation_total": len(origin_edges),
                    "status": "EXPLICIT_LINK_MATCH" if qualified else "UNQUALIFIED",
                    "prior_prediction": None,
                    "prior_in_displayed_predictions": None,
                    "origin_relation_ids": [],
                    "prior_possibility_reference_relation_ids": [],
                    "source_currency": "NOT_ASSESSED",
                }
                if qualified:
                    origin["prior_prediction"] = record(prior_id)
                    origin["prior_in_displayed_predictions"] = prior_id in returned
                    origin["origin_relation_ids"] = sorted(edge["id"] for edge in origin_edges)
                    origin["prior_possibility_reference_relation_ids"] = sorted(
                        edge["id"] for edge in linked[prior_id]
                    )
                    selected_claims.add(prior_id)
                    selected_relations.update(origin["origin_relation_ids"])
                    selected_relations.update(origin["prior_possibility_reference_relation_ids"])
                prediction_entry["value_frame_origin"] = origin
            predictions.append(prediction_entry)

        reviews_by_id: dict[str, list[Mapping[str, Any]]] = {}
        for edge in references.get(possibility_id, ()):
            decision = claims.get(edge["subject"]) or {}
            attrs = decision.get("attributes") or {}
            cited = attrs.get("consequence_refs")
            if (decision.get("kind") == "decision" and attrs.get("review_of") == possibility_id
                    and isinstance(cited, list)
                    and any(isinstance(cid, str) and cid in linked for cid in cited)):
                reviews_by_id.setdefault(edge["subject"], []).append(edge)
        reviews = []
        for rid in sorted(reviews_by_id)[:_MAX_REVIEW_LIST]:
            selected_claims.add(rid)
            review_links = reviews_by_id[rid]
            selected_relations.update(edge["id"] for edge in review_links)
            basis = _review_basis_comparison(rid, claims, edges, references, linked)
            truncated = truncated or basis["truncated"]
            reviews.append({
                "record": record(rid),
                "possibility_reference_relation_ids": sorted(edge["id"] for edge in review_links),
                "review_evidence_basis": basis,
            })
        prediction_omitted = len(prediction_ids) - len(predictions)
        review_omitted = len(reviews_by_id) - len(reviews)
        truncated = truncated or bool(prediction_omitted or review_omitted)
        entries.append({
            "possibility_id": possibility_id,
            "predictions": predictions,
            "prediction_total": len(prediction_ids),
            "prediction_omitted": prediction_omitted,
            "reviews": reviews,
            "review_total": len(reviews_by_id),
            "review_omitted": review_omitted,
            "reconsideration": "AGENT_OWNED",
        })

    return ({
        "scope": "visible possibilities with explicit authored consequence links",
        "visible_candidate_total": len(visible_ids),
        "candidates_with_predictions": len(entries),
        "candidates_without_predictions": len(visible_ids) - len(entries),
        "unassessed_candidate_ids": [cid for cid in visible_ids if cid not in prediction_edges],
        "entries": entries,
        "truncated": truncated,
        "explicit_limits": [
            "Only conseq: hypotheses with source_possibility and an explicit references link are included.",
            "No prediction is NOT_ASSESSED, not evidence of no value. Standing reports authored observations, not proven benefit.",
            "Prediction, assessment and review order is deterministic, not ranking or chronology.",
            "Optional value_frame_origin checks the declared prior prediction against an exact derived_from edge and eligible same-possibility membership in the indexed records, independently of the prior prediction display bound. A matched origin includes the prior record and cited relation IDs, not its assessment history or a source audit. It establishes neither supersession, chronology, criterion adequacy nor adoption; an unqualified origin does not refute a value hypothesis.",
            "Review evidence basis compares authored citation attributes and actual references edges with indexed assessment membership for up to 20 cited eligible predictions, independently of displayed prediction/assessment records; each ID list is limited to 20. Uncited active or cited inactive evidence does not establish chronology, author ignorance, semantic adequacy, decision currentness or a reason to reverse the decision.",
            "No current source audit, causal inference, realization change, disposition, selection or authorization is performed.",
        ],
    }, sorted(selected_claims), sorted(selected_relations))
