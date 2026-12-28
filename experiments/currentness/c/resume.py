"""Single-host offline transition resumption; all cooperating writers must use this API."""

import copy
import fcntl
import json
import os
import tempfile
from pathlib import Path
from sensemaking_skills.semantic_architecture.responsibility_register import (
    load_register,
    validate_register,
    render_responsibility_register,
    render_responsibility_history,
)


def _atomic(path, content):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(dir=path.parent, prefix=".resume-")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(content)
            f.flush()
            os.fsync(f.fileno())
        os.replace(name, path)
        d = os.open(path.parent, os.O_RDONLY)
        try:
            os.fsync(d)
        finally:
            os.close(d)
    finally:
        if os.path.exists(name):
            os.unlink(name)


def resume(
    register,
    projection,
    history,
    *,
    transition_id,
    responsibility_id,
    prior_state,
    resulting_state,
    reason,
    evidence,
    authority,
    successor_links=(),
    evidence_and_limits=None,
):
    """Apply exact caller-preserved intent once, or recognize its existing effect.

    A deterministic transition_id and expected prior_state must survive delegation.
    A retry with different payload or stale state fails. Projection files are
    repairable; register replacement is the sole commit point.
    """
    paths = [Path(p).resolve() for p in (register, projection, history)]
    if len(set(paths)) != 3:
        raise ValueError("register and projection paths must be distinct")
    register, projection, history = paths
    if not all(
        isinstance(x, str) and x == x.strip() and x
        for x in (
            transition_id,
            responsibility_id,
            prior_state,
            resulting_state,
            reason,
            evidence,
            authority,
        )
    ):
        raise ValueError("intent fields must be nonempty and canonical")
    if evidence_and_limits is not None and (
        not isinstance(evidence_and_limits, str)
        or not evidence_and_limits.strip()
        or evidence_and_limits != evidence_and_limits.strip()
    ):
        raise ValueError("invalid evidence_and_limits")
    links = list(successor_links)
    if any(not isinstance(x, str) or not x or x != x.strip() for x in links):
        raise ValueError("invalid successor links")
    intended = dict(
        id=transition_id,
        responsibility_id=responsibility_id,
        prior_state=prior_state,
        resulting_state=resulting_state,
        reason=reason,
        evidence=evidence,
        authority=authority,
        successor_links=links,
    )
    # Store optional update alongside the transition so a retry can compare it,
    # even after subsequent transitions change the current responsibility.
    intended["resume_evidence_and_limits"] = evidence_and_limits
    lock_path = register.with_name(register.name + ".resume.lock")
    with lock_path.open("a+") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        data = load_register(register)
        existing = next(
            (t for t in data["transitions"] if t["id"] == transition_id), None
        )
        if existing is not None:
            if existing != intended:
                raise ValueError("transition id already used with different intent")
            status = "already_applied"
        else:
            entry = next(
                (r for r in data["responsibilities"] if r["id"] == responsibility_id),
                None,
            )
            if entry is None:
                raise ValueError("unknown responsibility")
            if entry["lifecycle_state"] != prior_state:
                raise ValueError("stale prior state")
            data = copy.deepcopy(data)
            entry = next(
                r for r in data["responsibilities"] if r["id"] == responsibility_id
            )
            data["transitions"].append(intended)
            entry["transition_refs"].append(transition_id)
            entry["lifecycle_state"] = resulting_state
            if evidence_and_limits is not None:
                entry["evidence_and_limits"] = evidence_and_limits
            validate_register(data)
            # Render before committing to catch all validation/render errors.
            render_responsibility_register(data)
            render_responsibility_history(data)
            _atomic(register, json.dumps(data, indent=2) + "\n")
            status = "applied"
        _atomic(projection, render_responsibility_register(data))
        _atomic(history, render_responsibility_history(data))
        return {
            "status": status,
            "transition_id": transition_id,
            "action_authorized": False,
            "semantic_truth_established": False,
        }
