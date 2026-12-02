"""Construct a detached candidate intervention from explicit captured draft bytes.

No target code runs, no active index or reviewed pack is modified, and the
ordinary committed review/build remains the admission boundary.
"""
from __future__ import annotations

import hashlib
import os
import re
import tempfile
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator

from .patch_rehearsal import (
    _MAX_FILES, _MAX_PATCH_BYTES, _CLAIM_OVERLAY_FILE_LIMIT, _check_candidate_filters,
    _read_patch,
    _new_file_path, _require_unredirected_git_environment, _staged_text_patch,
    _verify_staged_scope, rehearse_patch,
)
from .semantic_architecture.knowledge_architecture import is_repository_file_path
from .semantic_architecture.source_access import (
    committed_regular_file_status, contained_producer_path, _source,
    temporary_commit_checkout, verified_tracked_sources,
)
from .semantic_architecture.worktree_context import (
    changed_paths_since_indexed_ref, guarded_git_text,
)
from .semantic_architecture.source_access import (
    workspace_checkout_root as _checkout_root, resolve_workspace_commit as _resolve_commit,
    validate_workspace_ref as _validate_ref_text,
)


def _literal_path(path: str) -> bool:
    return (
        is_repository_file_path(path)
        and not any(ord(c) < 32 or ord(c) == 127 or c in "#:" for c in path)
        and not any(part.casefold() in {".git", ".gitattributes", ".gitmodules"}
                    for part in path.split("/"))
    )


def _is_pack(path: str) -> bool:
    parts = path.split("/")
    return len(parts) == 3 and parts[:2] == [".sensemaking", "knowledge"] and parts[-1].endswith(".json")


def _draft_operand(path: str) -> bool:
    parts = path.split("/")
    return (len(parts) == 3
            and parts[:2] in ([".sensemaking", "proposals"], ["artifacts", "history"])
            and parts[-1].endswith(".json"))


def _read_text(path: Path) -> bytes:
    with path.open("rb") as stream:
        raw = stream.read(_CLAIM_OVERLAY_FILE_LIMIT + 1)
    if len(raw) > _CLAIM_OVERLAY_FILE_LIMIT or b"\0" in raw:
        raise ValueError("candidate input exceeds the text file bound or contains NUL")
    raw.decode("utf-8")
    return raw


def _external_output(root: Path, output_path: Path) -> Path:
    supplied = output_path.expanduser()
    if supplied.suffix != ".patch" or supplied.exists() or supplied.is_symlink():
        raise ValueError("output must be a new exclusive .patch file")
    parent = supplied.parent.resolve(strict=True)
    if not parent.is_dir():
        raise ValueError("output parent must be an existing directory")
    output = parent / supplied.name
    common = Path(guarded_git_text(
        root, "rev-parse", "--path-format=absolute", "--git-common-dir",
    ).strip()).resolve()
    git_dir = Path(guarded_git_text(root, "rev-parse", "--absolute-git-dir").strip()).resolve()
    if (output.is_relative_to(root) or output.is_relative_to(common)
            or output.is_relative_to(git_dir)):
        raise ValueError("candidate output must be outside the target checkout and Git metadata")
    return output


