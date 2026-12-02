"""Literal committed workflow evidence for a verification question.

Discover existing run-step text that mentions a source file and symbol.
This is not a GitHub Actions interpreter or a test coverage analysis.
"""
from __future__ import annotations

import hashlib
import re
from pathlib import Path
from typing import Any

import yaml
from yaml.nodes import MappingNode, ScalarNode, SequenceNode

_WORKFLOW_PATH = re.compile(r"\.github/workflows/[^/]+\.ya?ml\Z")
_ASSERTION = re.compile(r"^\s*assert(?:\s|\()")
_MAX_FILES = 60
_MAX_BYTES = 512 * 1024
_MAX_TOTAL_BYTES = 4 * 1024 * 1024
_MAX_LINE_CHARS = 1000


def validate_workflow_terms(terms: tuple[str, ...]) -> None:
    if (len(terms) > 4 or len(set(terms)) != len(terms)
            or any(not isinstance(term, str) or not term.strip()
                   or len(term) > 160 or any(ord(c) < 32 or ord(c) == 127 for c in term)
                   for term in terms)):
        raise ValueError("workflow expectations accept up to four distinct nonempty literal terms (160 characters each)")


def _mapping(node: Any) -> dict[str, Any]:
    if not isinstance(node, MappingNode):
        raise ValueError("unsupported workflow mapping")
    result = {}
    for key, value in node.value:
        if not isinstance(key, ScalarNode) or key.value == "<<" or key.value in result:
            raise ValueError("ambiguous or merged workflow mapping")
        result[key.value] = value
    return result


def _scalar(node: Any) -> str | None:
    return node.value if isinstance(node, ScalarNode) else None


def scan_workflow_expectations(
    raw: bytes, path: str, *, filename: str, symbol: str,
    terms: tuple[str, ...] = (), limit: int = 50,
) -> dict[str, Any]:
    """Read source lines of recognized literal YAML run blocks only.

    Both anchor strings must occur somewhere in the same run block.
    Assertion-shaped lines and nominated text are candidate context,
    not proof that an assertion is about the symbol.
    """
    if not 1 <= limit <= 250:
        raise ValueError("workflow expectation limit must be 1..250")
    validate_workflow_terms(terms)
    if len(raw) > _MAX_BYTES:
        raise ValueError("workflow exceeds per-file byte bound")
    text = raw.decode("utf-8-sig")
    lines = text.splitlines()
    try:
        document = yaml.compose(text, Loader=yaml.BaseLoader)
    except (yaml.YAMLError, RecursionError) as exc:
        raise ValueError("workflow YAML structure is not inspectable") from exc
    jobs = _mapping(_mapping(document).get("jobs"))
    matching_steps = []
    matching_step_count = 0
    total_rows = 0
    returned_rows = 0
    unsupported = 0
    for job_id, job in jobs.items():
        try:
            job_fields = _mapping(job)
        except ValueError:
            unsupported += 1
            continue
        steps = job_fields.get("steps")
        if steps is None:
            # Reusable jobs have no local steps; their implementations are
            # beyond this literal workflow inquiry.
            if "uses" in job_fields:
                unsupported += 1
            continue
        if not isinstance(steps, SequenceNode):
            unsupported += 1
            continue
        for index, step in enumerate(steps.value, 1):
            try:
                fields = _mapping(step)
            except ValueError:
                unsupported += 1
                continue
            run = fields.get("run")
            if run is None:
                continue
            if (not isinstance(run, ScalarNode) or run.style != "|"
                    or run.start_mark.line < step.start_mark.line
                    or run.end_mark.line > step.end_mark.line
                    or step.start_mark.line < steps.start_mark.line
                    or step.end_mark.line > steps.end_mark.line):
                unsupported += 1
                continue
            # YAML marks locate the literal block; preserve the original
            # physical lines instead of interpreting shell or Python text.
            first = run.start_mark.line + 1
            last = min(run.end_mark.line, len(lines))
            block = lines[first:last]
            if not any(filename in line for line in block) or not any(symbol in line for line in block):
                continue
            matching_step_count += 1
            rows = []
            row_count = 0
            for offset, line in enumerate(block, first + 1):
                labels = []
                if filename in line:
                    labels.append("SOURCE_FILENAME_TEXT")
                if symbol in line:
                    labels.append("SYMBOL_TEXT")
                matched_terms = [term for term in terms if term in line]
                if matched_terms:
                    labels.append("NOMINATED_TEXT")
                if _ASSERTION.match(line):
                    labels.append("ASSERTION_SHAPED_TEXT")
                if not labels:
                    continue
                row_count += 1
                total_rows += 1
                if returned_rows < limit:
                    rows.append({
                        "line": offset, "text": line[:_MAX_LINE_CHARS],
                        "text_truncated": len(line) > _MAX_LINE_CHARS,
                        "match_kinds": labels, "matched_terms": matched_terms,
                        "evidence_ref": f"file:{path}:line:{offset}",
                    })
                    returned_rows += 1
            if len(matching_steps) < limit:
                matching_steps.append({
                    "job_id": job_id, "step_index": index,
                    "step_name": _scalar(fields.get("name")),
                    "run_header_line": run.start_mark.line + 1,
                    "run_last_line": last,
                    "line_count": row_count, "lines": rows,
                    "omitted_line_count": row_count - len(rows),
                    "execution_status": "NOT_RUN",
                })
    return {
        "matching_steps": matching_steps, "matching_step_count": matching_step_count,
        "matching_line_count": total_rows, "returned_line_count": returned_rows,
        "unsupported_run_or_job_count": unsupported,
        "source_sha256": hashlib.sha256(raw).hexdigest(),
    }


