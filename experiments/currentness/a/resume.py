"""Offline, transactional register transition store; no authority is implied."""

import json
import sqlite3
from sensemaking_skills.semantic_architecture.responsibility_register import (
    validate_register,
    render_responsibility_register,
    render_responsibility_history,
)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


class Store:
    def __init__(self, path):
        self.path = str(path)
        with self.connect() as db:
            db.executescript("""CREATE TABLE IF NOT EXISTS register (singleton INTEGER PRIMARY KEY CHECK(singleton=1), body TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS actions (action_id TEXT PRIMARY KEY, request TEXT NOT NULL, result TEXT NOT NULL);""")

    def connect(self):
        return sqlite3.connect(self.path, timeout=10, isolation_level=None)

    def initialize(self, data):
        validate_register(data)
        with self.connect() as db:
            db.execute("INSERT INTO register VALUES (1, ?)", (canonical(data),))

    def read(self):
        with self.connect() as db:
            row = db.execute("SELECT body FROM register WHERE singleton=1").fetchone()
        if row is None:
            raise ValueError("register not initialized")
        return validate_register(json.loads(row[0]))

    def transition(
        self,
        action_id,
        *,
        responsibility_id,
        transition_id,
        expected_state,
        resulting_state,
        reason,
        evidence,
        authority,
        successor_links=(),
        evidence_and_limits=None,
    ):
        if not isinstance(action_id, str) or not action_id.strip():
            raise ValueError("action_id required")
        request = dict(
            responsibility_id=responsibility_id,
            transition_id=transition_id,
            expected_state=expected_state,
            resulting_state=resulting_state,
            reason=reason,
            evidence=evidence,
            authority=authority,
            successor_links=list(successor_links),
            evidence_and_limits=evidence_and_limits,
        )
        payload = canonical(request)
        db = self.connect()
        try:
            db.execute("BEGIN IMMEDIATE")
            previous = db.execute(
                "SELECT request,result FROM actions WHERE action_id=?", (action_id,)
            ).fetchone()
            if previous:
                if previous[0] != payload:
                    raise ValueError("action_id reused with different request")
                db.commit()
                return json.loads(previous[1])
            row = db.execute("SELECT body FROM register WHERE singleton=1").fetchone()
            if row is None:
                raise ValueError("register not initialized")
            data = validate_register(json.loads(row[0]))
            entry = next(
                (e for e in data["responsibilities"] if e["id"] == responsibility_id),
                None,
            )
            if entry is None:
                raise ValueError("unknown responsibility")
            if entry["lifecycle_state"] != expected_state:
                raise ValueError("stale expected state")
            tr = dict(
                id=transition_id,
                responsibility_id=responsibility_id,
                prior_state=expected_state,
                resulting_state=resulting_state,
                reason=reason,
                evidence=evidence,
                authority=authority,
                successor_links=request["successor_links"],
            )
            data["transitions"].append(tr)
            entry["transition_refs"].append(transition_id)
            entry["lifecycle_state"] = resulting_state
            if evidence_and_limits is not None:
                entry["evidence_and_limits"] = evidence_and_limits
            validate_register(data)
            result = dict(
                action_id=action_id,
                transition_id=transition_id,
                responsibility_id=responsibility_id,
                prior_state=expected_state,
                resulting_state=resulting_state,
                action_authorized=False,
                semantic_truth_established=False,
            )
            db.execute(
                "UPDATE register SET body=? WHERE singleton=1", (canonical(data),)
            )
            db.execute(
                "INSERT INTO actions VALUES (?, ?, ?)",
                (action_id, payload, canonical(result)),
            )
            db.commit()
            return result
        except BaseException:
            db.rollback()
            raise
        finally:
            db.close()

    def projections(self):
        data = self.read()
        return render_responsibility_register(data), render_responsibility_history(data)
