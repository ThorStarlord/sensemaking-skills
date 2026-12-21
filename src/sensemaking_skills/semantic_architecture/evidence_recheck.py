"""Which reviewed records cite evidence that has changed since they were written.

Computed from committed Git objects only: no index, no working-tree bytes and no
earlier revision supplied by the caller. A record's baseline is the commit that
gave it its current authored content. Results describe cited bytes. They never
establish that a record is true, false or out of date.
"""
from __future__ import annotations

import difflib
import json
import re
from pathlib import Path
from typing import Any

from .committed_source import _git
from .continuity import PROFILE
from .source_access import (
    _local_evidence_path, history_has_graft_override, require_unredirected_git_environment,
    resolve_workspace_commit, workspace_checkout_root,
)

PACK_DIR = ".sensemaking/knowledge/"
# Most to least deserving of a reread. A record takes its most urgent source status.
STATUSES = (
    "source_missing",     # a cited path no longer exists
    "anchor_lost",        # the quoted text or cited line no longer appears in the file
    "source_changed",     # the file changed and no cited passage settles whether it matters
    "not_assessed",       # at least one citation could not be compared
    "anchor_intact",      # every cited passage is still present; its file may have changed
    "unchanged",          # every cited file has the same bytes
)
REREAD_FIRST = STATUSES[:2]
_GIT_REF = re.compile(r"git:([0-9a-f]{40}):(.+):line:(\d+)")
_LINE_REF = re.compile(r"file:([^#]+):line:(\d+)")
LIMITS = [
    "Statuses describe cited bytes, not truth: unchanged evidence does not confirm a record "
    "and changed evidence does not refute it.",
    "Changes to files a record does not cite are invisible here.",
    "Only claims are checked; citations on relations between records are not.",
    "Editing, moving or restoring a record resets the baseline its plain file citations are compared with.",
]


def _batch(root: Path, names: list[str], *, contents: bool) -> dict[str, tuple[str, str, bytes] | None]:
    """Resolve object names in one Git process; None means Git reported it missing."""
    if not names:
        return {}
    out = _git(root, "--no-replace-objects", "cat-file", "--batch" if contents else "--batch-check",
               stdin="\n".join(names).encode("utf-8") + b"\n")
    found: dict[str, tuple[str, str, bytes] | None] = {}
    position = 0
    for name in names:
        end = out.index(b"\n", position)
        header = out[position:end].split(b" ")
        position = end + 1
        # "<oid> <type> <size>"; anything else is "<name> missing" (the name may hold spaces).
        if (len(header) != 3 or not re.fullmatch(rb"[0-9a-f]{40}", header[0])
                or not header[2].isdigit()):
            found[name] = None
            continue
        data = b""
        if contents:
            size = int(header[2])
            data = out[position:position + size]
            position += size + 1
        found[name] = (header[0].decode(), header[1].decode(), data)
    return found


def _records(raw: bytes) -> dict[str, dict]:
    """Authored claims by ID, or ValueError when the pack is not readable as a pack."""
    data = json.loads(raw.decode("utf-8"))
    claims = data["claims"] if isinstance(data, dict) and isinstance(data.get("claims"), list) else None
    if claims is None or any(not isinstance(c, dict) or not isinstance(c.get("id"), str) for c in claims):
        raise ValueError("not an authored knowledge pack")
    records = {claim["id"]: claim for claim in claims}
    if len(records) != len(claims):
        raise ValueError("duplicate claim IDs")
    return records


def _profile(claim: dict) -> dict | None:
    attributes = claim.get("attributes") or {}
    profile = attributes.get(PROFILE) if isinstance(attributes, dict) else None
    return profile if isinstance(profile, dict) else None


def _superseded(claims: dict[str, dict], relations: list) -> set[str]:
    old = {r["object"] for r in relations if isinstance(r, dict)
           and r.get("predicate") == "supersedes" and isinstance(r.get("object"), str)}
    for claim in claims.values():
        profile = _profile(claim) or {}
        old |= {v for v in (profile.get("previous_state"), profile.get("revises")) if isinstance(v, str)}
    return {identifier for identifier in claims if identifier in old}


def _comparable(path: object) -> bool:
    """A literal repository path Git can look up; a bad one must not abort the whole check."""
    if not isinstance(path, str) or any(part in ("", ".", "..") for part in path.split("/")):
        return False
    return "\\" not in path and not any(ord(ch) < 32 or 0xD800 <= ord(ch) <= 0xDFFF for ch in path)