def build_workflow_expectations(
    root: Path, ref: str, source_path: str, symbol: str, *,
    terms: tuple[str, ...] = (), limit: int = 50,
) -> dict[str, Any]:
    """Acquire exact literal workflow blobs independently of checkout/index bytes."""
    from .source_access import committed_file_entries, committed_tree_paths, read_committed_blob

    validate_workflow_terms(terms)
    if not 1 <= limit <= 250:
        raise ValueError("workflow expectation limit must be 1..250")
    filename = source_path.rsplit("/", 1)[-1]
    if not filename.endswith(".py") or not symbol.isidentifier():
        raise ValueError("workflow expectations require a Python source filename and symbol")
    eligible = sorted(path for path in committed_tree_paths(root, ref)
                      if _WORKFLOW_PATH.fullmatch(path))
    selected = tuple(eligible[:_MAX_FILES])
    entries = committed_file_entries(root, ref, selected, literal_objects=True)
    files = []
    remaining = _MAX_TOTAL_BYTES
    remaining_rows = limit
    matching_step_count = 0
    matching_line_count = 0
    inspected = 0
    partial = len(selected) < len(eligible)
    for path in selected:
        entry = entries[path]
        row: dict[str, Any] = {"path": path, "entry": entry}
        if entry["status"] != "REGULAR_FILE" or not isinstance(entry["git_object"], str):
            row["status"] = "NOT_REGULAR_FILE"
            partial = True
        elif remaining <= 0:
            row["status"] = "TOTAL_BYTE_BOUND"
            partial = True
        else:
            try:
                raw = read_committed_blob(root, entry["git_object"], max_bytes=min(_MAX_BYTES, remaining))
                remaining -= len(raw)
                # Continue counting after display budget is exhausted. No
                # further evidence lines are retained in that case.
                result = scan_workflow_expectations(
                    raw, path, filename=filename, symbol=symbol, terms=terms,
                    limit=max(1, remaining_rows),
                )
            except (ValueError, OSError, UnicodeError, RuntimeError) as exc:
                row.update(status="NOT_INSPECTABLE", reason=str(exc)[:500])
                partial = True
            else:
                inspected += 1
                matching_step_count += result["matching_step_count"]
                matching_line_count += result["matching_line_count"]
                if remaining_rows == 0:
                    result["matching_steps"] = []
                    result["returned_line_count"] = 0
                remaining_rows -= result["returned_line_count"]
                partial |= bool(
                    result["unsupported_run_or_job_count"]
                    or result["matching_line_count"] > result["returned_line_count"]
                    or result["matching_step_count"] > len(result["matching_steps"])
                    or any(line["text_truncated"] for step in result["matching_steps"] for line in step["lines"])
                )
                row.update(status="INSPECTED_LITERAL_RUN_BLOCKS", **result)
        files.append(row)
    return {
        "source_basis": "LITERAL_COMMITTED_GIT_BLOBS", "target_ref": ref,
        "source_path": source_path, "filename_anchor": filename, "symbol_anchor": symbol,
        "nominated_terms": list(terms),
        "workflow_count": len(eligible), "selected_count": len(selected),
        "inspected_count": inspected, "matching_step_count": matching_step_count,
        "matching_line_count": matching_line_count, "returned_line_count": limit - remaining_rows,
        "files": files, "partial": partial, "execution_status": "NOT_RUN",
        "coverage_established": False, "action_authorized": False,
        "limits": [
            "Case-sensitive literal filename and symbol co-occurrence within one recognized YAML run block, not verified semantic reference or test coverage.",
            "Physical assertion-shaped lines and optional nominated text within a matching block may be unrelated, comments, strings or nonexecuted code. Read the original step and judge applicability.",
            "Only literal block-style run steps in local GitHub workflow files are inspected; inline/folded run values, reusable jobs, composite actions, external scripts, aliases outside local step marks and runtime expansion are not assessed.",
            "Literal committed workflow blobs are separate evidence from the existing checkout-backed verification plan. No workflow, test or target code is executed.",
            "At most 60 workflows, 512 KiB each and 4 MiB acquired in total; requested line limit is shared across files, each returned line at most 1000 characters. Missing or omitted evidence is not absence.",
        ],
    }
