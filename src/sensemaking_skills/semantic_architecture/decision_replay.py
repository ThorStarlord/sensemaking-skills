"""Replay indexed decisions without executing a historical checkout."""
from __future__ import annotations

from difflib import unified_diff
from hashlib import sha256
import re
import subprocess

from .knowledge_store import query_knowledge
from .owner_brief import render_owner_brief


def _opening(text):
    start = "**What to decide next**"
    end = "## 1. Upstream stage choices"
    if end not in text:
        raise ValueError("unrecognized decision brief layout")
    prefix = text.split(end, 1)[0]
    return prefix.split(start, 1)[1].strip() if start in prefix else ""


def _difference(before, after):
    return {
        "changed": before != after,
        "opening_diff": list(unified_diff(_opening(before).splitlines(),
                                          _opening(after).splitlines(), lineterm="")),
        "before_sha256": sha256(before.encode()).hexdigest(),
        "after_sha256": sha256(after.encode()).hexdigest(),
    }


def _read(repo, db, repository, ref):
    if not re.fullmatch(r"[0-9a-f]{40}", ref):
        raise ValueError("supply a full commit SHA")
    payload = query_knowledge(db, repository=repository, target_ref=ref,
                              operation="continuity-context", limit=250, complete=True)
    result = subprocess.run(
        ["git", "--no-replace-objects", "-C", str(repo), "show",
         ref + ":docs/owner-decision-brief.md"], capture_output=True, timeout=30,
    )
    if result.returncode:
        raise ValueError(f"missing committed owner brief at {ref}")
    return payload, result.stdout.decode("utf-8")


def replay(repo, repository, before_db, before_ref, after_db, after_ref, handoff_only=False):
    prior, recorded = _read(repo, before_db, repository, before_ref)
    latest, published = _read(repo, after_db, repository, after_ref)
    old = render_owner_brief(prior)
    new = render_owner_brief(latest)
    if handoff_only:
        transfer = handoff(prior, latest)
        changes = subprocess.run(
            ["git", "--no-replace-objects", "-C", str(repo), "diff", "--no-ext-diff",
             "--no-renames", "--name-only", "-z", before_ref, after_ref, "--",
             "docs/development-brief.md", "docs/normal-use", ".sensemaking/evidence"],
            capture_output=True, timeout=30,
        )
        if changes.returncode:
            raise ValueError("could not compare committed evidence")
        changed = [path.decode("utf-8", "replace") for path in changes.stdout.split(b"\0") if path]
        transfer["evidence_changes"] = {
            "count": len(changed), "paths": changed[:30], "truncated": len(changed) > 30,
            "scope": "Committed living brief, docs/normal-use and .sensemaking/evidence only",
        }
        retained = set(prior["continuity"]["current_ids"])
        for move in transfer.get("moves", []):
            if changed and move["id"] not in retained:
                move["evidence_review"] = (
                    "Selection and evidence both changed. Check their order and relevance "
                    "before reuse. Endpoint comparison does not establish which came first."
                )
                move["status"] = "reassess_before_reuse"
            elif changed:
                move["status"] = "reassess_before_reuse"
                move["evidence_review"] = (
                    "Selection retained across changed evidence. Check the reconsideration "
                    "condition against the changed files. Relevance and completion are unverified."
                )
        return {"action_authorized": False, "before": before_ref, "after": after_ref,
                "repository": repository, "record_matches_replay": published == new,
                "handoff": transfer}
    return {
        "repository": repository, "before": before_ref, "after": after_ref,
        "historical_record_vs_replay": _difference(recorded, old),
        "changed_inputs_same_renderer": _difference(old, new),
        "current_record_vs_replay": _difference(published, new),
        "prior_move_on_new_inputs": carry_forward(prior, latest),
        "action_authorized": False,
    }


def carry_forward(prior, latest):
    """Reinstate one directly superseded move while keeping the new stages fixed."""
    def selections(data):
        ids = set(data["continuity"]["current_ids"])
        return [c for c in data["claims"] if c["id"] in ids
                and c["attributes"]["continuity_v1"]["record_type"] == "adaptive_selection"]

    before, after = selections(prior), selections(latest)
    if len(before) != 1 or len(after) != 1:
        return {"status": "requires_one_selection_per_snapshot"}
    old, new = before[0], after[0]
    if old["id"] == new["id"]:
        return {"status": "selection_already_retained"}
    if new["attributes"]["continuity_v1"]["previous_state"] != old["id"]:
        return {"status": "not_direct_successors"}
    inherited = next((c for c in latest["claims"] if c["id"] == old["id"]), None)
    if inherited is None or any(inherited[k] != old[k] for k in ("statement", "attributes")):
        return {"status": "history_missing_or_inconsistent"}
    continuity = latest["continuity"]
    ids = [old["id"] if i == new["id"] else i for i in continuity["current_ids"]]
    alternative = dict(latest, continuity=dict(continuity, current_ids=ids))
    text = render_owner_brief(alternative)
    return {"status": "simulated", "retained": old["id"], "displaced": new["id"],
            "opening": _opening(text)}


