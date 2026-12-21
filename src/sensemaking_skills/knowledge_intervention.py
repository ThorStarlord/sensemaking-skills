"""Construct a detached candidate intervention from explicit captured draft bytes.

No target code runs, no active index or reviewed pack is modified, and the
ordinary committed review/build remains the admission boundary.
"""
from __future__ import annotations

import hashlib
import os
import re
import tempfile
from contextlib import contextmanager, suppress
from pathlib import Path
from typing import Any

from .patch_rehearsal import (
    _MAX_FILES, _MAX_PATCH_BYTES, _CLAIM_OVERLAY_FILE_LIMIT, _check_candidate_filters,
    _read_patch, _apply_git, _patch_paths,
    _new_file_path, _require_unredirected_git_environment, _staged_text_patch,
    _verify_staged_scope, rehearse_patch,
)
from .prospective_contrast import compare_component_contracts
from .semantic_architecture.knowledge_architecture import is_repository_file_path
from .semantic_architecture.authored_composition import verify_record_composition
from .semantic_architecture.source_access import (
    committed_file_entries, committed_regular_file_status, contained_producer_path, _source,
    history_has_graft_override, temporary_commit_checkout, verified_tracked_sources,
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
    if not packs:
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
    with temporary_commit_checkout(root, sha, disposable_paths=set(paths)) as checkout:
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
        args: dict[str, Any] = (
            {"knowledge_pack_set": packs, "knowledge_composition_paths": composition_paths}
            if len(packs) > 1 else
            {"knowledge_proposal" if packs[0] in added else "knowledge_update": packs[0]}
        )
        try:
            rehearsal = rehearse_patch(repo=root, ref=sha, patch_file=scratch, limit=limit, **args)
        finally:
            # The outer checkout context reports any nonempty parent. Preserve
            # the original rehearsal error if this private file is still busy.
            with suppress(OSError):
                scratch.unlink(missing_ok=True)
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


@contextmanager
def _verified_component_overlay(
    root: Path, sha: str, raw: bytes, mode: dict[str, Any],
    expected: dict[str, dict], capture: tuple[str, ...] = (),
):
    """Re-materialize exact independently rehearsed bytes in a disposable index."""
    with temporary_commit_checkout(root, sha, disposable_paths=set(expected)) as checkout:
        checkout, tracked = verified_tracked_sources(checkout, sha)
        options = dict(mode)
        update = options.pop("knowledge_update", None)
        if update is not None:
            options.update(knowledge_proposal=update, existing_pack=True)
        paths, added = _patch_paths(checkout, raw, tracked, sha, **options)
        if set(paths) != set(expected) or added != {
            path for path, row in expected.items() if row["change_kind"] == "ADDED"
        }:
            raise ValueError("component partition admission disagrees with rehearsal")
        for path in paths:
            if path not in added and (
                hashlib.sha256(_source(checkout, tracked, path).read_bytes()).hexdigest()
                != expected[path]["before_sha256"]
            ):
                raise ValueError("component partition BASE bytes disagree with rehearsal")
        if not set(capture) <= set(paths):
            raise ValueError("captured pack is outside the rehearsed component")
        preimages = {path: None if path in added else _read_text(_source(checkout, tracked, path))
                     for path in capture}
        if any(raw_base is not None and hashlib.sha256(raw_base).hexdigest() != expected[path]["before_sha256"]
               for path, raw_base in preimages.items()):
            raise ValueError("captured BASE pack differs from rehearsal")
        _apply_git(checkout, raw, "--index", "--check")
        _apply_git(checkout, raw, "--index")
        changes = changed_paths_since_indexed_ref(checkout, sha)
        if (changes["paths"] != frozenset(paths)
                or changes["staged"] != frozenset(paths)
                or changes["unstaged"] or changes["untracked"]):
            raise ValueError("component partition overlay differs from verified scope")
        _verify_staged_scope(checkout, sha, paths, added)
        tracked = set(filter(None, guarded_git_text(checkout, "ls-files", "-z").split("\0")))
        for path in paths:
            if (hashlib.sha256(_source(checkout, tracked, path).read_bytes()).hexdigest()
                    != expected[path]["after_sha256"]):
                raise ValueError("component partition candidate bytes disagree with rehearsal")
        yield checkout, tracked, preimages


def _exclusive_component_patch(
    root: Path, sha: str, raw: bytes, mode: dict[str, Any],
    expected: dict[str, dict], retained_paths: list[str],
) -> bytes:
    """Extract a literal staged file partition, not a textual hunk merge."""
    with _verified_component_overlay(root, sha, raw, mode, expected) as (checkout, _, _base):
        return _staged_text_patch(checkout, sha, retained_paths)


def _pack_versions(root, sha, raw, mode, expected, paths):
    with _verified_component_overlay(root, sha, raw, mode, expected, paths) as (checkout, tracked, base):
        after = {path: _read_text(_source(checkout, tracked, path)) for path in paths}
        if any(hashlib.sha256(data).hexdigest() != expected[path]["after_sha256"]
               for path, data in after.items()):
            raise ValueError("captured candidate pack differs from rehearsal")
        return base, after


def _intervention_mode(root: Path, sha: str, selected: tuple[str, ...]) -> dict[str, Any]:
    # Even source-only candidates use structural admission so that an
    # undeclared knowledge modification cannot enter the result.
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


def _verified_intervention_files(
    report: dict, raw: bytes, sha: str, *, operation: str = "composition",
) -> dict:
    if (report["base_ref"] != sha
            or report["patch_sha256"] != hashlib.sha256(raw).hexdigest()
            or report["patch_bytes"] != len(raw)
            or report["application"] != {
                "git_apply_check": "PASS", "git_apply": "PASS",
                "changed_paths_verified": True,
            }
            or report["active_checkout_patch_applied"] or report["target_code_executed"]
            or report["patched_bytes_indexed"] or report["action_authorized"]):
        raise ValueError(f"rehearsal did not preserve {operation} operand identity")
    rows = {row["path"]: row for row in report["files"]}
    if len(rows) != len(report["files"]):
        raise ValueError("ambiguous rehearsal path identity")
    return rows


def _cross_base_entries(
    root: Path, parent: str, target: str, paths: tuple[str, ...],
) -> dict[str, dict[str, str | None]]:
    """Require identical literal preimages (including modes and absence)."""
    # Rehearsal materializes a checkout, so literal tree lookup alone is not
    # sufficient when configured Git history could substitute another tree.
    if ("GIT_REPLACE_REF_BASE" in os.environ
            or guarded_git_text(root, "replace", "-l").strip()
            or history_has_graft_override(root)):
        raise ValueError("cross-revision extraction refuses Git replacements or grafts")
    original = committed_file_entries(root, parent, paths, literal_objects=True)
    current = committed_file_entries(root, target, paths, literal_objects=True)
    different = [path for path in paths if original[path] != current[path]
                 or original[path]["status"] not in {"REGULAR_FILE", "ABSENT_FROM_TREE"}]
    if different:
        raise ValueError("cross-revision extraction requires unchanged committed preimages (blob, mode or absence): "
                         + ", ".join(different))
    return original


def extract_intervention(
    *, repo: str | Path, ref: str, patch_file: str | Path,
    retained_paths: tuple[str, ...], output_path: str | Path,
    knowledge_packs: tuple[str, ...] = (), limit: int = 25,
    onto_ref: str | None = None,
) -> dict[str, Any]:
    """Construct one independently rehearsed strict file subset of a detached patch.

    The agent selects the prospective arrangement. Exact retained versions
    are not evidence of semantic independence, completeness or runtime fit.
    A separately nominated BASE permits reuse of non-pack files only when
    their complete original preimages and candidate bytes are unchanged.
    """
    _require_unredirected_git_environment()
    if not re.fullmatch(r"[0-9a-f]{40}", ref):
        raise ValueError("intervention extraction requires an exact committed BASE SHA")
    if not 1 <= limit <= 100:
        raise ValueError("intervention extraction requires limit 1..100")
    if (not 1 <= len(retained_paths) < _MAX_FILES
            or len({path.casefold() for path in retained_paths}) != len(retained_paths)
            or any(not _literal_path(path) for path in retained_paths)):
        raise ValueError("extraction requires 1..7 distinct literal retained file paths")
    if (len(knowledge_packs) > _MAX_FILES
            or len({path.casefold() for path in knowledge_packs}) != len(knowledge_packs)
            or any(not _literal_path(path) or not _is_pack(path) for path in knowledge_packs)):
        raise ValueError("extraction requires distinct explicit direct parent knowledge packs")
    root = _checkout_root(Path(repo).expanduser().resolve())
    sha = _resolve_commit(root, ref)
    if sha != ref:
        raise ValueError("intervention extraction BASE identity disagrees")
    candidate_base = sha
    base_entries = None
    if onto_ref is not None:
        if not re.fullmatch(r"[0-9a-f]{40}", onto_ref) or onto_ref == sha:
            raise ValueError("cross-revision extraction requires a distinct exact committed --onto SHA")
        candidate_base = _resolve_commit(root, onto_ref, literal_objects=True)
        if candidate_base != onto_ref:
            raise ValueError("intervention extraction --onto identity disagrees")
        if any(path.casefold().startswith(".sensemaking/knowledge/") for path in retained_paths):
            raise ValueError("cross-revision extraction cannot retain knowledge packs; author and check them against the new BASE")
        base_entries = _cross_base_entries(root, sha, candidate_base, retained_paths)
    output = _external_output(root, Path(output_path))
    parent_raw = _read_patch(Path(patch_file).expanduser())
    parent_mode = _intervention_mode(root, sha, knowledge_packs)
    selected = set(retained_paths)
    candidate_packs = tuple(path for path in knowledge_packs if path in selected)

    with tempfile.TemporaryDirectory(prefix="sensemaking-extract-") as directory:
        scratch = Path(directory).resolve()
        parent_file = _external_output(root, scratch / "parent.patch")
        parent_file.write_bytes(parent_raw)
        parent = rehearse_patch(
            repo=root, ref=sha, patch_file=parent_file, limit=limit, **parent_mode,
        )
        original = _verified_intervention_files(
            parent, parent_raw, sha, operation="extraction parent",
        )
        if (len({path.casefold() for path in original}) != len(original)
                or not selected < set(original)):
            raise ValueError("retained paths must be a nonempty strict exact subset of parent changed paths")
        candidate_raw = _exclusive_component_patch(
            root, sha, parent_raw, parent_mode, original, sorted(selected),
        )
        candidate_file = _external_output(root, scratch / "candidate.patch")
        candidate_file.write_bytes(candidate_raw)
        candidate = rehearse_patch(
            repo=root, ref=candidate_base, patch_file=candidate_file, limit=limit,
            **_intervention_mode(root, candidate_base, candidate_packs),
        )
        actual = _verified_intervention_files(
            candidate, candidate_raw, candidate_base, operation="extraction candidate",
        )
        if (candidate["repository"] != parent["repository"] or set(actual) != selected
                or any(actual[path][key] != original[path][key]
                       for path in selected
                       for key in ("before_sha256", "after_sha256", "change_kind"))):
            raise ValueError("extracted patch does not preserve the exact retained source versions")
        if base_entries is not None and base_entries != _cross_base_entries(
                root, sha, candidate_base, retained_paths):
            raise ValueError("cross-revision extraction preimage identities changed during rehearsal")

    # Independently validate retained knowledge; do not inherit the parent's
    # outcome. Source-only subsets have no knowledge preflight to pass.
    preflight = (
        candidate["candidate_knowledge_set"]["status"] if len(candidate_packs) > 1
        else candidate["candidate_knowledge"]["status"] if candidate_packs
        else "NOT_REQUESTED"
    )
    syntax_failed = sorted(path for path, row in actual.items() if row["python_syntax"] == "FAIL")
    written = not syntax_failed and (not candidate_packs or preflight == "MECHANICALLY_VALID")
    if written:
        output = _write_exclusive_patch(root, output, candidate_raw)
    return {
        "code": "SEMANTIC_INTERVENTION_EXTRACTION_DRAFT",
        "status": "DRAFT_WRITTEN" if written else "NOT_WRITTEN",
        "base_ref": candidate_base, "repository": parent["repository"],
        **({"parent_base_ref": sha, "cross_revision": True,
            "retained_base_entries": base_entries} if base_entries is not None else {}),
        "parent_patch_sha256": hashlib.sha256(parent_raw).hexdigest(),
        "patch_sha256": hashlib.sha256(candidate_raw).hexdigest(),
        "patch_bytes": len(candidate_raw),
        "retained_paths": sorted(selected),
        "omitted_paths": sorted(set(original) - selected),
        "parent_knowledge_packs": list(knowledge_packs),
        "candidate_knowledge_packs": list(candidate_packs),
        "retained_source_versions_verified": True,
        "preflight_status": preflight, "python_syntax_failed_paths": syntax_failed,
        "output": str(output) if written else None,
        "parent_rehearsal": parent, "candidate_rehearsal": candidate,
        "active_checkout_changed": False, "target_code_executed": False,
        "candidate_bytes_indexed": False, "semantic_truth_established": False,
        "action_authorized": False,
        "limits": [
            "Retain complete explicitly nominated files only, never arbitrary hunks, inferred dependencies or a generated design.",
            "Exact retained versions do not establish omitted-file independence, behavior, completeness or compatibility.",
            ("Parent and subset are independently rehearsed against distinct nominated BASEs; only identical literal selected preimages and complete retained checkout byte digests are witnessed. No knowledge pack transfer, ancestry, dependency compatibility or reviewed admission is established."
             if base_entries is not None else
             "The parent and extracted subset are independently rehearsed against the same BASE. Any retained knowledge is checked independently; no reviewed admission."),
            "Publication requires no reported changed Python syntax failure in the extracted subset and mechanically valid retained knowledge when requested. A syntax failure in an omitted parent file alone does not prevent a useful successor; a hard parent rehearsal refusal still does.",
            "Candidate Git objects may remain in the shared object store. No active target application, staging, commit, merge or release is authorized.",
        ],
    }


def compose_interventions(
    *, repo: str | Path, ref: str, patch_a: str | Path, patch_b: str | Path,
    output_path: str | Path, knowledge_packs_a: tuple[str, ...] = (),
    knowledge_packs_b: tuple[str, ...] = (), shared_paths: tuple[str, ...] = (),
    resolved_patch: str | Path | None = None, resolved_paths: tuple[str, ...] = (),
    limit: int = 25,
    call_contract_focuses: tuple[str, ...] = (),
    include_unchanged_contract_consumers: bool = False,
    compare_component_call_contracts: bool = False,
) -> dict[str, Any]:
    """Construct a third candidate from two explicitly complementary patches.

    Disjoint-file union remains the default. Explicit identical non-pack
    overlaps may be retained once. An explicit full joint patch may resolve
    nominated divergent overlaps; the agent authors that patch, and every
    exclusive file contribution must still be preserved byte-for-byte.
    Explicitly shared knowledge packs require preservation of nonconflicting
    record fields; new joint-only records must be authored in the joint patch.
    No textual merge or semantic preservation is inferred.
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
    if compare_component_call_contracts and not call_contract_focuses:
        raise ValueError("component contract comparison requires contract nominations")
    root = _checkout_root(Path(repo).expanduser().resolve())
    sha = _resolve_commit(root, ref)
    if sha != ref:
        raise ValueError("intervention composition BASE identity disagrees")
    output = _external_output(root, Path(output_path))

    if (len(shared_paths) > _MAX_FILES
            or len({path.casefold() for path in shared_paths}) != len(shared_paths)
            or any(not _literal_path(path)
                   or path.casefold().startswith(".sensemaking/knowledge/")
                   for path in shared_paths)):
        raise ValueError("shared paths require distinct literal non-knowledge file paths")

    resolution_mode = resolved_patch is not None
    if resolution_mode != bool(resolved_paths) or (resolution_mode and shared_paths):
        raise ValueError("explicit resolution requires --resolved-patch and --resolved-path, without shared paths")
    if (len(resolved_paths) > _MAX_FILES
            or len({path.casefold() for path in resolved_paths}) != len(resolved_paths)
            or any(not _literal_path(path) for path in resolved_paths)):
        raise ValueError("resolved paths require distinct literal file paths")

    resolved_packs = tuple(sorted(path for path in resolved_paths
                                  if path.casefold().startswith(".sensemaking/knowledge/")))
    common_packs = set(knowledge_packs_a) & set(knowledge_packs_b)
    if set(resolved_packs) != common_packs:
        raise ValueError("shared knowledge packs require explicit resolution and nomination in both components")
    packs = tuple(dict.fromkeys(knowledge_packs_a + knowledge_packs_b))
    if (len(packs) > _MAX_FILES
            or len({path.casefold() for path in packs}) != len(packs)
            or any(len(set(group)) != len(group) for group in (knowledge_packs_a, knowledge_packs_b))
            or any(not _literal_path(path) or not _is_pack(path) for path in packs)):
        raise ValueError("composition requires distinct explicit direct knowledge packs")

    def mode(selected: tuple[str, ...]) -> dict[str, Any]:
        return _intervention_mode(root, sha, selected)

    left, right = (_read_patch(Path(path).expanduser()) for path in (patch_a, patch_b))
    if left == right:
        raise ValueError("composition requires two distinct patches")
    # Preserve the captured patch bytes in the disjoint case; only a
    # separating newline may be supplied. Explicit overlap instead requires
    # a verified Git-generated exclusive partition below.
    combined = (
        _read_patch(Path(resolved_patch).expanduser()) if resolved_patch is not None
        else left + (b"" if left.endswith(b"\n") else b"\n") + right
    )
    if not shared_paths and len(combined) > _MAX_PATCH_BYTES:
        raise ValueError("combined patch exceeds the 256 KiB bound")

    def verified_files(report: dict, raw: bytes) -> dict:
        return _verified_intervention_files(report, raw, sha)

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

        component_contract_options = ({
            "call_contract_focuses": call_contract_focuses,
            "include_unchanged_contract_consumers": include_unchanged_contract_consumers,
        } if compare_component_call_contracts else {})
        a, files_a = rehearse("a", left, knowledge_packs_a, **component_contract_options)
        b, files_b = rehearse("b", right, knowledge_packs_b, **component_contract_options)
        if a["repository"] != b["repository"]:
            raise ValueError("component rehearsal repository identity disagrees")
        overlap = set(files_a) & set(files_b)
        if not shared_paths and not resolution_mode and (set(path.casefold() for path in files_a)
                                 & set(path.casefold() for path in files_b)):
            raise ValueError("composition requires disjoint file paths; author an explicit merged patch instead")
        nominated_overlap = set(resolved_paths if resolution_mode else shared_paths)
        if overlap != nominated_overlap:
            raise ValueError(
                "nominated resolved paths must equal the complete exact overlap" if resolution_mode
                else "nominated shared paths must equal the complete exact overlap"
            )
        expected = {**files_a, **files_b}
        if (len(expected) > _MAX_FILES
                or len({path.casefold() for path in expected}) != len(expected)):
            raise ValueError("combined patch requires at most eight distinct non-ambiguous paths")
        if resolution_mode:
            # Each nominated overlap is a genuine divergent source version
            # of the same BASE file (or the same absent BASE entry).
            # Identical overlap belongs to the existing shared-path mode.
            if any(files_a[path][key] != files_b[path][key]
                   for path in overlap for key in ("before_sha256", "change_kind")):
                raise ValueError("resolved paths must agree on BASE bytes and change kind")
            if any(files_a[path]["after_sha256"] == files_b[path]["after_sha256"]
                   for path in overlap):
                raise ValueError("resolved paths must have divergent component source versions")
        elif overlap:
            a_only = set(files_a) - overlap
            b_only = sorted(set(files_b) - overlap)
            if not a_only or not b_only:
                raise ValueError("shared-foundation composition requires a distinct contribution from each side")
            if any(files_a[path][key] != files_b[path][key]
                   for path in overlap
                   for key in ("before_sha256", "after_sha256", "change_kind")):
                raise ValueError("shared paths must have identical exact source versions and change kinds")
            # Independently re-materialize the captured B bytes, then let Git
            # extract its exclusive path partition. The full union still has
            # to reproduce every independently rehearsed path exactly.
            exclusive_b = _exclusive_component_patch(
                root, sha, right, mode(knowledge_packs_b), files_b, b_only,
            )
            combined = left + (b"" if left.endswith(b"\n") else b"\n") + exclusive_b
            if len(combined) > _MAX_PATCH_BYTES:
                raise ValueError("combined patch exceeds the 256 KiB bound")
        joint, actual = rehearse(
            "joint", combined, packs,
            call_contract_focuses=call_contract_focuses,
            include_unchanged_contract_consumers=include_unchanged_contract_consumers,
        )
        if (joint["repository"] != a["repository"] or set(actual) != set(expected)
                or any(actual[path][key] != expected[path][key]
                       for path in expected
                       for key in (("before_sha256", "change_kind")
                                   if resolution_mode and path in overlap
                                   else ("before_sha256", "after_sha256", "change_kind")))):
            raise ValueError(
                "resolved rehearsal must preserve the complete path union, BASE and exclusive source versions"
                if resolution_mode else "combined rehearsal did not preserve component source versions"
            )
        record_composition = []
        if resolved_packs:
            base_a, after_a = _pack_versions(root, sha, left, mode(knowledge_packs_a), files_a, resolved_packs)
            base_b, after_b = _pack_versions(root, sha, right, mode(knowledge_packs_b), files_b, resolved_packs)
            base_j, after_j = _pack_versions(root, sha, combined, mode(packs), actual, resolved_packs)
            if base_a != base_b or base_a != base_j:
                raise ValueError("shared knowledge pack BASE bytes differ across rehearsals")
            for path in resolved_packs:
                record_composition.append({"path": path, **verify_record_composition(
                    base_a[path], after_a[path], after_b[path], after_j[path], limit=limit)})
        # The occurrence comparator requires byte-identical contributed files.
        # It can still compare declaration observations, but a resolved file
        # is not a same-source call witness, even if one side was chosen.
        matched_a = {path: row for path, row in files_a.items()
                     if not resolution_mode or path not in overlap}
        matched_b = {path: row for path, row in files_b.items()
                     if not resolution_mode or path not in overlap}
        component_contract_comparison = ({
            "a_to_joint": compare_component_contracts(a, joint, call_contract_focuses, matched_a, actual),
            "b_to_joint": compare_component_contracts(b, joint, call_contract_focuses, matched_b, actual),
            **({"excluded_resolved_paths": sorted(overlap)} if resolution_mode else {}),
        } if compare_component_call_contracts else None)

    def origin(path: str) -> str:
        if path in overlap:
            return "RESOLVED" if resolution_mode else "SHARED"
        return "A" if path in files_a else "B" if path in files_b else "UNCHANGED_BASE"

    def preflight(report: dict) -> str:
        if "candidate_knowledge_set" in report:
            return report["candidate_knowledge_set"]["status"]
        if "candidate_knowledge" in report:
            return report["candidate_knowledge"]["status"]
        return "NOT_REQUESTED"

    validation = preflight(joint)
    # Reuse the checked local paths from joint preflight. The exact disposable
    # patch scope is already verified: paths outside it come from BASE, not
    # from either component. This does not verify the meaning of a citation.
    evidence_origins: dict[str, Any] = {"status": validation, "groups": {}}
    if validation == "MECHANICALLY_VALID":
        checked = joint.get("candidate_knowledge_set") or joint["candidate_knowledge"]
        groups: dict[str, list[str]] = {"A": [], "B": [], "UNCHANGED_BASE": []}
        if overlap:
            groups["RESOLVED" if resolution_mode else "SHARED"] = []
        for path in sorted(set(checked["validation"]["local_evidence_paths_checked"])):
            groups[origin(path)].append(path)
        evidence_origins = {
            "status": "OBSERVED_PATH_ORIGINS",
            "groups": {
                origin: {"count": len(paths), "paths": paths[:limit],
                         "omitted": max(0, len(paths) - limit)}
                for origin, paths in groups.items()
            },
        }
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
        "component_preflight": {"a": preflight(a), "b": preflight(b)},
        "joint_preflight": validation, "python_syntax_failed_paths": syntax_failed,
        "joint_evidence_origins": evidence_origins,
        "source_versions_verified": not resolution_mode,
        **({"shared_paths": sorted(overlap)} if overlap and not resolution_mode else {}),
        **({"resolution": {
            "mode": "EXPLICIT_AUTHORED_JOINT_PATCH",
            "exclusive_source_versions_verified": True,
            "paths": [
                {"path": path, "base_sha256": actual[path]["before_sha256"],
                 "a_sha256": files_a[path]["after_sha256"],
                 "b_sha256": files_b[path]["after_sha256"],
                 "resolved_sha256": actual[path]["after_sha256"],
                 "change_kind": actual[path]["change_kind"],
                 "resolved_version": (
                     "A" if actual[path]["after_sha256"] == files_a[path]["after_sha256"]
                     else "B" if actual[path]["after_sha256"] == files_b[path]["after_sha256"]
                     else "NEW"
                 )}
                for path in sorted(overlap)
            ],
            "semantic_preservation_established": False,
        }} if resolution_mode else {}),
        "path_origins": [
            {"path": path, "component": origin(path),
             "before_sha256": row["before_sha256"], "after_sha256": row["after_sha256"]}
            for path, row in sorted(actual.items())
        ],
        "joint_rehearsal": joint,
        **({"knowledge_record_composition": record_composition} if resolved_packs else {}),
        **({"component_contract_comparison": component_contract_comparison}
           if component_contract_comparison is not None else {}),
        "active_checkout_changed": False, "candidate_bytes_indexed": False,
        "semantic_truth_established": False, "action_authorized": False,
        "limits": [
            ("Explicit authored joint resolution, not automatic merge, compatibility proof or semantic synthesis."
             if resolution_mode else
             "Explicit shared non-knowledge file versions retained once; no same-file divergent merge, compatibility proof, automatic design selection or semantic synthesis."
             if overlap else
             "Explicit disjoint-file union, not same-file merge, compatibility proof, automatic design selection or semantic synthesis."),
            ("Three independently admitted disposable rehearsals on one exact BASE; the joint patch preserves all exclusive component source versions and all BASE versions/change kinds. Component preflights do not establish joint validity."
             if resolution_mode else
             "Three independently admitted disposable rehearsals on one exact BASE; the joint patch must preserve every component source version. Component preflights do not establish joint validity."),
            *([("Resolved paths must equal the complete divergent overlap. A/B/NEW compare exact resulting bytes, not contribution semantics. Shared knowledge packs require explicit nomination by both sides; exact nonconflicting record fields are checked, with joint-only new records explicitly authored. Conflicting record edits fail closed. Record-field preservation does not establish semantic preservation. No mixed shared/resolved mode." if resolved_packs else
               "Resolved paths must equal the complete divergent non-knowledge overlap. A/B/NEW compare exact resulting bytes, not contribution semantics. RESOLVED means the supplied joint patch determines the version, not that both intents are preserved. Identical overlap must use the existing shared-path mode. No mixed shared/resolved mode.")] if resolution_mode else []),
            *(["Shared paths must equal the full overlap and have identical before/after bytes and change kinds, with a distinct contribution from each side. B-only patch bytes are extracted from an additional independently verified disposable index; the original B operand remains separately reported. SHARED is exact source origin, not semantic independence or suitability for retention."] if overlap and not resolution_mode else []),
            "Source-only structural mode excludes knowledge changes. Nominated knowledge packs are preflighted jointly in the combined configuration. A failing component preflight alone does not forbid a mechanically valid joint candidate.",
            "Publication requires successful joint application, exact path/source correspondence, no changed Python syntax failure and mechanically valid joint knowledge preflight when requested. These are limited mechanical observations, not a whole build or runtime check.",
            "Joint evidence origins partition only the successful preflight's checked local paths by the exact changed-file scope, with up to limit paths per group. Unchanged BASE means not changed by either component, not stale or insufficient; no claim-specific authority, behavioral or semantic adequacy is established.",
            *(["Optional component contract comparison independently nominates the same declaration focuses in A, B and the joint overlay. Matches align only uniquely reported candidate calls in byte-identical contributed paths; unmatched, unavailable and ambiguous counts concern reported witnesses, not completeness. Changed assessments are syntactic declaration-shape observations, not semantic compatibility, runtime binding or publication gates."] if compare_component_call_contracts else []),
            *(["All resolved paths are excluded from same-source occurrence matching; declaration observations remain compared."] if resolution_mode and compare_component_call_contracts else []),
            ("Contract evidence concerns each independently rehearsed overlay, not inferred runtime compatibility. Git objects may remain in the shared store; no target execution, active-checkout application, reviewed admission, commit, merge or release is authorized."
             if compare_component_call_contracts else
             "Optional contract evidence concerns the combined overlay, not inferred runtime compatibility. Git objects may remain in the shared store; no target execution, active-checkout application, reviewed admission, commit, merge or release is authorized."),
        ],
    }