def _write_exclusive_patch(root: Path, output: Path, patch: bytes) -> Path:
    output = _external_output(root, output)
    fd = os.open(output, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(patch)
    except OSError:
        output.unlink(missing_ok=True)
        raise
    return output


@contextmanager
def _prepare_mapped_intervention(
    root: Path, sha: str, mappings: tuple[str, ...], *,
    composition_paths: tuple[str, ...] = (), require_knowledge: bool = True,
) -> Iterator[tuple[Path, bytes, list[dict[str, Any]], tuple[str, ...], set[str]]]:
    """Prepare explicit working operands privately; never publish a component.

    The caller owns independent rehearsal and the publication decision.
    """
    if not 1 <= len(mappings) <= _MAX_FILES:
        raise ValueError("intervention construction requires 1..8 explicit source#destination mappings")
    operands: dict[str, tuple[str, bytes]] = {}
    for mapping in mappings:
        source, separator, destination = mapping.partition("#")
        if not separator or not _literal_path(source) or not _literal_path(destination):
            raise ValueError("each --file requires literal repository-relative source#destination")
        if any(path.casefold() == destination.casefold() for path in operands):
            raise ValueError("duplicate or case-ambiguous candidate destination")
        in_knowledge = destination.casefold().startswith(".sensemaking/knowledge/")
        if in_knowledge and (not _is_pack(destination) or not _draft_operand(source)):
            raise ValueError("knowledge destinations require a direct detached JSON draft source")
        if source.casefold().startswith(".sensemaking/knowledge/"):
            raise ValueError("read detached drafts, not active knowledge packs, as candidate inputs")
        path, _ = contained_producer_path(root, source, existing=True)
        operands[destination] = (source, _read_text(path))
    paths = sorted(operands)
    packs = tuple(path for path in paths if _is_pack(path))
    if require_knowledge and not packs:
        raise ValueError("intervention construction requires at least one explicit knowledge destination")
    if composition_paths and (
        len(packs) < 2 or len(set(composition_paths)) != len(composition_paths)
        or not set(composition_paths) < set(paths)
        or not set(composition_paths).intersection(packs)
        or not set(packs) - set(composition_paths)
    ):
        raise ValueError("composition requires a distinct changed-path partition and a pack on each side")

    inputs = []
    added = set()
    with temporary_commit_checkout(root, sha) as checkout:
        checkout, tracked = verified_tracked_sources(checkout, sha)
        _check_candidate_filters(checkout, paths)
        # Establish all BASE operands and path safety before writing any bytes.
        for destination in paths:
            source, raw = operands[destination]
            status = committed_regular_file_status(checkout, sha, destination)
            if status == "ABSENT_FROM_TREE":
                _new_file_path(checkout, destination)
                previous = None
                added.add(destination)
            elif status == "REGULAR_FILE":
                previous = _read_text(_source(checkout, tracked, destination))
            else:
                raise ValueError("candidate destination is not a regular BASE file")
            if previous == raw:
                raise ValueError(f"candidate mapping has no byte change: {destination}")
            inputs.append({
                "source": source, "destination": destination,
                "before_sha256": hashlib.sha256(previous).hexdigest() if previous is not None else None,
                "candidate_sha256": hashlib.sha256(raw).hexdigest(),
                "change_kind": "ADDED" if previous is None else "MODIFIED",
            })
        for destination, (_, raw) in operands.items():
            path = checkout / destination
            if destination in added:
                with path.open("xb") as stream:
                    stream.write(raw)
                path.chmod(0o644)
            else:
                path.write_bytes(raw)
        # This is the explicitly owned disposable index, not the active one.
        # The guarded Git invocation disables external filters, hooks and fsmonitor.
        guarded_git_text(checkout, "--literal-pathspecs", "add", "--force", "--", *paths)
        changes = changed_paths_since_indexed_ref(checkout, sha)
        if (changes["paths"] != frozenset(paths)
                or changes["staged"] != frozenset(paths)
                or changes["unstaged"] or changes["untracked"]):
            raise ValueError("constructed disposable overlay differs from explicit destination scope")
        _verify_staged_scope(checkout, sha, paths, added)
        for destination, (_, raw) in operands.items():
            staged = guarded_git_text(checkout, "show", f":{destination}", errors="strict").encode("utf-8")
            if staged != raw or (checkout / destination).read_bytes() != raw:
                raise ValueError(f"staging transformed candidate bytes: {destination}")
        patch = _staged_text_patch(checkout, sha, paths)
        scratch = checkout.parent / "intervention.patch"
        with scratch.open("xb") as stream:
            stream.write(patch)
        yield scratch, patch, inputs, packs, added


def construct_knowledge_intervention(
    *, repo: str | Path, ref: str, mappings: tuple[str, ...],
    output_path: str | Path, composition_paths: tuple[str, ...] = (),
    limit: int = 25,
) -> dict[str, Any]:
    """Capture explicit files, generate a Git patch, and publish only a draft."""
    _require_unredirected_git_environment()
    if not 1 <= limit <= 100:
        raise ValueError("intervention construction requires limit 1..100")
    if not 1 <= len(mappings) <= _MAX_FILES:
        raise ValueError("intervention construction requires 1..8 explicit source#destination mappings")
    _validate_ref_text(ref)
    root = _checkout_root(Path(repo).expanduser().resolve())
    sha = _resolve_commit(root, ref)
    output = _external_output(root, Path(output_path))
    with _prepare_mapped_intervention(
        root, sha, mappings, composition_paths=composition_paths,
    ) as (scratch, patch, inputs, packs, added):
        paths = sorted(item["destination"] for item in inputs)
        args: dict[str, Any] = (
            {"knowledge_pack_set": packs, "knowledge_composition_paths": composition_paths}
            if len(packs) > 1 else
            {"knowledge_proposal" if packs[0] in added else "knowledge_update": packs[0]}
        )
        rehearsal = rehearse_patch(repo=root, ref=sha, patch_file=scratch, limit=limit, **args)
        actual = {row["path"]: row for row in rehearsal["files"]}
        if (rehearsal["base_ref"] != sha or set(actual) != set(paths)
                or rehearsal["patch_sha256"] != hashlib.sha256(patch).hexdigest()
                or rehearsal["patched_bytes_indexed"] or rehearsal["action_authorized"]
                or rehearsal["target_code_executed"]
                or any(actual[item["destination"]]["before_sha256"] != item["before_sha256"]
                       or actual[item["destination"]]["after_sha256"] != item["candidate_sha256"]
                       for item in inputs)):
            raise ValueError("rehearsal did not preserve constructed operand identity")
        validation = (rehearsal["candidate_knowledge_set"] if len(packs) > 1
                      else rehearsal["candidate_knowledge"])
    written = validation["status"] == "MECHANICALLY_VALID"
    if composition_paths:
        written = written and rehearsal["candidate_knowledge_composition"]["all_source_versions_verified"]
    if written:
        # Recheck exclusivity and containment before publication. No overwrite.
        output = _write_exclusive_patch(root, output, patch)
    return {
        "code": "SEMANTIC_KNOWLEDGE_INTERVENTION_DRAFT",
        "status": "DRAFT_WRITTEN" if written else "NOT_WRITTEN",
        "base_ref": sha, "inputs": inputs, "knowledge_packs": list(packs),
        "patch_sha256": hashlib.sha256(patch).hexdigest(), "patch_bytes": len(patch),
        "output": str(output) if written else None,
        "preflight_status": validation["status"],
        "rehearsal": rehearsal,
        "active_checkout_changed": False, "inside_active_knowledge": False,
        "candidate_bytes_indexed": False, "semantic_truth_established": False,
        "action_authorized": False,
        "limits": [
            "Input bytes are explicitly nominated working files captured once; they are not inferred changes or committed evidence.",
            "Only new or modified regular UTF-8 files within existing BASE directories and the ordinary rehearsal bounds are supported.",
            "The patch is an unreviewed candidate outside the target checkout. Mechanical validity is not semantic acceptance, runtime correctness or build equivalence.",
            "Git candidate objects may remain in the shared object store; the temporary worktree is not a security sandbox.",
            "No application, staging, reviewed admission, commit, merge or release of the active target is authorized. Recheck exact BASE, sources and review before applying.",
        ],
    }


def compose_interventions(
    *, repo: str | Path, ref: str, output_path: str | Path,
    patch_a: str | Path | None = None, patch_b: str | Path | None = None,
    mappings_a: tuple[str, ...] = (), mappings_b: tuple[str, ...] = (),
    knowledge_packs_a: tuple[str, ...] = (),
    knowledge_packs_b: tuple[str, ...] = (), limit: int = 25,
    call_contract_focuses: tuple[str, ...] = (),
    include_unchanged_contract_consumers: bool = False,
) -> dict[str, Any]:
    """Construct a third candidate from two explicitly complementary patches.

    This is a disjoint-file union, not an automatic merge of alternatives.
    An independently incomplete knowledge proposal can become admissible
    in a joint configuration; no side's preflight is inherited by the union.
    """
    _require_unredirected_git_environment()
    if not re.fullmatch(r"[0-9a-f]{40}", ref):
        raise ValueError("intervention composition requires an exact committed BASE SHA")
    if not 1 <= limit <= 100:
        raise ValueError("intervention composition requires limit 1..100")
    if include_unchanged_contract_consumers and not call_contract_focuses:
        raise ValueError("unchanged contract consumers require contract nominations")
    root = _checkout_root(Path(repo).expanduser().resolve())
    sha = _resolve_commit(root, ref)
    if sha != ref:
        raise ValueError("intervention composition BASE identity disagrees")
    output = _external_output(root, Path(output_path))

    # A side may be an existing patch or explicitly captured working drafts.
    # Mapped pack destinations are their own nominations; never infer them
    # from a user-supplied patch, and never publish an incomplete component.
    for patch, mappings, nominated in (
        (patch_a, mappings_a, knowledge_packs_a),
        (patch_b, mappings_b, knowledge_packs_b),
    ):
        if (patch is not None) == bool(mappings):
            raise ValueError("each composition side requires exactly one patch or explicit file mappings")
        if mappings and nominated:
            raise ValueError("mapped composition sides derive pack nominations from their destinations")

    def prepare(
        patch: str | Path | None, mappings: tuple[str, ...], nominated: tuple[str, ...],
    ) -> tuple[bytes, list[dict[str, Any]] | None, tuple[str, ...]]:
        if patch is not None:
            return _read_patch(Path(patch).expanduser()), None, nominated
        with _prepare_mapped_intervention(root, sha, mappings, require_knowledge=False) as prepared:
            _, raw, inputs, selected, _ = prepared
            return raw, inputs, selected

    left, inputs_a, knowledge_packs_a = prepare(patch_a, mappings_a, knowledge_packs_a)
    right, inputs_b, knowledge_packs_b = prepare(patch_b, mappings_b, knowledge_packs_b)
    packs = knowledge_packs_a + knowledge_packs_b
    if (len(packs) > _MAX_FILES
            or len({path.casefold() for path in packs}) != len(packs)
            or any(not _literal_path(path) or not _is_pack(path) for path in packs)):
        raise ValueError("composition requires distinct explicit direct knowledge packs")

    def mode(selected: tuple[str, ...]) -> dict[str, Any]:
        # Even source-only components use structural admission so that an
        # undeclared knowledge modification cannot enter the union.
        if not selected:
            return {"allow_source_additions": True}
        if len(selected) > 1:
            return {"knowledge_pack_set": selected}
        status = committed_regular_file_status(root, sha, selected[0])
        if status == "ABSENT_FROM_TREE":
            return {"knowledge_proposal": selected[0]}
        if status == "REGULAR_FILE":
            return {"knowledge_update": selected[0]}
        raise ValueError("nominated knowledge pack is not an absent or regular BASE file")

    if left == right:
        raise ValueError("composition requires two distinct patches")
    # Preserve the captured patch bytes; only a separating newline may be
    # supplied. Git and exact source fingerprints, not diff concatenation,
    # establish the meaning of the resulting candidate.
    combined = left + (b"" if left.endswith(b"\n") else b"\n") + right
    if len(combined) > _MAX_PATCH_BYTES:
        raise ValueError("combined patch exceeds the 256 KiB bound")

    def verified_files(report: dict, raw: bytes) -> dict:
        if (report["base_ref"] != sha
                or report["patch_sha256"] != hashlib.sha256(raw).hexdigest()
                or report["patch_bytes"] != len(raw)
                or report["application"] != {
                    "git_apply_check": "PASS", "git_apply": "PASS",
                    "changed_paths_verified": True,
                }
                or report["active_checkout_patch_applied"] or report["target_code_executed"]
                or report["patched_bytes_indexed"] or report["action_authorized"]):
            raise ValueError("rehearsal did not preserve composition operand identity")
        rows = {row["path"]: row for row in report["files"]}
        if len(rows) != len(report["files"]):
            raise ValueError("ambiguous rehearsal path identity")
        return rows

    with tempfile.TemporaryDirectory(prefix="sensemaking-compose-") as directory:
        scratch = Path(directory).resolve()

        def rehearse(name: str, raw: bytes, selected: tuple[str, ...],
                     **options: Any) -> tuple[dict, dict]:
            # Use the same external-path boundary for private input copies.
            path = _external_output(root, scratch / (name + ".patch"))
            path.write_bytes(raw)
            report = rehearse_patch(
                repo=root, ref=sha, patch_file=path, limit=limit,
                **mode(selected), **options,
            )
            return report, verified_files(report, raw)

        a, files_a = rehearse("a", left, knowledge_packs_a)
        b, files_b = rehearse("b", right, knowledge_packs_b)
        for captured, rows in ((inputs_a, files_a), (inputs_b, files_b)):
            if captured is not None and (
                {item["destination"] for item in captured} != set(rows)
                or any(rows[item["destination"]]["before_sha256"] != item["before_sha256"]
                       or rows[item["destination"]]["after_sha256"] != item["candidate_sha256"]
                       or rows[item["destination"]]["change_kind"] != item["change_kind"]
                       for item in captured)
            ):
                raise ValueError("component rehearsal did not preserve captured draft bytes")
        if a["repository"] != b["repository"]:
            raise ValueError("component rehearsal repository identity disagrees")
        if set(path.casefold() for path in files_a) & set(path.casefold() for path in files_b):
            raise ValueError("composition requires disjoint file paths; author an explicit merged patch instead")
        expected = {**files_a, **files_b}
        if (len(expected) > _MAX_FILES
                or len({path.casefold() for path in expected}) != len(expected)):
            raise ValueError("combined patch requires at most eight distinct non-ambiguous paths")
        joint, actual = rehearse(
            "joint", combined, packs,
            call_contract_focuses=call_contract_focuses,
            include_unchanged_contract_consumers=include_unchanged_contract_consumers,
        )
        if (joint["repository"] != a["repository"] or set(actual) != set(expected)
                or any(actual[path][key] != expected[path][key]
                       for path in expected
                       for key in ("before_sha256", "after_sha256", "change_kind"))):
            raise ValueError("combined rehearsal did not preserve component source versions")

    def preflight(report: dict) -> str:
        if "candidate_knowledge_set" in report:
            return report["candidate_knowledge_set"]["status"]
        if "candidate_knowledge" in report:
            return report["candidate_knowledge"]["status"]
        return "NOT_REQUESTED"

    validation = preflight(joint)
    syntax_failed = sorted(path for path, row in actual.items() if row["python_syntax"] == "FAIL")
    written = not syntax_failed and (
        validation == "MECHANICALLY_VALID" if packs else validation == "NOT_REQUESTED"
    )
    if written:
        output = _write_exclusive_patch(root, output, combined)
    return {
        "code": "SEMANTIC_INTERVENTION_COMPOSE",
        "status": "DRAFT_WRITTEN" if written else "NOT_WRITTEN",
        "base_ref": sha, "repository": joint["repository"],
        "patch_sha256": hashlib.sha256(combined).hexdigest(),
        "patch_bytes": len(combined), "output": str(output) if written else None,
        "component_a": a, "component_b": b,
        **({"component_inputs": {
            **({"a": inputs_a} if inputs_a is not None else {}),
            **({"b": inputs_b} if inputs_b is not None else {}),
        }} if inputs_a is not None or inputs_b is not None else {}),
        "component_preflight": {"a": preflight(a), "b": preflight(b)},
        "joint_preflight": validation, "python_syntax_failed_paths": syntax_failed,
        "source_versions_verified": True,
        "path_origins": [
            {"path": path, "component": "A" if path in files_a else "B",
             "before_sha256": row["before_sha256"], "after_sha256": row["after_sha256"]}
            for path, row in sorted(actual.items())
        ],
        "joint_rehearsal": joint,
        "active_checkout_changed": False, "candidate_bytes_indexed": False,
        "semantic_truth_established": False, "action_authorized": False,
        "limits": [
            "Explicit disjoint-file union, not same-file merge, compatibility proof, automatic design selection or semantic synthesis.",
            "Three independently admitted disposable rehearsals on one exact BASE; the joint patch must preserve every component source version. Component preflights do not establish joint validity.",
            *(["Mapped sides capture only explicit working source#destination bytes, stage them in separate disposable checkouts, verify the captured versions in component rehearsal, and never publish an isolated draft. Knowledge destinations nominate direct packs; active packs are not draft operands."]
              if inputs_a is not None or inputs_b is not None else []),
            "Source-only structural mode excludes knowledge changes. Nominated knowledge packs are preflighted jointly in the combined configuration. A failing component preflight alone does not forbid a mechanically valid joint candidate.",
            "Publication requires successful joint application, exact path/source correspondence, no changed Python syntax failure and mechanically valid joint knowledge preflight when requested. These are limited mechanical observations, not a whole build or runtime check.",
            "Optional contract evidence concerns the combined overlay, not inferred runtime compatibility. Git objects may remain in the shared store; no target execution, active-checkout application, reviewed admission, commit, merge or release is authorized.",
        ],
    }