def handoff(prior, latest):
    """Recover the decision and its receiving evidence across multiple revisions."""
    from .continuity import PROFILE, current_digest

    def active(data):
        ids = set(data["continuity"]["current_ids"])
        return {c["id"]: c for c in data["claims"] if c["id"] in ids}

    def profile(c):
        return c["attributes"][PROFILE]

    def road(rows):
        return [c for c in rows.values() if profile(c).get("stage") == "development-roadmap"
                and profile(c)["standing"] == "active"]

    old, now = active(prior), active(latest)
    if len(road(old)) != 1 or len(road(now)) != 1:
        return {"status": "requires_one_active_roadmap_per_snapshot"}
    start, end = road(old)[0], road(now)[0]
    history = {c["id"]: c for c in latest["claims"]}
    digest = current_digest(latest["claims"], latest["continuity"])
    entries = {r["id"]: r for r in digest["current_records"]}
    route = []
    cursor = end["id"]
    while cursor != start["id"]:
        if cursor not in history or cursor in route:
            return {"status": "unconnected_history"}
        route.append(cursor)
        cursor = profile(history[cursor]).get("previous_state")
    if cursor not in history or any(history[cursor][k] != start[k] for k in ("statement", "attributes")):
        return {"status": "inconsistent_history"}

    def item(c):
        p = profile(c)
        return {"id": c["id"], "statement": c["statement"],
                "sources": c["evidence_refs"], "limit": p.get("claim_ceiling")}

    moves = []
    for c in now.values():
        p = profile(c)
        if p["record_type"] != "adaptive_selection":
            continue
        unresolved = []
        entry = entries[c["id"]]
        for i in entry.get("rests_on_missing", []) + entry.get("rests_on_replaced", []):
            if i not in history:
                unresolved.append({"prior": i, "reason": "missing_input"})
                continue
            base = profile(history[i])
            if base["record_type"] != "forward_stage" or base["standing"] != "active":
                continue
            live = [j for j, row in now.items() if profile(row).get("stage") == base["stage"]
                    and profile(row)["standing"] == "active"]
            unresolved.append({"prior": i, "stage": base["stage"],
                                   "replacements": [item(now[j]) for j in live]})
        diagnostic = p.get("diagnostics") or {}
        moves.append({**item(c), "recheck_inputs": unresolved,
                      "status": "reassess_before_reuse" if unresolved else "no_direct_change_detected",
                      "related_warnings": {key: entry[key] for key in
                                           ("inputs_to_check", "rests_on_replaced", "rests_on_missing")
                                           if key in entry},
                      "guardrail": diagnostic.get("guardrail"),
                      "alternatives": [m["move"] for m in diagnostic.get("competing_moves", [])[1:]],
                      "outcomes": diagnostic.get("outcome_evidence"),
                      "reopen_when": p.get("reconsider_when")})

    # Keep intermediate evidence even if the final roadmap no longer cites it.
    touched = set(route + [cursor])
    links = {i for j in touched for i in profile(history[j])["consumes"]}
    prior_links = set(profile(start)["consumes"])
    findings = []
    for i, c in sorted(history.items()):
        p = profile(c)
        if p.get("stage") != "verification" or p["standing"] not in {"verified", "observed"}:
            continue
        if i not in links - prior_links and not touched.intersection(p["consumes"]):
            continue
        reviews = [{**item(r), "current": j in now} for j, r in sorted(history.items())
                   if profile(r).get("stage") == "review" and i in profile(r)["consumes"]]
        findings.append({**item(c), "current": i in now, "reviews": reviews})
    roadmap = entries[end["id"]]
    return {"immediate_steps": roadmap.get("immediate_steps", []),
            "roadmap_audit_warnings": roadmap.get("audit_warnings", []),
            "status": "roadmap_changed" if route else "same_roadmap",
            "from": start["id"], "path": route[::-1], "current": item(end),
            "moves": moves, "findings": findings,
            "open_owner_questions": latest["continuity"]["owner_ratification_queue"]}