def _squash(text: str) -> str:
    return " ".join(text.split())


def _citations(claim: dict) -> list[dict]:
    """Every citation as {path, anchor?, revision?, line?}; anchor is text known at authoring."""
    attributes = claim.get("attributes") or {}
    cited: list[dict] = []
    if not isinstance(attributes, dict):
        raise TypeError("attributes must be an object")
    profile = attributes.get(PROFILE)
    pinned: set[tuple[str, int]] = set()
    if isinstance(profile, dict):
        for pin in profile.get("sources", []):
            if not isinstance(pin["quote"], str):
                raise TypeError("a pinned quote must be text")
            cited.append({"path": pin["path"], "anchor": pin["quote"], "revision": pin.get("revision")})
            pinned.add((pin["path"], pin["line"]))
    for ref in claim.get("evidence_refs") or []:
        git_ref, line_ref = _GIT_REF.fullmatch(ref), _LINE_REF.fullmatch(ref)
        if git_ref:
            revision, path, line = git_ref[1], git_ref[2], int(git_ref[3])
            if (path, line) not in pinned:
                cited.append({"path": path, "line": line, "revision": revision})
        elif line_ref:
            if (line_ref[1], int(line_ref[2])) not in pinned:
                cited.append({"path": line_ref[1], "line": int(line_ref[2])})
        elif _local_evidence_path(ref):
            cited.append({"path": _local_evidence_path(ref)})
        else:
            cited.append({"path": None, "reference": ref})
    whole_file = list(attributes.get("owned_paths") or [])
    if claim.get("authority_kind") in {"policy", "code", "test"}:
        whole_file.append(claim.get("authority_ref"))
    seen = {c["path"] for c in cited}
    cited += [{"path": p} for p in dict.fromkeys(whole_file) if isinstance(p, str) and p not in seen]
    return cited


def _baselines(root: Path, sha: str, packs: list[str]) -> tuple[dict, dict, dict]:
    """Current records per pack and the commit that last gave each its content.

    Follows every parent that already holds an identical record, so merges do not
    move a baseline; if branches wrote it separately, the earliest listed wins.
    A baseline is None (unknown) at the edge of a shallow clone, or where an
    earlier version of the pack cannot be read.
    """
    shallow = _git(root, "rev-parse", "--is-shallow-repository").strip() != b"false"
    parents: dict[str, list[str]] = {}
    log = _git(root, "--no-replace-objects", "log", "--no-show-signature", "--topo-order",
               "--parents", "--format=%H %P", sha, "--", PACK_DIR)
    for line in log.decode("ascii").splitlines():
        commit, *rest = line.split()
        parents[commit] = rest
    head = next(iter(parents), None)
    order = {commit: index for index, commit in enumerate(parents)}
    listing = _batch(root, [f"{c}:{p}" for c in parents for p in packs], contents=False)
    blob = {key: value[0] for key, value in listing.items() if value and value[1] == "blob"}
    loaded = _batch(root, sorted(set(blob.values())), contents=True)
    parsed: dict[str, dict[str, dict]] = {}
    invalid: dict[str, str] = {}
    for oid, entry in loaded.items():
        try:
            parsed[oid] = _records(entry[2] if entry else b"")
        except (ValueError, KeyError, TypeError) as exc:
            parsed[oid], invalid[oid] = {}, str(exc)[:200]
    current: dict[str, dict[str, dict]] = {}
    unreadable: dict[str, str] = {}
    baseline: dict[tuple[str, str], str | None] = {}
    for pack in packs:
        oid = blob.get(f"{head}:{pack}")
        if oid is None or oid in invalid:
            unreadable[pack] = invalid.get(oid, "pack history is unavailable") if oid else "pack history is unavailable"
            continue
        current[pack] = parsed[oid]
        for identifier, record in parsed[oid].items():
            pending, visited, origins, unknown = [head], {head}, [], False
            while pending:
                commit = pending.pop()
                before = {p: blob.get(f"{p}:{pack}", "") for p in parents.get(commit, [])}
                same = [p for p, old in before.items() if parsed.get(old, {}).get(identifier) == record]
                if not same:
                    origins.append(commit)
                    unknown |= any(old in invalid for old in before.values())
                    unknown |= shallow and not before
                pending += [p for p in same if p not in visited]
                visited.update(same)
            baseline[pack, identifier] = None if unknown else max(origins, key=order.__getitem__)
    return current, baseline, unreadable


