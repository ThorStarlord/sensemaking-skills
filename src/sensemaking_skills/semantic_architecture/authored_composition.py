"""Record-preserving composition of an explicitly authored joint knowledge pack.

The joint bytes are supplied by the agent. No meaning, compatibility, or
admission is inferred from matching authored fields.
"""
from __future__ import annotations

import json
from typing import Any

from .knowledge import AUTHORED_SCHEMA_VERSIONS, ID_PATTERN


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON object key in shared knowledge pack")
        result[key] = value
    return result


def _nonfinite(token):
    raise ValueError(f"non-finite JSON number in shared knowledge pack: {token}")


def _freeze(value):
    # Preserve types, array order and decimal tokens; neither Python bool/int
    # equality nor rounded floating-point equality may erase a changed field.
    if isinstance(value, dict):
        return ("object", tuple((k, _freeze(v)) for k, v in sorted(value.items())))
    if isinstance(value, list):
        return ("array", tuple(_freeze(v) for v in value))
    return (type(value).__name__, value)


def _records(raw: bytes) -> tuple[int, dict]:
    try:
        data = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_object,
                          parse_float=lambda text: ("decimal-token", text),
                          parse_constant=_nonfinite)
        if (not isinstance(data, dict) or set(data) != {"schema_version", "claims", "relations"}
                or type(data["schema_version"]) is not int
                or data["schema_version"] not in AUTHORED_SCHEMA_VERSIONS):
            raise ValueError("invalid shared knowledge pack envelope")
        records = {}
        for field, kind, cap in (("claims", "claim", 500), ("relations", "relation", 1000)):
            values = data[field]
            if not isinstance(values, list) or len(values) > cap:
                raise ValueError("invalid or oversized shared knowledge record set")
            for row in values:
                identifier = row.get("id") if isinstance(row, dict) else None
                if not isinstance(identifier, str) or not ID_PATTERN.fullmatch(identifier):
                    raise ValueError("invalid shared knowledge record identity")
                key = (kind, identifier)
                if key in records:
                    raise ValueError("duplicate shared knowledge record identity")
                records[key] = _freeze(row)
        return data["schema_version"], records
    except (UnicodeError, RecursionError) as exc:
        raise ValueError("unreadable shared knowledge pack") from exc


def verify_record_composition(base: bytes | None, left: bytes, right: bytes,
                              joint: bytes, *, limit: int) -> dict[str, Any]:
    """Require all nonconflicting record changes and unchanged BASE records.

    Joint-only new IDs are explicitly authored synthesis, never generated here.
    Conflicting edits of the same identity require a different authored design;
    this conservative operation refuses to select a version or drop a record.
    """
    if not 1 <= limit <= 100:
        raise ValueError("record composition requires limit 1..100")
    version, a = _records(left)
    version_b, b = _records(right)
    version_j, j = _records(joint)
    version_base, original = _records(base) if base is not None else (version, {})
    if not version == version_b == version_j == version_base:
        raise ValueError("shared knowledge composition requires unchanged schema version")
    rows = []
    counts = {"A": 0, "B": 0, "BOTH": 0, "JOINT_AUTHORED": 0, "UNCHANGED_BASE": 0}
    for key in sorted(set(original) | set(a) | set(b)):
        prior, av, bv = original.get(key), a.get(key), b.get(key)
        changed_a, changed_b = av != prior, bv != prior
        if changed_a and changed_b and av != bv:
            raise ValueError(f"conflicting shared knowledge record edits: {key[0]} {key[1]}")
        wanted = av if changed_a else bv
        if j.get(key) != wanted:
            raise ValueError(f"joint pack does not preserve required record: {key[0]} {key[1]}")
        origin = ("BOTH" if changed_a and changed_b else "A" if changed_a else
                  "B" if changed_b else "UNCHANGED_BASE")
        counts[origin] += 1
        if origin != "UNCHANGED_BASE":
            rows.append({"kind": key[0], "id": key[1], "origin": origin,
                         "change": "REMOVED" if wanted is None else "ADDED" if prior is None else "MODIFIED"})
    for key in sorted(set(j) - set(original) - set(a) - set(b)):
        counts["JOINT_AUTHORED"] += 1
        rows.append({"kind": key[0], "id": key[1], "origin": "JOINT_AUTHORED", "change": "ADDED"})
    if not counts["A"] or not counts["B"]:
        raise ValueError("shared knowledge composition requires an exclusive record change from each component")
    return {"status": "RECORD_FIELDS_PRESERVED", "schema_version": version,
            "counts": counts, "record_changes": rows[:limit],
            "record_changes_omitted": max(0, len(rows) - limit),
            "semantic_preservation_established": False}