def _nearest(anchor: str, text: str) -> str | None:
    """Closest current line, as a reading aid. It is not a claim that the text moved there."""
    first = _squash(anchor)[:300]
    lines = [_squash(line)[:300] for line in text.splitlines() if line.strip()]
    match = difflib.get_close_matches(first, lines, n=1, cutoff=0.6)
    return match[0] if match else None


def recheck_evidence(repo: Path, ref: str = "HEAD", *, paths: tuple[str, ...] = ()) -> dict[str, Any]:
    """Compare every current record's citations with the committed sources at ``ref``."""
    require_unredirected_git_environment("evidence recheck")
    root = workspace_checkout_root(repo)
    if history_has_graft_override(root):
        raise ValueError("evidence recheck needs original history; remove the Git graft override")
    sha = resolve_workspace_commit(root, ref, literal_objects=True)
    listed = _git(root, "--no-replace-objects", "ls-tree", "-r", "-z", "--name-only", sha, "--", PACK_DIR)
    packs = [p for p in listed.decode("utf-8", "surrogateescape").split("\0") if p.endswith(".json")]
    odd = [p for p in packs if not _comparable(p)]
    packs = [p for p in packs if _comparable(p)]
    current, baseline, unreadable = _baselines(root, sha, packs) if packs else ({}, {}, {})
    unreadable.update({ascii(p): "unsupported pack path" for p in odd})

    every = {i: r for records in current.values() for i, r in records.items()}
    relations: list = []
    for entry in _batch(root, [f"{sha}:{p}" for p in current], contents=True).values():
        relations += (json.loads(entry[2]).get("relations") or []) if entry else []
    superseded = _superseded(every, relations)

    rows = []
    for pack, records in current.items():
        for identifier, record in records.items():
            if identifier in superseded:
                continue
            try:
                cited = _citations(record)
            except (KeyError, TypeError, AttributeError):
                unreadable[f"{pack}#{identifier}"] = "citations are malformed"
                continue
            if not paths or any(c["path"] in paths for c in cited):
                rows.append((pack, identifier, record, baseline[pack, identifier], cited))

    wanted: set[str] = set()
    for _, _, _, base, cited in rows:
        for c in cited:
            if _comparable(c["path"]):
                c["old"] = c.get("revision") or base
                wanted.add(f"{sha}:{c['path']}")
                if c["old"]:
                    wanted.add(f"{c['old']}:{c['path']}")
    objects = _batch(root, sorted(wanted), contents=False)

    def oid(commit: str | None, path: str) -> str | None:
        entry = objects.get(f"{commit}:{path}") if commit else None
        return entry[0] if entry and entry[1] == "blob" else None

    needed = {
        o for _, _, _, _, cited in rows for c in cited if _comparable(c["path"]) and ("anchor" in c or "line" in c)
        for o in (oid(sha, c["path"]), oid(c["old"], c["path"])) if o
    }
    text = {o: e[2].decode("utf-8", "replace").replace("\r\n", "\n")
            for o, e in _batch(root, sorted(needed), contents=True).items() if e}

    def assess(c: dict) -> dict:
        path = c["path"]
        if not _comparable(path):
            return {"source": c.get("reference") or ascii(path), "status": "not_assessed",
                    "reason": "not a local file citation"}
        if (entry := objects.get(f"{sha}:{path}")) and entry[1] != "blob":
            return {"source": path, "status": "not_assessed", "reason": "not a regular file"}
        row: dict[str, Any] = {"source": path}
        now, old = oid(sha, path), oid(c["old"], path)
        if now is None:
            return {**row, "status": "source_missing"}
        anchor = c.get("anchor")
        if anchor is None:
            if old is None:
                reason = ("record history is outside this shallow clone" if c["old"] is None
                          else "source or revision unavailable where the record was written")
                return {**row, "status": "not_assessed", "reason": reason}
            lines = text[old].split("\n") if "line" in c else []
            if "line" in c and not 0 < c["line"] <= len(lines):
                return {**row, "status": "not_assessed", "reason": f"line {c['line']} did not exist"}
            if now == old:
                return {**row, "status": "unchanged"}
            if "line" in c:
                line = _squash(lines[c["line"] - 1])
                # A blank or punctuation-only line identifies nothing; compare the file instead.
                anchor = line if sum(ch.isalnum() for ch in line) >= 8 else None
            if anchor is None:
                return {**row, "status": "source_changed"}
            copies = [_squash(x) for x in text[now].split("\n")].count(anchor)
            if 0 < copies < [_squash(x) for x in lines].count(anchor):
                return {**row, "status": "source_changed",
                        "reason": "one of several identical lines is gone; it may be the cited one"}
            kept = copies > 0
        else:
            # Re-wrapping a paragraph is not a change to what it says.
            quote, whole = _squash(anchor), _squash(text[now])
            kept = quote in whole
            edges = (r"(?<!\w)" if quote[:1].isalnum() else "", r"(?!\w)" if quote[-1:].isalnum() else "")
            if kept and now != old and not re.search(edges[0] + re.escape(quote) + edges[1], whole):
                return {**row, "status": "source_changed",
                        "reason": "the quoted text now appears only inside a longer word or number"}
            if kept and now == old:
                return {**row, "status": "unchanged"}
        if kept:
            return {**row, "status": "anchor_intact"}
        row |= {"status": "anchor_lost", "cited_text": anchor}
        nearest = _nearest(anchor, text[now])
        return {**row, "nearest_current_line": nearest} if nearest else row

    cited_paths = {c["path"] for _, _, _, _, cited in rows for c in cited}
    uncited = [p for p in dict.fromkeys(paths) if p not in cited_paths]
    in_tree = _batch(root, [f"{sha}:{p}" for p in uncited if _comparable(p)], contents=False)
    totals = dict.fromkeys(STATUSES, 0)
    results = []
    for pack, identifier, record, base, cited in rows:
        sources = [assess(c) for c in cited]
        status = min((s["status"] for s in sources), key=STATUSES.index, default="not_assessed")
        totals[status] += 1
        results.append({
            "id": identifier, "kind": record.get("kind"), "statement": record.get("statement"),
            "status": status, "pack": pack, "written_at": base,
            "sources": sorted(sources, key=lambda s: (STATUSES.index(s["status"]), s["source"])),
        })
    results.sort(key=lambda r: (STATUSES.index(r["status"]), r["id"]))
    return {
        "code": "KNOWLEDGE_EVIDENCE_RECHECKED", "ref": sha, "paths": list(paths),
        "paths_cited_by_no_record": {
            p: "FILE_EXISTS" if in_tree.get(f"{sha}:{p}") else "NOT_FOUND_AT_REF" for p in uncited},
        "records_checked": len(results), "superseded_records_skipped": len(superseded),
        "totals": totals, "records": results, "unreadable": unreadable, "limits": LIMITS,
        "semantic_truth_established": False, "action_authorized": False,
    }


def _plain(value: object, width: int = 240) -> str:
    text = _squash(str(value))
    text = text if len(text) <= width else text[:width - 3] + "..."
    return text.encode("ascii", "backslashreplace").decode("ascii")


def render_recheck(payload: dict[str, Any]) -> str:
    """ASCII text for a person or agent deciding what to reread."""
    totals = payload["totals"]
    scope = " citing " + ", ".join(map(_plain, payload["paths"])) if payload["paths"] else ""
    lines = [f"{payload['records_checked']} current records{scope} checked at {payload['ref'][:12]}"]
    lines += [f"  {totals[s]:>4}  {s}" for s in STATUSES if totals[s]]
    for record in payload["records"]:
        lines += ["", f"[{record['status']}] {_plain(record['id'])}", f"  {_plain(record['statement'])}"]
        for source in record["sources"]:
            if source["status"] in {"unchanged", "anchor_intact"}:
                continue
            reason = f" ({source['reason']})" if "reason" in source else ""
            lines.append(f"  - {_plain(source['source'])}: {source['status']}{reason}")
            if "cited_text" in source:
                lines.append(f"      cited: {_plain(source['cited_text'], 160)}")
            if "nearest_current_line" in source:
                lines.append(f"      now, nearest: {_plain(source['nearest_current_line'], 160)}")
    if payload.get("records_omitted"):
        lines += ["", f"{payload['records_omitted']} more records not listed. {payload['omitted_hint']}"]
    for path, state in payload["paths_cited_by_no_record"].items():
        note = "" if state == "FILE_EXISTS" else " (no such path at this revision; check the spelling)"
        lines.append(f"No current record cites {_plain(path)}{note}")
    for where, reason in payload["unreadable"].items():
        lines.append(f"NOT READ {_plain(where)}: {_plain(reason)}")
    lines += ["", "Reread the source before relying on a listed record. " + " ".join(payload["limits"])]
    return "\n".join(lines)
