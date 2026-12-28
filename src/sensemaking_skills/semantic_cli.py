"""CLI surfaces for deterministic Semantic Architecture operations."""

from __future__ import annotations

import json
import re
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Callable, Iterator

import click

from .semantic_architecture import (
    Completeness,
    Currentness,
    ObservationKind,
    SemanticObservation,
    SemanticStateEntry,
    SemanticStateStore,
    build_repository_semantic_map,
    build_semantic_catalog,
    probe_exact_search,
    probe_file_containment,
    probe_manifest_dependencies,
    probe_python_imports,
    to_dict,
    validate_conformance,
)
from .semantic_architecture.impact import build_impact_preview
# Source-only commands must not initialize the semantic index. Load the
# builder, store, orientation and proposal consumers at their call sites.
from .semantic_architecture.source_access import (
    _git, temporary_commit_checkout, verified_tracked_sources, refuse_representation_mismatch,
)
from .semantic_architecture.worktree_context import changed_paths_since_indexed_ref, inspect_worktree_context


_TEMPORARY_CHECKOUT_REFUSALS = (
    "dirty or untracked worktree: source bytes cannot be pinned",
    "target_ref does not equal the checked-out Git HEAD",
    # Prefix: the representation refusal carries counts and sample paths after this text.
    "working bytes are not in the representation this configuration would check out",
)
_TEMPORARY_CHECKOUT_HINT = (
    " (pass --temporary-checkout to read the committed revision from a temporary worktree)"
)


def _emit(payload: dict[str, Any], *, output_json: bool, statement_first_claims: bool = False) -> None:
    # ASCII-only JSON: redirected Windows stdout uses the ANSI code page (cp1252), so raw
    # non-ASCII record text is mis-encoded (not UTF-8) or fails. Escaped output parses identically.
    if statement_first_claims:
        # Search only: the identity and statement lead each claim so a truncated preview shows them.
        payload = _statement_first_payload(payload)
        if output_json:
            click.echo(json.dumps(payload))
        else:
            click.echo(json.dumps(payload, indent=2))
    elif output_json:
        click.echo(json.dumps(payload, sort_keys=True))
    else:
        click.echo(json.dumps(payload, indent=2, sort_keys=True))


def _statement_first_payload(payload: dict[str, Any]) -> dict[str, Any]:
    """Sort keys as sort_keys=True does, except that each claim leads with id and statement.

    Presentation only: parsed values, ranking, stored records and digests are unchanged.
    """
    ordered = _sorted_keys(payload)
    if isinstance(ordered.get("claims"), list):
        ordered["claims"] = [_claim_lead_first(claim) for claim in ordered["claims"]]
    return ordered


def _claim_lead_first(claim: dict[str, Any]) -> dict[str, Any]:
    lead = {key: claim[key] for key in ("id", "statement") if key in claim}
    return {**lead, **{key: value for key, value in claim.items() if key not in lead}}


def _sorted_keys(value: Any) -> Any:
    if isinstance(value, dict):
        return {key: _sorted_keys(value[key]) for key in sorted(value)}
    if isinstance(value, (list, tuple)):
        return [_sorted_keys(item) for item in value]
    return value


def _refusal(exc: Exception, *, temporary_checkout: bool) -> click.ClickException:
    """Map a refusal to a one-line ClickException, hinting the flag for pin refusals."""
    message = str(exc)
    if not temporary_checkout and message.startswith(_TEMPORARY_CHECKOUT_REFUSALS):
        message += _TEMPORARY_CHECKOUT_HINT
    for note in getattr(exc, "__notes__", ()):
        if note.startswith("temporary checkout cleanup also failed:"):
            message += f" ({note})"
    return click.ClickException(message)


@contextmanager
def _pinned_source(repo_root: Path, ref: str, temporary_checkout: bool) -> Iterator[Path]:
    """Yield the directory to read: the active checkout, or a temporary committed worktree."""
    if not temporary_checkout:
        yield repo_root
        return
    with temporary_commit_checkout(repo_root, ref) as checkout:
        yield checkout


def _temporary_checkout_disclosure(repo_root: Path, ref: str) -> dict[str, Any]:
    """Describe the active checkout's relation to the committed ref; read Git metadata only.

    Runs before the temporary checkout exists. The ref check repeats the message
    that temporary_commit_checkout gives, so a malformed ref keeps the same error.
    """
    if not re.fullmatch(r"[0-9a-f]{40}", ref):
        raise ValueError("target_ref must be a full 40-character Git SHA")
    context = inspect_worktree_context(repo_root, ref)
    return {
        "source_checkout": "temporary_worktree",
        "active_checkout": {
            "head": context["current_head"],
            "head_matches_source_ref": context["head_matches_indexed_ref"],
            "worktree_clean": context["worktree_clean"],
            "modified_tracked_count": context["modified_tracked_count"],
            "untracked_count": context["untracked_count"],
            "untracked_count_scope": context["untracked_count_scope"],
            "working_changes_read": False,
            "note": "The active checkout was not read; its uncommitted and untracked changes are not part of this result.",
        },
    }


def _write_payload(path: Path | None, payload: dict[str, Any]) -> None:
    if path is None:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")


def _observation_from_dict(data: dict[str, Any]) -> SemanticObservation:
    return SemanticObservation(
        id=str(data["id"]),
        kind=ObservationKind(str(data["kind"])),
        subject=str(data["subject"]),
        predicate=str(data["predicate"]),
        object=str(data["object"]),
        evidence_refs=tuple(str(item) for item in data.get("evidence_refs", [])),
        source=str(data["source"]),
        scope=str(data["scope"]),
        completeness=Completeness(str(data["completeness"])),
        currentness=Currentness(str(data["currentness"])),
        target_ref=str(data["target_ref"]),
        metadata=data.get("metadata", {}) if isinstance(data.get("metadata", {}), dict) else {},
    )


def _read_probe_observations(path: Path) -> tuple[SemanticObservation, ...]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise click.ClickException(f"probe result must be a JSON mapping: {path}")
    values = data.get("observations")
    if not isinstance(values, list):
        raise click.ClickException(f"probe result requires observations list: {path}")
    try:
        return tuple(_observation_from_dict(item) for item in values if isinstance(item, dict))
    except (KeyError, ValueError, TypeError) as exc:
        raise click.ClickException(f"invalid observation in {path}: {exc}") from exc


def register_semantic_commands(root_cli: click.Group) -> None:
    @root_cli.group(name="semantic")
    def semantic_group() -> None:
        """Operate mechanical semantic substrate; never decide semantic truth."""

    @semantic_group.command(name="compare-realizations")
    @click.argument("expected", type=click.File("r", encoding="utf8"))
    @click.argument("observed", type=click.File("r", encoding="utf8"))
    @click.option("--baseline", required=True)
    @click.option("--inputs", type=click.File("r", encoding="utf8"), help="Visible input fingerprints by case")
    def compare_realizations(expected, observed, baseline, inputs):
        """Contrast case outcomes and find complementary successes (read only)."""
        from .semantic_architecture.realization import compare

        def unique(items):
            result = dict(items)
            if len(result) != len(items):
                raise ValueError("duplicate name in evidence")
            return result

        try:
            fingerprints = json.load(inputs, object_pairs_hook=unique) if inputs is not None else None
            if inputs is not None and fingerprints is None:
                raise ValueError("--inputs requires a fingerprint map")
            report = compare(json.load(expected, object_pairs_hook=unique),
                             json.load(observed, object_pairs_hook=unique), baseline,
                             fingerprints)
        except (ValueError, OSError) as exc:
            raise click.ClickException(str(exc)) from exc
        click.echo(json.dumps(report, indent=2, sort_keys=True))

    @semantic_group.command(name="knowledge-build")
    @click.option("--repo", "repo_root", required=True, type=click.Path(exists=True, file_okay=False, path_type=Path))
    @click.option("--repository", "repository_id", required=True, help="Explicit stable repository identity")
    @click.option("--target-ref", required=True, help="Exact 40-character Git HEAD of a CLEAN target checkout (any local commit with --temporary-checkout)")
    @click.option("--db", "db_path", required=True, type=click.Path(path_type=Path), help="Local index outside the repository checkout")
    @click.option("--temporary-checkout", is_flag=True, help="Index --target-ref from a temporary detached worktree outside --repo, so the active checkout may be dirty or at another commit; only committed bytes are read")
    @click.option("--include-repository-structure", is_flag=True, help="Index bounded Git path containment; not architectural dependencies")
    @click.option("--max-structural-files", type=click.IntRange(1, 2000), default=600)
    @click.option("--include-python-imports", is_flag=True, help="Index syntactic Python imports as mechanical observations")
    @click.option("--max-imports", type=click.IntRange(0, 10000), default=1000)
    @click.option("--include-js-module-imports", is_flag=True,
                  help="Index bounded static JS/TS ESM module literals; no package resolution")
    @click.option("--max-js-imports", type=click.IntRange(0, 10000), default=1000)
    @click.option("--include-manifest-dependencies", is_flag=True,
                  help="Index supported manifest declarations; not resolved/installed dependencies")
    @click.option("--max-manifest-dependencies", type=click.IntRange(0, 10000), default=1000)
    @click.option("--json", "output_json", is_flag=True)
    def semantic_knowledge_build(
        repo_root: Path, repository_id: str, target_ref: str, db_path: Path, temporary_checkout: bool,
        include_repository_structure: bool, max_structural_files: int,
        include_python_imports: bool, max_imports: int,
        include_js_module_imports: bool, max_js_imports: int,
        include_manifest_dependencies: bool, max_manifest_dependencies: int,
        output_json: bool,
    ) -> None:
        """Index source-pinned knowledge while retaining historical revisions."""
        from .semantic_architecture.knowledge_sources import build_knowledge_snapshot
        from .semantic_architecture.knowledge_store import require_external_index_path, store_snapshot

        def build(source_root: Path) -> Any:
            return build_knowledge_snapshot(
                source_root, repository=repository_id, target_ref=target_ref,
                include_python_imports=include_python_imports, max_imports=max_imports,
                include_js_module_imports=include_js_module_imports, max_js_imports=max_js_imports,
                include_manifest_dependencies=include_manifest_dependencies,
                max_manifest_dependencies=max_manifest_dependencies,
                include_repository_structure=include_repository_structure,
                max_structural_files=max_structural_files,
            )

        # Label the acquisition at first store (outside the content digest) so that a later
        # reuse reports STORED_STATEMENT with this path rather than NOT_RECORDED.
        build_source = "temporary_worktree" if temporary_checkout else "active_checkout"
        try:
            # A build can take minutes; refuse a bad destination before starting one.
            require_external_index_path(db_path, repo_root)
            if temporary_checkout:
                with temporary_commit_checkout(repo_root, target_ref) as checkout:
                    snapshot = build(checkout)
            else:
                def _require_clean_checkout(stage: str) -> None:
                    context = inspect_worktree_context(repo_root, target_ref)
                    if context["hidden_index_flag_count"]:
                        raise ValueError(
                            "assume-unchanged or skip-worktree index entries (sparse-checkout exclusions "
                            "included) are not compared with the working tree; index the committed "
                            "revision with --temporary-checkout"
                        )
                    if not (context["head_matches_indexed_ref"] and context["worktree_clean"]):
                        if stage != "before":
                            raise ValueError("active checkout changed while its snapshot was being built; retry")
                        if not context["worktree_clean"]:
                            raise ValueError("active checkout is dirty; index the committed revision with --temporary-checkout")
                        raise ValueError("active checkout HEAD does not match --target-ref; use --temporary-checkout")

                # Refuse a dirty checkout before reading it, and again if it moved meanwhile,
                # as the workspace query path already does.
                _require_clean_checkout("before")
                snapshot = build(repo_root)
                _require_clean_checkout("after")
                # The clean check cannot detect a persistent line-ending-only
                # mismatch. Do not store a snapshot before re-witnessing it.
                refuse_representation_mismatch(repo_root.resolve(), after_snapshot_read=True)
            payload = store_snapshot(db_path, snapshot, source_root=repo_root, build_source=build_source)
        except (ValueError, OSError, UnicodeError, KeyError, TypeError) as exc:
            raise _refusal(exc, temporary_checkout=temporary_checkout) from exc
        payload["code"] = "SEMANTIC_KNOWLEDGE_INDEXED"
        payload["source_checkout"] = build_source
        payload["source_scope"] = list(snapshot.source_scope)
        payload["limits"] = list(snapshot.limits)
        _emit(payload, output_json=output_json)

    @semantic_group.command(name="knowledge-orient")
    @click.option("--repo", "repo_root", required=True, type=click.Path(exists=True, file_okay=False, path_type=Path))
    @click.option("--repository", "repository_id", required=True, help="Explicit repository identity")
    @click.option("--target-ref", required=True, help="Exact 40-character SHA of clean checked-out HEAD (any local commit with --temporary-checkout)")
    @click.option("--max-files", type=click.IntRange(1, 20000), default=5000)
    @click.option("--sample-limit", type=click.IntRange(1, 50), default=16)
    @click.option("--db", "db_path", type=click.Path(exists=True, dir_okay=False, path_type=Path),
                  default=None, help="Optional existing semantic index for revision-specific knowledge counts")
    @click.option("--temporary-checkout", is_flag=True, help="Read --target-ref from a temporary detached worktree outside --repo, so the active checkout may be dirty or at another commit; only committed bytes are read")
    @click.option("--json", "output_json", is_flag=True)
    def semantic_knowledge_orient(
        repo_root: Path, repository_id: str, target_ref: str,
        max_files: int, sample_limit: int, db_path: Path | None, temporary_checkout: bool, output_json: bool,
    ) -> None:
        """Orient at pinned Git HEAD without reading unreviewed semantics or mutating sources."""
        from .semantic_architecture.repository_bootstrap import orient_repository

        try:
            disclosure = _temporary_checkout_disclosure(repo_root, target_ref) if temporary_checkout else {}
            with _pinned_source(repo_root, target_ref, temporary_checkout) as source_root:
                root, tracked = verified_tracked_sources(source_root, target_ref)
                payload = orient_repository(
                    root, tracked, repository=repository_id, target_ref=target_ref,
                    max_files=max_files, sample_limit=sample_limit,
                )
                if db_path is not None:
                    from .semantic_architecture.knowledge_store import query_knowledge

                    indexed = query_knowledge(
                        db_path, repository=repository_id, target_ref=target_ref,
                        operation="snapshot", limit=1,
                    )
                    payload["knowledge_index"] = {
                        "counts": indexed["counts"],
                        "source_scope": indexed["source_scope"],
                        "limits": indexed["explicit_limits"],
                        "semantic_truth_established": False,
                    }
                payload.update(disclosure)
        except (ValueError, OSError, UnicodeError, KeyError, TypeError) as exc:
            raise _refusal(exc, temporary_checkout=temporary_checkout) from exc
        payload["code"] = "SEMANTIC_REPOSITORY_ORIENTATION"
        _emit(payload, output_json=output_json)

    @semantic_group.command(name="knowledge-check-rules")
    @click.option("--repo", "repo_root", required=True, type=click.Path(exists=True, file_okay=False, path_type=Path),
                  help="Exact Git checkout root whose committed authored rules are checked (clean unless --temporary-checkout)")
    @click.option("--target-ref", required=True, help="Exact committed HEAD SHA of the checkout (any local commit with --temporary-checkout)")
    @click.option("--temporary-checkout", is_flag=True, help="Read --target-ref from a temporary detached worktree outside --repo, so the active checkout may be dirty or at another commit; only committed bytes are read")
    @click.option("--json", "output_json", is_flag=True)
    def semantic_knowledge_check_rules(repo_root: Path, target_ref: str, temporary_checkout: bool, output_json: bool) -> None:
        """Report possible dependency-rule violations. Warning-only; never fails."""
        from .semantic_architecture.knowledge import record_dict
        from .semantic_architecture.knowledge_architecture import check_rule_findings
        from .semantic_architecture.knowledge_sources import _authored_records, _source

        try:
            disclosure = _temporary_checkout_disclosure(repo_root, target_ref) if temporary_checkout else {}
            with _pinned_source(repo_root, target_ref, temporary_checkout) as source_root:
                root, tracked = verified_tracked_sources(source_root, target_ref)
                claims, relations = _authored_records(root, tracked, target_ref)
                claim_map = {c.id: record_dict(c) for c in claims}
                payload = check_rule_findings(
                    claim_map,
                    read_source=lambda rel: _source(root, tracked, rel).read_text(encoding="utf-8", errors="replace"),
                    tracked=tracked,
                    relations=[record_dict(r) for r in relations],
                )
                payload.update(disclosure)
        except (ValueError, OSError, UnicodeError) as exc:
            raise _refusal(exc, temporary_checkout=temporary_checkout) from exc
        payload.update({"repository_target_ref": target_ref, "action_authorized": False,
                        "semantic_truth_established": False})
        _emit(payload, output_json=output_json)

    @semantic_group.command(name="knowledge-proposal-check")
    @click.option("--repo", "repo_root", required=True, type=click.Path(exists=True, file_okay=False, path_type=Path))
    @click.option("--proposal", required=True, type=str,
                  help="Proposal path relative to --repo, or absolute within it")
    @click.option("--destination", default=None, type=str,
                  help="New logical knowledge path relative to --repo (or absolute within it); no writes")
    @click.option("--json", "output_json", is_flag=True)
    def semantic_knowledge_proposal_check(
        repo_root: Path, proposal: str, destination: str | None, output_json: bool,
    ) -> None:
        """Validate a dirty/untracked authored proposal without indexing it as fact."""
        from .semantic_architecture.stewardship_validation import inspect_knowledge_proposal

        # The inspector owns target-rooted path resolution and validation.
        # Click.Path existence/type checks would inspect the caller's CWD instead.
        try:
            payload = inspect_knowledge_proposal(
                repo_root, Path(proposal),
                destination=Path(destination) if destination is not None else None,
            )
        except (ValueError, OSError, UnicodeError, KeyError, TypeError, json.JSONDecodeError) as exc:
            raise click.ClickException(str(exc)) from exc
        _emit(payload, output_json=output_json)

    @semantic_group.command(name="continuity-prepare")
    @click.option("--repo", "repo_root", required=True, type=click.Path(exists=True, file_okay=False, path_type=Path))
    @click.option("--target-ref", required=True)
    @click.option("--findings", required=True, type=click.Path(exists=True, dir_okay=False, path_type=Path))
    @click.option("--previous", type=click.Path(exists=True, dir_okay=False, path_type=Path))
    def semantic_continuity_prepare(repo_root: Path, target_ref: str, findings: Path, previous: Path | None) -> None:
        """Compile interpreted findings into a source-pinned authored proposal; no writes."""
        from .semantic_architecture.continuity import prepare_pack

        try:
            context = []
            for pack_file in sorted((repo_root / ".sensemaking" / "knowledge").glob("*.json")):
                try:
                    context.extend(json.loads(pack_file.read_text(encoding="utf-8")).get("claims", []))
                except (ValueError, AttributeError):
                    continue  # not an authored pack; the knowledge build reports it
            pack = prepare_pack(repo_root, target_ref, json.loads(findings.read_text(encoding="utf-8")),
                                json.loads(previous.read_text(encoding="utf-8")) if previous else None,
                                context=context)
        except (ValueError, OSError, UnicodeError, KeyError, TypeError) as exc:
            raise click.ClickException(str(exc)) from exc
        _warn_pack_rollover(pack)
        click.echo(json.dumps(pack, ensure_ascii=False, indent=2))

    def _warn_pack_rollover(pack: dict) -> None:
        from .semantic_architecture.continuity import PACK_ROLLOVER_BYTES

        size = len(json.dumps(pack, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))
        if size > PACK_ROLLOVER_BYTES:
            click.echo(
                f"WARNING: compact pack is {size} bytes, above the {PACK_ROLLOVER_BYTES}-byte rollover"
                " threshold (claim continuation reads packs up to 512 KiB). Put new records in a new"
                " pack file (for example forward-stages-2.json) by running continuity-prepare without"
                " --previous; records may reference IDs in other packs.", err=True)

    @semantic_group.command(name="continuity-compact")
    @click.option("--pack", "pack_path", required=True, type=click.Path(exists=True, dir_okay=False, path_type=Path))
    def semantic_continuity_compact(pack_path: Path) -> None:
        """Print a pack with copied edge evidence lists removed; claim IDs and pins are unchanged."""
        from .semantic_architecture.continuity import compact_pack

        try:
            pack = compact_pack(json.loads(pack_path.read_text(encoding="utf-8")))
        except (ValueError, OSError, UnicodeError, KeyError, TypeError) as exc:
            raise click.ClickException(str(exc)) from exc
        _warn_pack_rollover(pack)
        click.echo(json.dumps(pack, ensure_ascii=False, separators=(",", ":")))

    @semantic_group.command(name="continuity-render")
    @click.option("--db", "db_path", required=True, type=click.Path(exists=True, dir_okay=False, path_type=Path))
    @click.option("--repository", "repository_id", required=True)
    @click.option("--target-ref", required=True, help="Exact indexed Git revision")
    @click.option("--output", "output_path", required=True, type=click.Path(dir_okay=False, path_type=Path))
    @click.option("--check", is_flag=True, help="Refuse missing or different output; never write")
    def semantic_continuity_render(
        db_path: Path, repository_id: str, target_ref: str, output_path: Path, check: bool,
    ) -> None:
        """Render or check a Markdown view of indexed owner intent and pending questions."""
        from .semantic_architecture.continuity_projection import project_owner_intent

        try:
            if (output_path.suffix.lower() != ".md" or output_path.is_symlink()
                    or (output_path.exists() and not output_path.is_file())):
                raise ValueError("projection output must be a regular Markdown file")
            parts = output_path.resolve().parts
            if any(parts[i:i + 2] == (".sensemaking", "knowledge") for i in range(len(parts) - 1)):
                raise ValueError("projection output must not be inside reviewed knowledge")
            rendered = project_owner_intent(
                db_path, repository=repository_id, target_ref=target_ref,
            ).encode("utf-8")
            if check:
                if not output_path.is_file() or output_path.read_bytes() != rendered:
                    raise ValueError("owner intent projection is missing or out of date")
            else:
                output_path.write_bytes(rendered)
        except (ValueError, OSError, UnicodeError, KeyError, TypeError) as exc:
            raise click.ClickException(str(exc)) from exc
        _emit({
            "code": "SEMANTIC_CONTINUITY_PROJECTION_CURRENT" if check else "SEMANTIC_CONTINUITY_PROJECTION_RENDERED",
            "repository": repository_id, "target_ref": target_ref, "output": str(output_path),
            "semantic_truth_established": False, "action_authorized": False,
        }, output_json=True)

    @semantic_group.command(name="forward-render")
    @click.option("--db", "db_path", required=True, type=click.Path(exists=True, dir_okay=False, path_type=Path))
    @click.option("--repository", "repository_id", required=True)
    @click.option("--target-ref", required=True, help="Exact indexed Git revision")
    @click.option("--stage", required=True,
                  type=click.Choice(["product-definition", "product-design",
                                     "product-architecture", "development-roadmap"]))
    @click.option("--output", "output_path", required=True, type=click.Path(dir_okay=False, path_type=Path))
    @click.option("--check", is_flag=True, help="Refuse missing or different output; never write")
    def semantic_forward_render(
        db_path: Path, repository_id: str, target_ref: str, stage: str,
        output_path: Path, check: bool,
    ) -> None:
        """Render or check a Markdown view of one Forward stage and its causal lineage."""
        from .semantic_architecture.forward_projection import project_forward_view

        try:
            if (output_path.suffix.lower() != ".md" or output_path.is_symlink()
                    or (output_path.exists() and not output_path.is_file())):
                raise ValueError("projection output must be a regular Markdown file")
            parts = output_path.resolve().parts
            if any(parts[i:i + 2] == (".sensemaking", "knowledge") for i in range(len(parts) - 1)):
                raise ValueError("projection output must not be inside reviewed knowledge")
            rendered = project_forward_view(
                db_path, repository=repository_id, target_ref=target_ref, view=stage,
            ).encode("utf-8")
            if check:
                if not output_path.is_file() or output_path.read_bytes() != rendered:
                    raise ValueError("forward stage projection is missing or out of date")
            else:
                output_path.write_bytes(rendered)
        except (ValueError, OSError, UnicodeError, KeyError, TypeError) as exc:
            raise click.ClickException(str(exc)) from exc
        _emit({
            "code": "SEMANTIC_FORWARD_PROJECTION_CURRENT" if check else "SEMANTIC_FORWARD_PROJECTION_RENDERED",
            "repository": repository_id, "target_ref": target_ref, "stage": stage,
            "output": str(output_path), "semantic_truth_established": False, "action_authorized": False,
        }, output_json=True)

    @semantic_group.command(name="adaptive-render")
    @click.option("--db", "db_path", required=True, type=click.Path(exists=True, dir_okay=False, path_type=Path))
    @click.option("--repository", "repository_id", required=True)
    @click.option("--target-ref", required=True, help="Exact indexed Git revision")
    @click.option("--output", "output_path", required=True, type=click.Path(dir_okay=False, path_type=Path))
    @click.option("--check", is_flag=True, help="Refuse missing or different output; never write")
    def semantic_adaptive_render(
        db_path: Path, repository_id: str, target_ref: str, output_path: Path, check: bool,
    ) -> None:
        """Render or check a Markdown view of Adaptive selections and selection inputs."""
        from .semantic_architecture.adaptive_selection import project_adaptive_view

        try:
            if (output_path.suffix.lower() != ".md" or output_path.is_symlink()
                    or (output_path.exists() and not output_path.is_file())):
                raise ValueError("projection output must be a regular Markdown file")
            parts = output_path.resolve().parts
            if any(parts[i:i + 2] == (".sensemaking", "knowledge") for i in range(len(parts) - 1)):
                raise ValueError("projection output must not be inside reviewed knowledge")
            rendered = project_adaptive_view(
                db_path, repository=repository_id, target_ref=target_ref,
            ).encode("utf-8")
            if check:
                if not output_path.is_file() or output_path.read_bytes() != rendered:
                    raise ValueError("adaptive selection projection is missing or out of date")
            else:
                output_path.write_bytes(rendered)
        except (ValueError, OSError, UnicodeError, KeyError, TypeError) as exc:
            raise click.ClickException(str(exc)) from exc
        _emit({
            "code": "SEMANTIC_ADAPTIVE_PROJECTION_CURRENT" if check else "SEMANTIC_ADAPTIVE_PROJECTION_RENDERED",
            "repository": repository_id, "target_ref": target_ref,
            "output": str(output_path), "semantic_truth_established": False, "action_authorized": False,
        }, output_json=True)

    def _operation_hint(operation: str, scope: str):
        @semantic_group.command(name=operation, hidden=True,
                                context_settings={"ignore_unknown_options": True, "allow_extra_args": True})
        def _hint() -> None:
            raise click.UsageError(
                f"'{operation}' is a knowledge-query operation, not a command. Run:\n"
                f"  sensemaking-skills semantic knowledge-query --db <index.sqlite> --repository <id> "
                f"--target-ref <commit> --operation {operation} {scope} --json"
            )
        return _hint

    _operation_hint("adaptive-context", "--complete")
    _operation_hint("continuity-context", "--digest")

    @semantic_group.command(name="consequence")
    @click.option("--work", required=True, type=click.File("r", encoding="utf-8"))
    @click.option("--review", type=click.File("r", encoding="utf-8"))
    def semantic_consequence(work, review):
        """Shuffle paired works for an independent reader or compare the returned judgments."""
        from .consequence import rehearse

        def unique(pairs):
            if len(dict(pairs)) != len(pairs):
                raise ValueError("duplicate key")
            return dict(pairs)

        def read(stream):
            raw = stream.read(262145)
            if len(raw) > 262144:
                raise ValueError("input exceeds 262144 characters")
            return json.loads(raw, object_pairs_hook=unique)

        try:
            data = read(work)
            if review is None:
                result = rehearse(data)
            else:
                answer = read(review)
                if not isinstance(answer, dict):
                    raise ValueError("expected a review object")
                result = rehearse(data, answer)
        except (ValueError, RecursionError) as exc:
            raise click.ClickException(str(exc)) from exc
        _emit(result, output_json=True)

    @semantic_group.command(name="design-lab")
    @click.option("--model", required=True, type=click.File("r", encoding="utf-8"))
    @click.option("--compare-builds", is_flag=True, help="Also minimize distinct operations (up to eight)")
    @click.option("--situation", help="Receiving or baseline situation for an intervention")
    @click.option("--remove", multiple=True, help="Initial fact eligible for removal in a contrast")
    @click.option("--prepare", help="Earlier situation where production is possible")
    @click.option("--carry", multiple=True, help="Intermediate artifact eligible for transfer")
    @click.option("--brief-only", is_flag=True, help="Emit only the contrast task without answers")
    @click.option("--infer-operation", is_flag=True, help="Derive candidate conditions from demonstrations")
    def semantic_design_lab(model, compare_builds, situation, remove, prepare, carry, brief_only,
                            infer_operation):
        """Construct and challenge possible journeys without executing operations."""
        from .design_lab import explore, infer_operation as infer, intervene

        def distinct(pairs):
            result = dict(pairs)
            if len(result) != len(pairs):
                raise ValueError("duplicate model key")
            return result

        try:
            raw = model.read(65537)
            if len(raw) > 65536:
                raise ValueError("model exceeds 65536 characters")
            data = json.loads(raw, object_pairs_hook=distinct)
            intervention = situation is not None or remove or prepare is not None or carry or brief_only
            if infer_operation:
                if intervention or compare_builds:
                    raise ValueError("infer operations separately from other modes")
                result = infer(data)
            elif intervention:
                if compare_builds:
                    raise ValueError("use a separate run for --compare-builds")
                result = intervene(data, situation, remove=remove, prepare=prepare, carry=carry)
                if brief_only:
                    if "brief" not in result:
                        raise ValueError("no contrast brief available")
                    result = result["brief"]
            else:
                result = explore(data, compare_builds=compare_builds)
        except (ValueError, OSError, RecursionError) as exc:
            raise click.ClickException(str(exc)) from exc
        _emit(result, output_json=True)

    @semantic_group.command(name="decision-replay")
    @click.option("--repo", required=True, type=click.Path(exists=True, file_okay=False, path_type=Path))
    @click.option("--repository", required=True)
    @click.option("--before-db", required=True, type=click.Path(exists=True, dir_okay=False, path_type=Path))
    @click.option("--before-ref", required=True)
    @click.option("--after-db", required=True, type=click.Path(exists=True, dir_okay=False, path_type=Path))
    @click.option("--after-ref", required=True)
    @click.option("--handoff-only", is_flag=True, help="Trace the current move, open questions and evidence across the intervening roadmaps")
    def semantic_decision_replay(**kwargs):
        """Compare committed briefs with fixed-renderer replays on two indexed snapshots."""
        import subprocess

        from .semantic_architecture.decision_replay import replay

        try:
            result = replay(**kwargs)
        except (ValueError, OSError, KeyError, TypeError, subprocess.TimeoutExpired) as exc:
            raise click.ClickException(str(exc)) from exc
        _emit(result, output_json=True)

    @semantic_group.command(name="owner-brief-render")
    @click.option("--db", "db_path", required=True, type=click.Path(exists=True, dir_okay=False, path_type=Path))
    @click.option("--repository", "repository_id", required=True)
    @click.option("--target-ref", required=True, help="Exact indexed Git revision")
    @click.option("--output", "output_path", required=True, type=click.Path(dir_okay=False, path_type=Path))
    @click.option("--check", is_flag=True, help="Refuse missing or different output; never write")
    def semantic_owner_brief_render(
        db_path: Path, repository_id: str, target_ref: str, output_path: Path, check: bool,
    ) -> None:
        """Render or check the human-facing Owner Decision & Roadmap Brief."""
        from .semantic_architecture.owner_brief import project_owner_brief

        try:
            if (output_path.suffix.lower() != ".md" or output_path.is_symlink()
                    or (output_path.exists() and not output_path.is_file())):
                raise ValueError("projection output must be a regular Markdown file")
            parts = output_path.resolve().parts
            if any(parts[i:i + 2] == (".sensemaking", "knowledge") for i in range(len(parts) - 1)):
                raise ValueError("projection output must not be inside reviewed knowledge")
            rendered = project_owner_brief(
                db_path, repository=repository_id, target_ref=target_ref,
            ).encode("utf-8")
            if check:
                if not output_path.is_file() or output_path.read_bytes() != rendered:
                    raise ValueError("owner decision brief is missing or out of date")
            else:
                output_path.write_bytes(rendered)
        except (ValueError, OSError, UnicodeError, KeyError, TypeError) as exc:
            raise click.ClickException(str(exc)) from exc
        _emit({
            "code": "SEMANTIC_OWNER_BRIEF_CURRENT" if check else "SEMANTIC_OWNER_BRIEF_RENDERED",
            "repository": repository_id, "target_ref": target_ref,
            "output": str(output_path), "semantic_truth_established": False, "action_authorized": False,
        }, output_json=True)

    @semantic_group.command(name="knowledge-query")
    @click.option("--db", "db_path", required=True, type=click.Path(exists=True, dir_okay=False, path_type=Path))
    @click.option("--repository", "repository_id", required=True)
    @click.option("--target-ref", required=True, help="Exact indexed revision to examine")
    @click.option("--operation", required=True,
                  type=click.Choice(["snapshot", "search", "explain", "impact", "why", "contradictions", "history", "changes",
                                     "workspace-impact", "rules-for", "term", "orientation-summary", "product-outline",
                                     "possibility-ecology", "context-for", "development-context", "continuity-context", "adaptive-context"]))
    @click.option("--subject", default=None,
                  help="Exact claim id; literal search text (search); one repository-relative "
                       "file path (rules-for, context-for); literal term (term); goal, "
                       "opportunity, capability or source-condition claim id (possibility-ecology); "
                       "optional exact goal id (product-outline)")
    @click.option("--path", "path_subjects", multiple=True,
                  help="Repeat 2..8 distinct paths for a bounded multi-file context-for query; "
                       "mutually exclusive with --subject")
    @click.option("--base-ref", default=None, help="Exact previously indexed revision for changes")
    @click.option("--repo", "repo_root", type=click.Path(exists=True, file_okay=False, path_type=Path),
                  help="Optional current Git worktree; does not index uncommitted source")
    @click.option("--term", "search_terms", multiple=True,
                  help="Repeat explicit literal OR phrase (search operation only)")
    @click.option("--query-text", default=None,
                  help="Opt-in ranked lexical word overlap (search only; no semantic inference)")
    @click.option("--search-kind", "search_kinds", multiple=True,
                  help="Repeat exact reviewed claim kinds to filter search candidates (search only)")
    @click.option("--include-lesson-context", is_flag=True,
                  help="Also match authored lesson scope, conditions and counterevidence (search with --query-text only)")
    @click.option("--expect-kind", "expected_kinds", multiple=True,
                  help="Repeat v1/v2 claim kinds to assess in the explicit one-hop explain/why neighborhood")
    @click.option("--include-candidates", is_flag=True,
                  help="Include goal-linked possible futures in product-outline only")
    @click.option("--limit", type=click.IntRange(1, 250), default=50)
    @click.option("--complete", is_flag=True,
                  help="For continuity-context and adaptive-context: return every continuity record without the 250-record envelope bound")
    @click.option("--revisit", multiple=True, help="With --digest, pair dormant alternatives with incumbents by literal reopening phrase (repeat for OR)")
    @click.option("--digest", is_flag=True,
                  help="For continuity-context: every current record with its limit, reopening condition and "
                       "replaced inputs, without history or sources. Start here when resuming work")
    @click.option("--depth", type=click.IntRange(0, 4), default=2)
    @click.option("--json", "output_json", is_flag=True)
    def semantic_knowledge_query(
        db_path: Path, repository_id: str, target_ref: str, operation: str,
        subject: str | None, path_subjects: tuple[str, ...],
        base_ref: str | None, repo_root: Path | None,
        search_terms: tuple[str, ...], query_text: str | None, search_kinds: tuple[str, ...],
        include_lesson_context: bool,
        expected_kinds: tuple[str, ...], include_candidates: bool,
        limit: int, complete: bool, digest: bool, revisit: tuple[str, ...], depth: int, output_json: bool,
    ) -> None:
        """Read committed semantic records; optionally report active worktree state."""
        from .semantic_architecture.knowledge_store import query_context_paths, query_knowledge

        try:
            if include_candidates and operation != "product-outline":
                raise ValueError("--include-candidates is supported only for product-outline")
            if complete and operation not in {"continuity-context", "adaptive-context"}:
                raise ValueError("--complete is supported only for continuity-context and adaptive-context")
            if revisit and not digest:
                raise ValueError("--revisit requires --digest")
            if digest and operation != "continuity-context":
                raise ValueError("--digest is supported only for continuity-context")
            if path_subjects:
                if include_lesson_context:
                    raise ValueError("--include-lesson-context cannot be used with multi-path context")
                if query_text is not None:
                    raise ValueError("--query-text cannot be used with multi-path context")
                if search_kinds:
                    raise ValueError("--search-kind cannot be used with multi-path context")
                if operation != "context-for":
                    raise ValueError("--path is supported only for context-for")
                if subject is not None:
                    raise ValueError("--path and --subject are mutually exclusive")
                if base_ref is not None:
                    raise ValueError("--base-ref is not used with context-for --path")
            changed_paths = None
            untracked_directory_entries = frozenset()
            untracked_expansion = "file_paths"
            workspace_relevance_error = None
            if operation == "workspace-impact" and repo_root is None:
                raise ValueError("workspace-impact requires --repo (the active Git worktree)")
            if repo_root is not None and operation in {"workspace-impact", "context-for"}:
                try:
                    changes = changed_paths_since_indexed_ref(
                        repo_root, target_ref, untracked_expansion="entry_paths")
                    changed_paths = changes["paths"]
                    untracked_directory_entries = changes["untracked_directory_entries"]
                    untracked_expansion = changes["untracked_expansion"]
                except ValueError as exc:
                    if operation == "workspace-impact":
                        raise
                    # A valid indexed context remains useful even if its historical
                    # Git commit is unavailable in this local worktree.
                    workspace_relevance_error = str(exc)
            if path_subjects:
                payload = query_context_paths(
                    db_path, repository=repository_id, target_ref=target_ref,
                    paths=path_subjects, limit=limit, depth=depth,
                    search_terms=search_terms, expected_kinds=expected_kinds,
                    workspace_changed_paths=changed_paths,
                    workspace_untracked_directory_entries=untracked_directory_entries,
                    workspace_untracked_expansion=untracked_expansion,
                )
            else:
                payload = query_knowledge(
                    db_path, repository=repository_id, target_ref=target_ref,
                    operation=operation, subject=subject, base_ref=base_ref,
                    limit=limit, depth=depth, complete=complete, digest=digest,
                    search_terms=search_terms, expected_kinds=expected_kinds,
                    query_text=query_text, search_kinds=search_kinds,
                    include_lesson_context=include_lesson_context,
                    include_candidates=include_candidates,
                    workspace_changed_paths=changed_paths,
                    workspace_untracked_directory_entries=untracked_directory_entries,
                    workspace_untracked_expansion=untracked_expansion,
                )
            if revisit:
                from .semantic_architecture.continuity import revisit_candidates

                payload["revisit"] = revisit_candidates(payload.pop("digest"), revisit)
            if repo_root is not None:
                payload["workspace_context"] = inspect_worktree_context(repo_root, target_ref)
            if workspace_relevance_error is not None:
                unassessed = {
                    "assessment": "NOT_ASSESSED", "overlay_indexed": False,
                    "semantic_staleness_established": False,
                    "note": "Cannot compare worktree changes with the indexed revision: "
                            + workspace_relevance_error,
                }
                if path_subjects:
                    for item in payload["contexts"]:
                        item["context"]["workspace_relevance"] = dict(unassessed)
                else:
                    payload["context"]["workspace_relevance"] = unassessed
        except (ValueError, OSError, UnicodeError) as exc:
            raise click.ClickException(str(exc)) from exc
        payload["code"] = "SEMANTIC_KNOWLEDGE_QUERY"
        _emit(payload, output_json=output_json, statement_first_claims=operation == "search")

    @semantic_group.command(name="workspace-orient")
    @click.option("--repo", "repo_dir",
                  type=click.Path(exists=True, file_okay=False, path_type=Path),
                  default=Path("."), show_default=True,
                  help="Any directory inside the Git working tree")
    @click.option("--ref", default="HEAD", show_default=True,
                  help="Local committed revision to orient (uncommitted bytes excluded)")
    @click.option("--repository", "repository_label", default=None,
                  help="Optional label; otherwise derived from origin or checkout directory")
    @click.option("--max-files", type=click.IntRange(1, 20000), default=5000, show_default=True)
    @click.option("--sample-limit", type=click.IntRange(1, 50), default=16, show_default=True)
    @click.option("--literal-tree", is_flag=True,
                  help="Read committed tree names directly; do not inspect working-tree status")
    @click.option("--json", "output_json", is_flag=True)
    def semantic_workspace_orient(
        repo_dir: Path, ref: str, repository_label: str | None,
        max_files: int, sample_limit: int, output_json: bool, literal_tree: bool,
    ) -> None:
        """Orient a Git checkout without prepared identity, clean tree or knowledge index."""
        from .workspace_orientation import run_workspace_orient

        try:
            payload = run_workspace_orient(
                repo=repo_dir, ref=ref, repository=repository_label,
                max_files=max_files, sample_limit=sample_limit, literal_tree=literal_tree,
            )
        except (ValueError, OSError, UnicodeError, KeyError, TypeError) as exc:
            raise click.ClickException(str(exc)) from exc
        _emit(payload, output_json=output_json)

    @semantic_group.command(name="knowledge-recheck")
    @click.option("--repo", "repo_dir", type=click.Path(exists=True, file_okay=False, path_type=Path),
                  default=Path("."), show_default=True, help="Any directory inside the Git working tree")
    @click.option("--ref", default="HEAD", show_default=True, help="Local committed revision to compare with")
    @click.option("--path", "paths", multiple=True,
                  help="Only records citing this repository-relative file, in every status (repeatable)")
    @click.option("--all", "show_all", is_flag=True, help="List every status, not only what to reread first")
    @click.option("--limit", type=click.IntRange(1, 1000), default=40, show_default=True)
    @click.option("--json", "output_json", is_flag=True)
    def semantic_knowledge_recheck(
        repo_dir: Path, ref: str, paths: tuple[str, ...], show_all: bool, limit: int, output_json: bool,
    ) -> None:
        """Show which reviewed records cite evidence that has since changed.

        Needs no index and no earlier revision. Lists records whose cited file is gone
        or whose quoted text or cited line no longer appears; other changes are counted.
        Reads committed bytes only and changes nothing.
        """
        from .semantic_architecture.evidence_recheck import REREAD_FIRST, recheck_evidence, render_recheck

        try:
            payload = recheck_evidence(repo_dir, ref, paths=paths)
        except (ValueError, OSError, UnicodeError, KeyError, TypeError) as exc:
            raise click.ClickException(str(exc)) from exc
        records = payload["records"]
        listed = records if show_all or paths else [r for r in records if r["status"] in REREAD_FIRST]
        payload["records"] = listed[:limit]
        payload["records_omitted"] = len(records) - len(payload["records"])
        payload["omitted_hint"] = "Use --path FILE for the file you are about to change, or --all."
        if len(listed) > limit:
            payload["omitted_hint"] += f" --limit cut {len(listed) - limit} from this list."
        if output_json:
            _emit(payload, output_json=True)
        else:
            click.echo(render_recheck(payload))

    @semantic_group.command(name="workspace-query")
    @click.argument("paths", nargs=-1)
    @click.option("--operation", default="context-for", show_default=True,
                  type=click.Choice(["context-for", "rules-for", "search", "explain", "why", "impact", "term",
                                     "orientation-summary", "product-outline", "possibility-ecology", "contradictions", "snapshot", "workspace-impact",
                                     "changes", "history"]))
    @click.option("--subject", default=None, help="One repository-relative file path or the operation's subject; product-outline optionally takes an exact goal id; possibility-ecology takes a goal, opportunity, capability or source-condition claim id")
    @click.option("--term", "search_terms", multiple=True, help="Repeat explicit literal OR phrase (search operation only)")
    @click.option("--query-text", default=None,
                  help="Opt-in ranked lexical word overlap (search only; no semantic inference)")
    @click.option("--search-kind", "search_kinds", multiple=True,
                  help="Repeat exact reviewed claim kinds to filter search candidates (search only)")
    @click.option("--include-lesson-context", is_flag=True,
                  help="Also match authored lesson scope, conditions and counterevidence (search with --query-text only)")
    @click.option("--expect-kind", "expected_kinds", multiple=True,
                  help="Repeat claim kinds to assess in the explicit one-hop explain/why neighborhood")
    @click.option("--include-candidates", is_flag=True,
                  help="Include goal-linked possible futures in product-outline only")
    @click.option("--include-source-relationships", is_flag=True,
                  help="Include committed Python importers, tests and top-level symbols for one context-for path")
    @click.option("--symbol", default=None,
                  help="Optional top-level Python symbol for direct references and test candidates (requires --include-source-relationships)")
    @click.option("--method-question", default=None,
                  help="Optional decision question; include authored method precedents in product-outline or possibility-ecology")
    @click.option("--method-limit", type=click.IntRange(1, 25), default=8,
                  help="Maximum candidates per precedent family for --method-question")
    @click.option("--method-lesson", "nominated_lesson_ids", multiple=True,
                  help="Review exact lesson ID alongside --method-question (repeat up to eight)")
    @click.option("--include-method-trials", is_flag=True,
                  help="Include historical trial precedents (requires --method-question)")
    @click.option("--include-js-module-imports", is_flag=True,
                  help="Index optional static JS/TS ESM specifiers in a separate zero-setup cache profile")
    @click.option("--max-js-imports", type=click.IntRange(0, 10000), default=1000,
                  help="Bound opt-in JS/TS source observations (requires --include-js-module-imports)")
    @click.option("--limit", type=click.IntRange(1, 250), default=50)
    @click.option("--depth", type=click.IntRange(0, 4), default=2)
    @click.option("--repo", "repo_dir", type=click.Path(exists=True, file_okay=False, path_type=Path),
                  default=Path("."), show_default=True, help="Any directory inside the Git working tree")
    @click.option("--ref", "ref", default="HEAD", show_default=True, help="Revision to index and query (committed bytes only)")
    @click.option("--repository", "repository_label", default=None,
                  help="Explicit repository label; otherwise derived from origin or the checkout directory")
    @click.option("--index-dir", "index_dir", type=click.Path(path_type=Path), default=None,
                  envvar="SENSEMAKING_INDEX_DIR", show_envvar=True,
                  help="Derived cache directory outside the checkout (default: per-user cache)")
    @click.option("--refresh", is_flag=True, help="Build and verify a replacement for this commit's cached snapshot before publishing it")
    @click.option("--json", "output_json", is_flag=True)
    def semantic_workspace_query(
        paths: tuple[str, ...], operation: str, subject: str | None, search_terms: tuple[str, ...],
        query_text: str | None, search_kinds: tuple[str, ...], expected_kinds: tuple[str, ...],
        include_lesson_context: bool,
        include_candidates: bool, method_question: str | None, method_limit: int,
        nominated_lesson_ids: tuple[str, ...],
        include_method_trials: bool, include_source_relationships: bool, symbol: str | None,
        include_js_module_imports: bool, max_js_imports: int,
        limit: int, depth: int, repo_dir: Path, ref: str,
        repository_label: str | None, index_dir: Path | None, refresh: bool, output_json: bool,
    ) -> None:
        """Query committed reviewed knowledge with no prior build or identity arguments.

        Side effect: builds or reuses a derived index of the committed revision
        (--ref, default HEAD) in a per-user cache outside the checkout (see --index-dir).
        Uncommitted bytes are never indexed; workspace_context reports them.
        """
        from .workspace_knowledge import run_method_context, run_workspace_query

        try:
            if method_question is not None and operation not in {"product-outline", "possibility-ecology"}:
                raise ValueError("--method-question is supported only for product-outline or possibility-ecology")
            if method_question is None and method_limit != 8:
                raise ValueError("--method-limit requires --method-question")
            if include_method_trials and method_question is None:
                raise ValueError("--include-method-trials requires --method-question")
            if nominated_lesson_ids and method_question is None:
                raise ValueError("--method-lesson requires --method-question")
            payload = run_workspace_query(
                repo=repo_dir, ref=ref, operation=operation, paths=paths, subject=subject,
                search_terms=search_terms, expected_kinds=expected_kinds,
                query_text=query_text, search_kinds=search_kinds,
                include_lesson_context=include_lesson_context,
                include_candidates=include_candidates,
                include_source_relationships=include_source_relationships,
                symbol=symbol,
                include_js_module_imports=include_js_module_imports, max_js_imports=max_js_imports,
                limit=limit, depth=depth,
                repository=repository_label, index_dir=index_dir, refresh=refresh,
            )
            if method_question is not None:
                payload["method_precedents"] = run_method_context(
                    repo=repo_dir, ref=payload["target_ref"], question=method_question, limit=method_limit,
                    repository=repository_label, index_dir=index_dir,
                    include_trials=include_method_trials,
                    nominated_lesson_ids=nominated_lesson_ids,
                )
                payload["method_precedents"]["consumer_note"] = (
                    "Optional authored method precedents for this selection; "
                    "applicability is NOT_ESTABLISHED and no selection is made."
                )
        except (ValueError, OSError, UnicodeError) as exc:
            raise click.ClickException(str(exc)) from exc
        _emit(payload, output_json=output_json, statement_first_claims=operation == "search")

    @semantic_group.command(name="verification-plan")
    @click.option("--path", "source_path", required=True,
                  help="One tracked repository-relative Python file")
    @click.option("--symbol", "symbol", required=True,
                  help="One top-level Python function or class in that file")
    @click.option("--limit", type=click.IntRange(1, 250), default=50)
    @click.option("--repo", "repo_dir",
                  type=click.Path(exists=True, file_okay=False, path_type=Path),
                  default=Path("."), show_default=True,
                  help="Any directory inside the Git working tree")
    @click.option("--ref", default="HEAD", show_default=True,
                  help="Revision to index and query (committed bytes only)")
    @click.option("--repository", "repository_label", default=None,
                  help="Explicit repository label; otherwise derived from origin or the checkout directory")
    @click.option("--index-dir", "index_dir", type=click.Path(path_type=Path), default=None,
                  envvar="SENSEMAKING_INDEX_DIR", show_envvar=True,
                  help="Derived cache directory outside the checkout (default: per-user cache)")
    @click.option("--refresh", is_flag=True,
                  help="Build and verify a replacement for this commit's cached snapshot before publishing it")
    @click.option("--inspection-focus", is_flag=True,
                  help="Separate focal test-body syntax from broader authored verification candidates (requires --json)")
    @click.option("--include-workflow-expectations", is_flag=True,
                  help="Inspect committed workflow run blocks mentioning the filename and symbol")
    @click.option("--workflow-term", "workflow_terms", multiple=True,
                  help="Additional literal context in matching workflow steps (repeat up to four)")
    @click.option("--json", "output_json", is_flag=True)
    def semantic_verification_plan(
        source_path: str, symbol: str, limit: int, repo_dir: Path, ref: str,
        repository_label: str | None, index_dir: Path | None, refresh: bool,
        output_json: bool, inspection_focus: bool, include_workflow_expectations: bool,
        workflow_terms: tuple[str, ...],
    ) -> None:
        """Compose authored verification, direct tests and guard scenarios."""
        from .workspace_knowledge import run_verification_plan

        if inspection_focus and not output_json:
            raise click.UsageError("--inspection-focus requires --json")
        try:
            payload = run_verification_plan(
                repo=repo_dir, ref=ref, path=source_path, symbol=symbol,
                limit=limit, repository=repository_label,
                index_dir=index_dir, refresh=refresh,
                inspection_focus=inspection_focus,
                include_workflow_expectations=include_workflow_expectations,
                workflow_terms=workflow_terms,
            )
        except (ValueError, OSError, UnicodeError, KeyError, TypeError) as exc:
            raise click.ClickException(str(exc)) from exc
        _emit(payload, output_json=output_json)

    @semantic_group.command(name="workspace-changes")
    @click.option("--base-ref", required=True,
                  help="Local committed revision to compare with --ref (required)")
    @click.option("--ref", default="HEAD", show_default=True,
                  help="Local committed revision being inspected")
    @click.option("--repo", "repo_dir", type=click.Path(exists=True, file_okay=False, path_type=Path),
                  default=Path("."), show_default=True, help="Any directory inside the Git worktree")
    @click.option("--repository", "repository_label", default=None,
                  help="Optional label; otherwise derived from origin or checkout directory")
    @click.option("--index-dir", "index_dir", type=click.Path(path_type=Path), default=None,
                  envvar="SENSEMAKING_INDEX_DIR", show_envvar=True,
                  help="Derived cache directory outside checkout (default: per-user cache)")
    @click.option("--refresh", is_flag=True, help="Rebuild both committed revision caches")
    @click.option("--limit", type=click.IntRange(1, 250), default=50)
    @click.option("--pr-merge-base", is_flag=True,
                  help="Use the unique Git merge base of --base-ref and --ref as the baseline")
    @click.option("--include-possibility-evolution", is_flag=True,
                  help="Compare authored opportunities and their direct authored context (requires --json)")
    @click.option("--possibility", "possibility_focus", default=None,
                  help="Focus the evolution projection on one BASE or TARGET authored opportunity")
    @click.option("--claim-focus", default=None,
                  help="Compare one exact authored BASE or TARGET claim and its direct context (requires --json)")
    @click.option("--claim-set-focus", multiple=True,
                  help="Compare a union of 1..5 nominated direct claim neighborhoods (requires --json)")
    @click.option("--goal-opportunity-focus", default=None,
                  help="Compare direct and one-specialized-goal opportunity membership (requires --json)")
    @click.option("--include-goal-capability-evolution", is_flag=True,
                  help="Compare retained goal members' explicit required capability routes (requires --goal-opportunity-focus and --json)")
    @click.option("--capability-opportunity-focus", default=None,
                  help="Compare explicit origin and prerequisite roles of opportunities linked to one capability (requires --json)")
    @click.option("--json", "output_json", is_flag=True)
    def semantic_workspace_changes(
        base_ref: str, ref: str, repo_dir: Path, repository_label: str | None,
        index_dir: Path | None, refresh: bool, limit: int, pr_merge_base: bool,
        include_possibility_evolution: bool, output_json: bool,
        possibility_focus: str | None, claim_focus: str | None,
        claim_set_focus: tuple[str, ...], goal_opportunity_focus: str | None,
        include_goal_capability_evolution: bool, capability_opportunity_focus: str | None,
    ) -> None:
        """Compare reviewed semantic knowledge at two commits without preparing a database."""
        if include_possibility_evolution and not output_json:
            raise click.UsageError("--include-possibility-evolution requires --json")
        if possibility_focus is not None and not include_possibility_evolution:
            raise click.UsageError("--possibility requires --include-possibility-evolution")
        if claim_focus is not None and not output_json:
            raise click.UsageError("--claim-focus requires --json")
        if claim_set_focus and not output_json:
            raise click.UsageError("--claim-set-focus requires --json")
        if claim_set_focus and claim_focus is not None:
            raise click.UsageError("--claim-set-focus cannot be combined with --claim-focus")
        if goal_opportunity_focus is not None and not output_json:
            raise click.UsageError("--goal-opportunity-focus requires --json")
        if include_goal_capability_evolution and (goal_opportunity_focus is None or not output_json):
            raise click.UsageError("--include-goal-capability-evolution requires --goal-opportunity-focus and --json")
        if capability_opportunity_focus is not None and not output_json:
            raise click.UsageError("--capability-opportunity-focus requires --json")
        from .workspace_knowledge import run_workspace_changes

        try:
            payload = run_workspace_changes(
                repo=repo_dir, base_ref=base_ref, ref=ref,
                repository=repository_label, index_dir=index_dir,
                refresh=refresh, limit=limit, pr_merge_base=pr_merge_base,
                include_possibility_evolution=include_possibility_evolution,
                possibility_focus=possibility_focus, claim_focus=claim_focus,
                claim_set_focus=claim_set_focus, goal_opportunity_focus=goal_opportunity_focus,
                include_goal_capability_evolution=include_goal_capability_evolution,
                capability_opportunity_focus=capability_opportunity_focus,
            )
        except (ValueError, OSError, UnicodeError) as exc:
            raise click.ClickException(str(exc)) from exc
        _emit(payload, output_json=output_json)


    @semantic_group.command(name="workspace-review-context")
    @click.option("--base-ref", required=True,
                  help="Committed baseline supplying reviewed product intent and file context")
    @click.option("--ref", default="HEAD", show_default=True,
                  help="Committed target revision whose changed paths are inspected")
    @click.option("--repo", "repo_dir",
                  type=click.Path(exists=True, file_okay=False, path_type=Path),
                  default=Path("."), show_default=True)
    @click.option("--repository", "repository_label", default=None,
                  help="Optional identity label; otherwise derived from origin or checkout")
    @click.option("--index-dir", type=click.Path(path_type=Path), default=None,
                  envvar="SENSEMAKING_INDEX_DIR", show_envvar=True,
                  help="Derived index cache outside checkout (default: per-user cache)")
    @click.option("--refresh", is_flag=True, help="Rebuild committed BASE index")
    @click.option("--limit", type=click.IntRange(1, 100), default=25, show_default=True,
                  help="Maximum retrieved records per file and product outline")
    @click.option("--depth", type=click.IntRange(0, 4), default=2)
    @click.option("--max-paths", type=click.IntRange(1, 32), default=8, show_default=True,
                  help="Maximum changed paths to contextualize; committed, then staged, "
                       "unstaged and untracked paths, sorted within each group")
    @click.option("--path", "explicit_paths", multiple=True, metavar="PATH",
                  help="Explicit repository-relative file to review (repeatable, 1..32); "
                       "only these paths are inspected and --max-paths does not apply")
    @click.option("--pr-merge-base", is_flag=True,
                  help="For a PR, use the unique Git merge base of --base-ref and --ref")
    @click.option("--include-candidates", is_flag=True,
                  help="Show goal-linked futures and cited-source overlap in committed review")
    @click.option("--include-worktree", is_flag=True,
                  help="Also inspect staged, unstaged and untracked path names from --ref=HEAD; "
                       "uncommitted source bytes are never indexed")
    @click.option("--source-path", default=None, metavar="PATH",
                  help="Pair committed Python source relationships for one selected review path")
    @click.option("--source-symbol", default=None, metavar="NAME",
                  help="Compare direct symbol reference and test identities (requires --source-path)")
    @click.option("--decision-focus", default=None, metavar="ID",
                  help="Recover a Git-authored BASE decision and bounded linked observation routes")
    @click.option("--scope-only", is_flag=True,
                  help="Return review scope, omission counts and unassessed categories without detail records")
    @click.option("--json", "output_json", is_flag=True)
    def semantic_workspace_review_context(
        base_ref: str, ref: str, repo_dir: Path, repository_label: str | None,
        index_dir: Path | None, refresh: bool, limit: int, depth: int,
        max_paths: int, explicit_paths: tuple[str, ...], pr_merge_base: bool,
        include_candidates: bool, include_worktree: bool, source_path: str | None,
        source_symbol: str | None, decision_focus: str | None, scope_only: bool,
        output_json: bool,
    ) -> None:
        """Prepare BASE context for committed diffs and optional working changes."""
        from .workspace_knowledge import build_review_scope_view, run_workspace_review_context

        try:
            payload = run_workspace_review_context(
                repo=repo_dir, base_ref=base_ref, ref=ref,
                repository=repository_label, index_dir=index_dir,
                refresh=refresh, limit=limit, depth=depth, max_paths=max_paths,
                pr_merge_base=pr_merge_base, include_candidates=include_candidates,
                include_worktree=include_worktree, explicit_paths=explicit_paths,
                source_path=source_path, source_symbol=source_symbol,
                decision_focus=decision_focus,
            )
            if scope_only:
                payload = build_review_scope_view(payload)
        except (ValueError, OSError, UnicodeError) as exc:
            raise click.ClickException(str(exc)) from exc
        _emit(payload, output_json=output_json)

    @semantic_group.command(name="refactor-rename")
    @click.option("--repo", "repo_dir", type=click.Path(exists=True, file_okay=False, path_type=Path),
                  default=Path("."), show_default=True, help="Any directory inside the Git worktree")
    @click.option("--ref", "ref", default="HEAD", show_default=True,
                  help="Committed revision whose source is previewed")
    @click.option("--path", "path", required=True,
                  help="Repository-relative Python file defining the symbol")
    @click.option("--symbol", required=True, help="Existing top-level function or class name")
    @click.option("--to", "new", required=True, help="New Python identifier")
    @click.option("--patch-out", type=click.Path(path_type=Path), default=None,
                  help="Write the verified unified patch to this path")
    @click.option("--json", "output_json", is_flag=True)
    def semantic_refactor_rename(
        repo_dir: Path, ref: str, path: str, symbol: str, new: str,
        patch_out: Path | None, output_json: bool,
    ) -> None:
        """Preview a fail-closed rename patch for one committed Python symbol."""
        from .semantic_architecture.refactor_preview import build_refactor_rename_preview

        try:
            root = repo_dir.resolve()
            target_ref = _git(root, "rev-parse", "--verify", f"{ref}^{{commit}}")
            payload = build_refactor_rename_preview(root, target_ref, path, symbol, new)
        except (ValueError, OSError, UnicodeError) as exc:
            raise click.ClickException(str(exc)) from exc
        if patch_out is not None:
            if payload.get("patch"):
                patch_out.parent.mkdir(parents=True, exist_ok=True)
                patch_out.write_text(payload["patch"], encoding="utf-8", newline="\n")
                payload["patch_out"] = str(patch_out)
            else:
                payload["patch_out"] = None
        _emit(payload, output_json=output_json)


    @semantic_group.command(name="scene-composition")
    @click.option("--repo", "repo_dir", type=click.Path(exists=True, file_okay=False, path_type=Path),
                  default=Path("."), show_default=True)
    @click.option("--ref", default="HEAD", show_default=True)
    @click.option("--scene-path", required=True, help="Repository-relative Godot .tscn file")
    @click.option("--project-root", default=".", show_default=True, help="Literal project.godot parent")
    @click.option("--resource-property", "resource_properties", multiple=True,
                  help="Inspect a named res:// or direct ExtResource node property (up to five)")
    @click.option("--json", "output_json", is_flag=True)
    def semantic_scene_composition(
        repo_dir: Path, ref: str, scene_path: str, project_root: str, output_json: bool,
        resource_properties: tuple[str, ...],
    ) -> None:
        """Inspect literal Godot scene resource declarations and node bindings."""
        from .semantic_architecture.godot_scene import build_scene_composition
        from .semantic_architecture.source_access import (
            workspace_checkout_root, resolve_workspace_commit, validate_workspace_ref,
        )

        try:
            validate_workspace_ref(ref)
            root = workspace_checkout_root(repo_dir.resolve())
            sha = resolve_workspace_commit(root, ref)
            payload = build_scene_composition(
                root, sha, scene_path, project_root=project_root, resource_properties=resource_properties,
            )
        except (ValueError, OSError, UnicodeError, RuntimeError) as exc:
            raise click.ClickException(str(exc)) from exc
        _emit(payload, output_json=output_json)


    @semantic_group.command(name="scene-resource-uses")
    @click.option("--repo", "repo_dir", type=click.Path(exists=True, file_okay=False, path_type=Path),
                  default=Path("."), show_default=True)
    @click.option("--ref", default="HEAD", show_default=True)
    @click.option("--scene-path", "scene_paths", multiple=True,
                  help="Select 1..8 repository-relative Godot .tscn sources")
    @click.option("--scene-scope", default=None,
                  help="Discover up to 64 committed .tscn paths under a literal directory instead")
    @click.option("--resource-path", "resource_paths", multiple=True, required=True,
                  help="Select 1..8 literal target resource paths")
    @click.option("--project-root", default=".", show_default=True, help="Literal project.godot parent")
    @click.option("--resource-property", "resource_properties", multiple=True,
                  help="Inspect a named res:// or direct ExtResource node property (up to five)")
    @click.option("--node-property", "node_properties", multiple=True,
                  help="Retain a named authored expression on a focused node (up to five)")
    @click.option("--json", "output_json", is_flag=True)
    def semantic_scene_resource_uses(
        repo_dir: Path, ref: str, scene_paths: tuple[str, ...],
        resource_paths: tuple[str, ...], project_root: str, output_json: bool,
        resource_properties: tuple[str, ...], scene_scope: str | None,
        node_properties: tuple[str, ...],
    ) -> None:
        """Discover or compare authored resource roles and local configurations."""
        from .semantic_architecture.godot_scene import build_scene_resource_uses
        from .semantic_architecture.source_access import (
            workspace_checkout_root, resolve_workspace_commit, validate_workspace_ref,
        )

        try:
            validate_workspace_ref(ref)
            root = workspace_checkout_root(repo_dir.resolve())
            sha = resolve_workspace_commit(root, ref, literal_objects=True)
            payload = build_scene_resource_uses(
                root, sha, scene_paths, resource_paths, project_root=project_root,
                resource_properties=resource_properties,
                **({"scene_scope": scene_scope} if scene_scope is not None else {}),
                **({"node_properties": node_properties} if node_properties else {}),
            )
        except (ValueError, OSError, UnicodeError, RuntimeError) as exc:
            raise click.ClickException(str(exc)) from exc
        _emit(payload, output_json=output_json)


    @semantic_group.command(name="source-route")
    @click.option("--repo", "repo_dir", type=click.Path(exists=True, file_okay=False, path_type=Path),
                  default=Path("."), show_default=True)
    @click.option("--ref", default="HEAD", show_default=True, help="Exact committed source revision")
    @click.option("--base-ref", default=None, help="Optional committed revision for paired route evidence")
    @click.option("--from-path", required=True, help="Repository-relative starting Python file or package.json")
    @click.option("--to-path", required=True, help="Repository-relative destination Python file or package.json")
    @click.option("--manifest-path", "manifest_paths", multiple=True,
                  help="Package route only: nominate additional committed package.json files (endpoints included)")
    @click.option("--avoid-edge", nargs=2, default=None,
                  help="Single-ref only: exclude one directed source path pair from traversal")
    @click.option("--max-hops", type=click.IntRange(1, 6), default=6, show_default=True)
    @click.option("--max-files", type=click.IntRange(1, 250), default=80, show_default=True)
    @click.option("--json", "output_json", is_flag=True)
    def semantic_source_route(
        repo_dir: Path, ref: str, base_ref: str | None, from_path: str, to_path: str,
        max_hops: int, max_files: int, output_json: bool,
        avoid_edge: tuple[str, str] | None, manifest_paths: tuple[str, ...],
    ) -> None:
        """Find bounded Python import or explicit package declaration routes."""
        from .semantic_architecture.source_relationships import (
            build_source_route, build_source_route_comparison,
        )
        from .semantic_architecture.source_access import (
            workspace_checkout_root as _checkout_root, resolve_workspace_commit as _resolve_commit,
            validate_workspace_ref as _validate_ref_text,
        )

        try:
            _validate_ref_text(ref)
            package_route = from_path.split("/")[-1] == "package.json" and to_path.split("/")[-1] == "package.json"
            if manifest_paths and not package_route:
                raise ValueError("--manifest-path requires two package.json endpoints")
            if package_route:
                from .semantic_architecture.package_routes import build_package_route

                if base_ref is not None:
                    raise ValueError("package routes support single-ref inspection only")
                root = _checkout_root(repo_dir.resolve())
                sha = _resolve_commit(root, ref, literal_objects=True)
                payload = build_package_route(
                    root, sha, from_path, to_path, manifest_paths=manifest_paths,
                    max_hops=max_hops, max_files=max_files, avoid_edge=avoid_edge,
                )
                _emit(payload, output_json=output_json)
                return
            if base_ref is not None:
                if avoid_edge is not None:
                    raise ValueError("--avoid-edge is supported only for single-ref source-route")
                _validate_ref_text(base_ref)
            root = _checkout_root(repo_dir.resolve())
            sha = _resolve_commit(root, ref)
            if base_ref is None:
                payload = build_source_route(
                    root, sha, from_path, to_path, max_hops=max_hops, max_files=max_files,
                    **({"avoid_edge": avoid_edge} if avoid_edge is not None else {}),
                )
            else:
                base_sha = _resolve_commit(root, base_ref)
                payload = build_source_route_comparison(
                    root, base_sha, sha, from_path, to_path,
                    max_hops=max_hops, max_files=max_files,
                )
        except (ValueError, OSError, UnicodeError, RuntimeError) as exc:
            raise click.ClickException(str(exc)) from exc
        _emit(payload, output_json=output_json)


    @semantic_group.command(name="knowledge-intervention-draft")
    @click.option("--repo", "repo_dir", type=click.Path(exists=True, file_okay=False, path_type=Path),
                  default=Path("."), show_default=True)
    @click.option("--ref", default="HEAD", show_default=True, help="Exact committed intervention base")
    @click.option("--file", "mappings", multiple=True, required=True,
                  help="Explicit repository-relative source#destination; repeat 1..8 times")
    @click.option("--output", "output_path", required=True, type=click.Path(dir_okay=False, path_type=Path),
                  help="New exclusive .patch outside the target checkout")
    @click.option("--knowledge-composition-path", "composition_paths", multiple=True,
                  help="Optional explicit A partition for joint co-design")
    @click.option("--limit", type=click.IntRange(1, 100), default=25, show_default=True)
    @click.option("--json", "output_json", is_flag=True)
    def semantic_knowledge_intervention_draft(
        repo_dir: Path, ref: str, mappings: tuple[str, ...], output_path: Path,
        composition_paths: tuple[str, ...], limit: int, output_json: bool,
    ) -> None:
        """Construct and rehearse a detached source/knowledge intervention patch."""
        from .knowledge_intervention import construct_knowledge_intervention

        try:
            payload = construct_knowledge_intervention(
                repo=repo_dir, ref=ref, mappings=mappings, output_path=output_path,
                composition_paths=composition_paths, limit=limit,
            )
        except (ValueError, OSError, UnicodeError, RuntimeError) as exc:
            raise click.ClickException(str(exc)) from exc
        _emit(payload, output_json=output_json)


    @semantic_group.command(name="intervention-extract")
    @click.option("--repo", "repo_dir", type=click.Path(exists=True, file_okay=False, path_type=Path),
                  default=Path("."), show_default=True)
    @click.option("--ref", required=True, help="Exact committed BASE SHA of the parent patch")
    @click.option("--onto", "onto_ref", help="Distinct exact committed BASE SHA for non-pack files with unchanged preimages")
    @click.option("--patch-file", required=True, type=click.Path(exists=True, dir_okay=False, path_type=Path))
    @click.option("--retain-path", "retained_paths", multiple=True, required=True,
                  help="Explicit strict subset of changed complete file paths; repeat 1..7 times")
    @click.option("--knowledge-pack", "knowledge_packs", multiple=True,
                  help="Nominate every changed direct knowledge pack in the parent patch")
    @click.option("--output", "output_path", required=True, type=click.Path(dir_okay=False, path_type=Path),
                  help="New exclusive .patch outside the target checkout")
    @click.option("--limit", type=click.IntRange(1, 100), default=25, show_default=True)
    @click.option("--json", "output_json", is_flag=True)
    def semantic_intervention_extract(
        repo_dir: Path, ref: str, patch_file: Path, retained_paths: tuple[str, ...],
        knowledge_packs: tuple[str, ...], output_path: Path, limit: int, output_json: bool,
        onto_ref: str | None,
    ) -> None:
        """Construct a separately rehearsed exact file subset of a detached patch."""
        from .knowledge_intervention import extract_intervention

        try:
            payload = extract_intervention(
                repo=repo_dir, ref=ref, patch_file=patch_file,
                retained_paths=retained_paths, knowledge_packs=knowledge_packs,
                output_path=output_path, limit=limit, onto_ref=onto_ref,
            )
        except (ValueError, OSError, UnicodeError, RuntimeError) as exc:
            raise click.ClickException(str(exc)) from exc
        _emit(payload, output_json=output_json)


    @semantic_group.command(name="intervention-compose")
    @click.option("--repo", "repo_dir", type=click.Path(exists=True, file_okay=False, path_type=Path),
                  default=Path("."), show_default=True)
    @click.option("--ref", required=True, help="Exact committed BASE SHA for both components")
    @click.option("--patch-a", required=True, type=click.Path(exists=True, dir_okay=False, path_type=Path))
    @click.option("--patch-b", required=True, type=click.Path(exists=True, dir_okay=False, path_type=Path))
    @click.option("--knowledge-pack-a", multiple=True, help="Explicit changed knowledge packs in A")
    @click.option("--knowledge-pack-b", multiple=True, help="Explicit changed knowledge packs in B")
    @click.option("--shared-path", multiple=True,
                  help="Explicit identical non-knowledge overlap; nominate every shared path")
    @click.option("--resolved-patch", type=click.Path(exists=True, dir_okay=False, path_type=Path),
                  help="Explicit full joint patch for divergent overlap; not an automatic merge")
    @click.option("--resolved-path", multiple=True,
                  help="Nominate every divergent overlap; shared knowledge packs must be nominated in both components")
    @click.option("--output", "output_path", required=True, type=click.Path(dir_okay=False, path_type=Path),
                  help="New exclusive .patch outside the target checkout")
    @click.option("--call-contract-focus", multiple=True,
                  help="Optional 2..8 changed or unchanged Python path#symbol nominations")
    @click.option("--include-unchanged-contract-consumers", is_flag=True)
    @click.option("--compare-component-contracts", is_flag=True,
                  help="Compare the same nominated declarations and identical contributed calls in each component and the joint overlay")
    @click.option("--limit", type=click.IntRange(1, 100), default=25, show_default=True)
    @click.option("--json", "output_json", is_flag=True)
    def semantic_intervention_compose(
        repo_dir: Path, ref: str, patch_a: Path, patch_b: Path,
        knowledge_pack_a: tuple[str, ...], knowledge_pack_b: tuple[str, ...],
        shared_path: tuple[str, ...],
        resolved_patch: Path | None, resolved_path: tuple[str, ...],
        output_path: Path, call_contract_focus: tuple[str, ...],
        include_unchanged_contract_consumers: bool, compare_component_contracts: bool,
        limit: int, output_json: bool,
    ) -> None:
        """Construct a detached candidate from complementary patches."""
        from .knowledge_intervention import compose_interventions

        try:
            payload = compose_interventions(
                repo=repo_dir, ref=ref, patch_a=patch_a, patch_b=patch_b,
                knowledge_packs_a=knowledge_pack_a, knowledge_packs_b=knowledge_pack_b,
                shared_paths=shared_path,
                resolved_patch=resolved_patch, resolved_paths=resolved_path,
                output_path=output_path, call_contract_focuses=call_contract_focus,
                include_unchanged_contract_consumers=include_unchanged_contract_consumers,
                compare_component_call_contracts=compare_component_contracts,
                limit=limit,
            )
        except (ValueError, OSError, UnicodeError, RuntimeError) as exc:
            raise click.ClickException(str(exc)) from exc
        _emit(payload, output_json=output_json)


    @semantic_group.command(name="patch-rehearsal")
    @click.option("--repo", "repo_dir", type=click.Path(exists=True, file_okay=False, path_type=Path),
                  default=Path("."), show_default=True)
    @click.option("--ref", default="HEAD", show_default=True, help="Committed patch base")
    @click.option("--patch-file", required=True, type=click.Path(exists=True, dir_okay=False, path_type=Path))
    @click.option("--knowledge-proposal", default=None,
                  help="Opt into co-design with one new direct .sensemaking/knowledge/*.json pack")
    @click.option("--knowledge-update", default=None,
                  help="Opt into co-design revising one existing direct .sensemaking/knowledge/*.json pack")
    @click.option("--knowledge-pack", "knowledge_pack_set", multiple=True,
                  help="Joint co-design: nominate all 2..8 changed direct knowledge packs")
    @click.option("--knowledge-composition-path", "knowledge_composition_paths", multiple=True,
                  help="Select A's changed paths; compare A, complementary B and joint co-design")
    @click.option("--possibility", default=None,
                  help="Existing BASE opportunity claim for prerequisite and patch-path context")
    @click.option("--include-possibility-revisit", is_flag=True,
                  help="Compare the nominated BASE possibility\'s explicit revisit references against verified patch bytes")
    @click.option("--include-revisit-sweep", is_flag=True,
                  help="Compare every BASE opportunity\'s explicit revisit references with verified patch bytes; no focus needed")
    @click.option("--source-path", default=None,
                  help="One actual changed Python file for focal BASE/overlay guard comparison")
    @click.option("--source-symbol", default=None,
                  help="One top-level Python symbol (requires --source-path)")
    @click.option("--include-unchanged-consumers", is_flag=True,
                  help="Reuse byte-verified unchanged direct BASE callers for focal guard comparison")
    @click.option("--include-call-contract", is_flag=True,
                  help="Compare visible explicit call shapes against both focal declarations")
    @click.option("--call-contract-focus", "call_contract_focuses", multiple=True,
                  help="Nominate 2..8 changed or unchanged Python path#symbol contracts")
    @click.option("--include-unchanged-contract-consumers", is_flag=True,
                  help="Include bounded byte-verified unchanged BASE caller evidence for each contract focus")
    @click.option("--design-claim", "design_claims", multiple=True,
                  help="Inspect 1..8 exact IDs and incident relations across explicitly nominated co-design packs")
    @click.option("--scene-focus", "scene_focuses", multiple=True,
                  help="Inspect 1..8 explicit committed Godot scene paths in BASE and candidate")
    @click.option("--scene-resource", help="One literal resource path for scene rehearsal")
    @click.option("--scene-node-property", "scene_node_properties", multiple=True,
                  help="Nominate 1..5 authored node properties for scene rehearsal")
    @click.option("--scene-project-root", default=".", help="Literal Godot project root for scene rehearsal")
    @click.option("--source-route", "source_route_pairs", nargs=2, multiple=True,
                  metavar="FROM_PATH TO_PATH",
                  help="Compare 1..4 explicit directed Python route questions against literal BASE and verified patch bytes")
    @click.option("--include-verification-plan", is_flag=True,
                  help="Compose BASE verification candidates and candidate guard comparisons for nominated focuses")
    @click.option("--allow-source-additions", is_flag=True,
                  help="Admit contained regular text additions without knowledge co-design")
    @click.option("--plan-call-migration", is_flag=True,
                  help="Find a static file order and return per-file patches from a Git diff (1..8 changed declaration focuses)")
    @click.option("--call-contract-stage-path", "call_contract_stage_paths", multiple=True,
                  help="Select candidate bytes for 1..8 changed Python paths in a hypothetical contract-set stage")
    @click.option("--claim-evidence", default=None,
                  help="Partition one exact reviewed BASE claim's local source evidence against the patch")
    @click.option("--claim-set-evidence", multiple=True,
                  help="Nominate 2..8 distinct exact BASE claims (repeat option) for shared evidence")
    @click.option("--include-claim-relation-delta", is_flag=True,
                  help="Inspect direct authored relation changes for nominated claims in the co-design pack")
    @click.option("--decision-focus", default=None, metavar="ID",
                  help="Compose an exact Git-authored BASE decision with actual disposable patch review")
    @click.option("--limit", type=click.IntRange(1, 100), default=25, show_default=True)
    @click.option("--json", "output_json", is_flag=True)
    def semantic_patch_rehearsal(
        repo_dir: Path, ref: str, patch_file: Path, limit: int, output_json: bool,
        knowledge_proposal: str | None, possibility: str | None,
        knowledge_update: str | None, source_path: str | None,
        source_symbol: str | None, include_unchanged_consumers: bool,
        include_call_contract: bool, call_contract_focuses: tuple[str, ...],
        call_contract_stage_paths: tuple[str, ...], plan_call_migration: bool,
        include_unchanged_contract_consumers: bool, include_verification_plan: bool,
        allow_source_additions: bool,
        claim_evidence: str | None, claim_set_evidence: tuple[str, ...],
        include_claim_relation_delta: bool, knowledge_pack_set: tuple[str, ...],
        knowledge_composition_paths: tuple[str, ...], decision_focus: str | None,
        include_possibility_revisit: bool, include_revisit_sweep: bool,
        source_route_pairs: tuple[tuple[str, str], ...],
        scene_focuses: tuple[str, ...], scene_resource: str | None,
        scene_node_properties: tuple[str, ...], scene_project_root: str,
        design_claims: tuple[str, ...],
    ) -> None:
        """Rehearse an explicit text patch and inspect BASE-only review context."""
        from .patch_rehearsal import rehearse_patch

        try:
            payload = rehearse_patch(
                repo=repo_dir, ref=ref, patch_file=patch_file, limit=limit,
                knowledge_proposal=knowledge_proposal, possibility=possibility,
                knowledge_update=knowledge_update,
                source_path=source_path, source_symbol=source_symbol,
                include_unchanged_consumers=include_unchanged_consumers,
                include_call_contract=include_call_contract,
                call_contract_focuses=call_contract_focuses,
                call_contract_stage_paths=call_contract_stage_paths,
                **({"plan_call_migration": True} if plan_call_migration else {}),
                include_unchanged_contract_consumers=include_unchanged_contract_consumers,
                include_verification_plan=include_verification_plan,
                allow_source_additions=allow_source_additions,
                claim_evidence=claim_evidence, claim_evidence_set=claim_set_evidence,
                include_claim_relation_delta=include_claim_relation_delta,
                knowledge_pack_set=knowledge_pack_set,
                knowledge_composition_paths=knowledge_composition_paths,
                decision_focus=decision_focus,
                include_possibility_revisit=include_possibility_revisit,
                include_revisit_sweep=include_revisit_sweep,
                source_route_pairs=source_route_pairs,
                **({"design_claims": design_claims} if design_claims else {}),
                **({"scene_focuses": scene_focuses, "scene_resource": scene_resource,
                    "scene_node_properties": scene_node_properties, "scene_project_root": scene_project_root}
                   if scene_focuses or scene_resource is not None or scene_node_properties or scene_project_root != "." else {}),
            )
        except (ValueError, OSError, UnicodeError, RuntimeError) as exc:
            raise click.ClickException(str(exc)) from exc
        _emit(payload, output_json=output_json)


    @semantic_group.command(name="patch-rehearsal-contrast")
    @click.option("--repo", "repo_dir", type=click.Path(exists=True, file_okay=False, path_type=Path),
                  default=Path("."), show_default=True)
    @click.option("--ref", required=True, help="Exact committed BASE SHA shared by both candidates")
    @click.option("--patch-a", required=True, type=click.Path(exists=True, dir_okay=False, path_type=Path))
    @click.option("--patch-b", required=True, type=click.Path(exists=True, dir_okay=False, path_type=Path))
    @click.option("--possibility", help="Optional exact BASE opportunity claim")
    @click.option("--decision-focus", help="Optional exact Git-authored BASE decision claim")
    @click.option("--claim-set-evidence", multiple=True,
                  help="Optional 2..8 distinct exact BASE claims assessed independently for both patches")
    @click.option("--knowledge-proposal-a", help="One new direct candidate A knowledge pack")
    @click.option("--knowledge-proposal-b", help="One new direct candidate B knowledge pack")
    @click.option("--knowledge-update-a", help="One existing direct candidate A knowledge pack")
    @click.option("--knowledge-update-b", help="One existing direct candidate B knowledge pack")
    @click.option("--knowledge-pack-a", multiple=True, help="Candidate A joint co-design: 2..8 explicit packs")
    @click.option("--knowledge-pack-b", multiple=True, help="Candidate B joint co-design: 2..8 explicit packs")
    @click.option("--allow-source-additions-a", is_flag=True, help="Candidate A bounded source additions only")
    @click.option("--allow-source-additions-b", is_flag=True, help="Candidate B bounded source additions only")
    @click.option("--call-contract-focus-a", multiple=True,
                  help="Candidate A: 2..8 changed or unchanged Python path#symbol nominations")
    @click.option("--call-contract-focus-b", multiple=True,
                  help="Candidate B: 2..8 changed or unchanged Python path#symbol nominations")
    @click.option("--include-unchanged-contract-consumers-a", is_flag=True,
                  help="Candidate A: byte-verified unchanged BASE direct-call witnesses")
    @click.option("--include-unchanged-contract-consumers-b", is_flag=True,
                  help="Candidate B: byte-verified unchanged BASE direct-call witnesses")
    @click.option("--design-claim", "design_claims", multiple=True,
                  help="Inspect 1..8 exact IDs and incident relations across explicitly nominated co-design packs")
    @click.option("--scene-focus", "scene_focuses", multiple=True,
                  help="Inspect 1..8 explicit committed Godot scene paths in BASE and candidate")
    @click.option("--scene-resource", help="One literal resource path for scene rehearsal")
    @click.option("--scene-node-property", "scene_node_properties", multiple=True,
                  help="Nominate 1..5 authored node properties for scene rehearsal")
    @click.option("--scene-project-root", default=".", help="Literal Godot project root for scene rehearsal")
    @click.option("--source-route", "source_route_pairs", nargs=2, multiple=True,
                  help="Compare 1..4 identical directed Python path pairs in both candidate overlays")
    @click.option("--limit", type=click.IntRange(1, 100), default=25, show_default=True)
    @click.option("--json", "output_json", is_flag=True)
    def semantic_patch_rehearsal_contrast(
        repo_dir: Path, ref: str, patch_a: Path, patch_b: Path,
        possibility: str | None, decision_focus: str | None, claim_set_evidence: tuple[str, ...],
        limit: int, output_json: bool,
        knowledge_proposal_a: str | None, knowledge_proposal_b: str | None,
        knowledge_update_a: str | None, knowledge_update_b: str | None,
        knowledge_pack_a: tuple[str, ...], knowledge_pack_b: tuple[str, ...],
        allow_source_additions_a: bool, allow_source_additions_b: bool,
        call_contract_focus_a: tuple[str, ...], call_contract_focus_b: tuple[str, ...],
        include_unchanged_contract_consumers_a: bool,
        include_unchanged_contract_consumers_b: bool,
        source_route_pairs: tuple[tuple[str, str], ...],
        scene_focuses: tuple[str, ...], scene_resource: str | None,
        scene_node_properties: tuple[str, ...], scene_project_root: str,
        design_claims: tuple[str, ...],
    ) -> None:
        """Contrast two actual patch candidates on one BASE; retained premises optional."""
        from .prospective_contrast import rehearse_intervention_contrast

        try:
            payload = rehearse_intervention_contrast(
                repo=repo_dir, ref=ref, patch_a=patch_a, patch_b=patch_b,
                possibility=possibility, decision_focus=decision_focus,
                claim_evidence_set=claim_set_evidence, limit=limit,
                knowledge_proposal_a=knowledge_proposal_a, knowledge_proposal_b=knowledge_proposal_b,
                knowledge_update_a=knowledge_update_a, knowledge_update_b=knowledge_update_b,
                knowledge_pack_set_a=knowledge_pack_a, knowledge_pack_set_b=knowledge_pack_b,
                allow_source_additions_a=allow_source_additions_a,
                allow_source_additions_b=allow_source_additions_b,
                call_contract_focuses_a=call_contract_focus_a,
                call_contract_focuses_b=call_contract_focus_b,
                include_unchanged_contract_consumers_a=include_unchanged_contract_consumers_a,
                include_unchanged_contract_consumers_b=include_unchanged_contract_consumers_b,
                source_route_pairs=source_route_pairs,
                **({"design_claims": design_claims} if design_claims else {}),
                **({"scene_focuses": scene_focuses, "scene_resource": scene_resource,
                    "scene_node_properties": scene_node_properties, "scene_project_root": scene_project_root}
                   if scene_focuses or scene_resource is not None or scene_node_properties or scene_project_root != "." else {}),
            )
        except (ValueError, OSError, UnicodeError, RuntimeError) as exc:
            raise click.ClickException(str(exc)) from exc
        _emit(payload, output_json=output_json)


    @semantic_group.command(name="knowledge-view-export")
    @click.option("--db", "db_path", required=True, type=click.Path(exists=True, dir_okay=False, path_type=Path))
    @click.option("--repository", "repository_id", required=True)
    @click.option("--target-ref", required=True, help="Exact indexed Git revision; not the active worktree")
    @click.option("--focus-ref", required=True, help="Existing claim ID in the indexed snapshot")
    @click.option("--question", default="Inspect source-qualified relationships")
    @click.option("--depth", type=click.IntRange(1, 4), default=1,
                  help="Explicit-edge traversal depth; 1 uses the direct explain neighborhood")
    @click.option("--max-nodes", type=click.IntRange(1, 250), default=80)
    @click.option("--max-edges", type=click.IntRange(0, 250), default=160)
    @click.option("--format", "format_name", type=click.Choice(["json", "html"]), default="json")
    @click.option("--output", "output_path", required=True, type=click.Path(dir_okay=False, path_type=Path))
    @click.option("--json", "output_json", is_flag=True)
    def semantic_knowledge_view_export(
        db_path: Path, repository_id: str, target_ref: str, focus_ref: str,
        question: str, depth: int, max_nodes: int, max_edges: int,
        format_name: str, output_path: Path, output_json: bool,
    ) -> None:
        """Export a bounded read-only graph view, not a new canonical knowledge record."""
        from .semantic_architecture.knowledge_store import query_knowledge
        from .semantic_architecture.knowledge_view import (
            build_graph_exploration_view, render_graph_view_html,
        )

        try:
            if not output_path.parent.is_dir() or output_path.exists() or output_path.is_symlink():
                raise ValueError("output parent must exist and output file must not already exist")
            if output_path.resolve() == db_path.resolve():
                raise ValueError("cannot overwrite the knowledge index")
            output_parts = output_path.resolve().parts
            if any(output_parts[i:i + 2] == (".sensemaking", "knowledge")
                   for i in range(len(output_parts) - 1)):
                raise ValueError("graph views must not be written into reviewed knowledge")
            if output_path.suffix.lower() != (".html" if format_name == "html" else ".json"):
                raise ValueError("output file suffix must match --format")
            query = query_knowledge(
                db_path,
                repository=repository_id, target_ref=target_ref,
                operation="explain" if depth == 1 else "impact",
                subject=focus_ref, limit=250, depth=depth,
            )
            view = build_graph_exploration_view(
                query, question=question, focus_ref=focus_ref,
                max_nodes=max_nodes, max_edges=max_edges,
            )
            contents = (
                render_graph_view_html(view)
                if format_name == "html"
                else json.dumps(view, ensure_ascii=True, sort_keys=True, indent=2) + "\n"
            )
            output_path.write_text(contents, encoding="utf-8")
        except (ValueError, OSError, UnicodeError, KeyError, TypeError) as exc:
            raise click.ClickException(str(exc)) from exc
        _emit({
            "code": "SEMANTIC_GRAPH_VIEW_EXPORTED",
            "repository": view["repository"], "target_ref": view["target_ref"],
            "focus_ref": view["focus_ref"], "format": format_name,
            "output": str(output_path), "nodes": len(view["nodes"]),
            "edges": len(view["edges"]), "coverage": view["coverage"],
            "semantic_truth_established": False, "action_authorized": False,
        }, output_json=output_json)

    @semantic_group.command(name="knowledge-view-render")
    @click.option("--input", "input_path", required=True, type=click.Path(exists=True, dir_okay=False, path_type=Path))
    @click.option("--output", "output_path", required=True, type=click.Path(dir_okay=False, path_type=Path))
    @click.option("--json", "output_json", is_flag=True)
    def semantic_knowledge_view_render(
        input_path: Path, output_path: Path, output_json: bool,
    ) -> None:
        """Render a checked-format source-attributed view; original semantic truth unverified."""
        from .semantic_architecture.knowledge_view import (
            render_graph_view_html, validate_graph_exploration_view,
        )

        try:
            if input_path.stat().st_size > 4_000_000:
                raise ValueError("graph view input exceeds 4 MB")
            if not output_path.parent.is_dir() or output_path.exists() or output_path.is_symlink():
                raise ValueError("output parent must exist and output file must not already exist")
            if output_path.suffix.lower() != ".html":
                raise ValueError("render output must be .html")
            output_parts = output_path.resolve().parts
            if any(output_parts[i:i + 2] == (".sensemaking", "knowledge")
                   for i in range(len(output_parts) - 1)):
                raise ValueError("graph views must not be written into reviewed knowledge")
            data = json.loads(input_path.read_text(encoding="utf-8"))
            view = validate_graph_exploration_view(data)
            html = render_graph_view_html(view)
            output_path.write_text(html, encoding="utf-8")
        except (ValueError, OSError, UnicodeError, KeyError, TypeError, json.JSONDecodeError) as exc:
            raise click.ClickException(str(exc)) from exc
        _emit({
            "code": "SEMANTIC_GRAPH_VIEW_RENDERED",
            "repository": view["repository"], "target_ref": view["target_ref"],
            "focus_ref": view["focus_ref"], "output": str(output_path),
            "source_truth_verified": False, "action_authorized": False,
        }, output_json=output_json)

    @semantic_group.command(name="knowledge-audit")
    @click.option("--db", "db_path", required=True, type=click.Path(exists=True, dir_okay=False, path_type=Path))
    @click.option("--repo", "repo_root", required=True, type=click.Path(exists=True, file_okay=False, path_type=Path))
    @click.option("--repository", "repository_id", required=True)
    @click.option("--indexed-ref", required=True, help="Historical snapshot already in SQLite")
    @click.option("--current-ref", required=True, help="Exact clean Git HEAD currently checked out (any local commit with --temporary-checkout)")
    @click.option("--limit", type=click.IntRange(1, 500), default=100)
    @click.option("--temporary-checkout", is_flag=True, help="Read --current-ref from a temporary detached worktree outside --repo, so the active checkout may be dirty or at another commit; only committed bytes are read")
    @click.option("--json", "output_json", is_flag=True)
    def semantic_knowledge_audit(
        db_path: Path, repo_root: Path, repository_id: str,
        indexed_ref: str, current_ref: str, limit: int, temporary_checkout: bool, output_json: bool,
    ) -> None:
        """Audit source drift without deciding whether historical claims remain valid."""
        from .semantic_architecture.knowledge_store import audit_knowledge_sources

        try:
            disclosure = _temporary_checkout_disclosure(repo_root, current_ref) if temporary_checkout else {}
            with _pinned_source(repo_root, current_ref, temporary_checkout) as source_root:
                payload = audit_knowledge_sources(
                    db_path, repository=repository_id, indexed_ref=indexed_ref,
                    current_repo_root=source_root, current_ref=current_ref, limit=limit,
                )
                payload.update(disclosure)
        except (ValueError, OSError, UnicodeError) as exc:
            raise _refusal(exc, temporary_checkout=temporary_checkout) from exc
        payload["code"] = "SEMANTIC_KNOWLEDGE_SOURCE_AUDIT"
        _emit(payload, output_json=output_json)

    @semantic_group.command(name="impact-preview")
    @click.option("--repo", "repo_root", required=True, type=click.Path(exists=True, file_okay=False, path_type=Path))
    @click.option("--target-ref", required=True, help="Full SHA of checked-out clean Git HEAD")
    @click.option("--subject", required=True, help="Explicit literal change subject")
    @click.option("--related-term", "related_terms", multiple=True, help="Additional caller-selected literal term")
    @click.option("--include-glob", "include_globs", multiple=True, default=("*",), help="Explicit source scope glob")
    @click.option("--max-matches", type=click.IntRange(1, 2000), default=100, show_default=True)
    @click.option("--output", type=click.Path(path_type=Path), default=None)
    @click.option("--json", "output_json", is_flag=True)
    def semantic_impact_preview(
        repo_root: Path,
        target_ref: str,
        subject: str,
        related_terms: tuple[str, ...],
        include_globs: tuple[str, ...],
        max_matches: int,
        output: Path | None,
        output_json: bool,
    ) -> None:
        """Preview Grounding Pack claims and candidate source mentions, never infer impacts."""
        try:
            result = build_impact_preview(
                repo_root, target_ref=target_ref, subject=subject,
                related_terms=related_terms, include_globs=include_globs,
                max_matches=max_matches,
            )
        except (ValueError, OSError, UnicodeError) as exc:
            raise click.ClickException(str(exc)) from exc
        payload = to_dict(result)
        payload["code"] = "SEMANTIC_IMPACT_PREVIEW"
        _write_payload(output, payload)
        _emit(payload, output_json=output_json)

    @semantic_group.command(name="probe")
    @click.option("--repo", "repo_root", required=True, type=click.Path(exists=True, file_okay=False, path_type=Path))
    @click.option("--target-ref", required=True, help="Explicit repository snapshot/ref identity")
    @click.option(
        "--kind",
        type=click.Choice(["file-containment", "python-imports", "manifest-dependencies", "exact-search"]),
        required=True,
    )
    @click.option("--pattern", default=None, help="Literal pattern required by exact-search")
    @click.option("--include-glob", default="*", show_default=True, help="File glob for exact-search")
    @click.option("--output", type=click.Path(path_type=Path), default=None, help="Optional JSON output file")
    @click.option("--json", "output_json", is_flag=True, help="Emit one-line JSON")
    def semantic_probe(
        repo_root: Path,
        target_ref: str,
        kind: str,
        pattern: str | None,
        include_glob: str,
        output: Path | None,
        output_json: bool,
    ) -> None:
        """Collect a declared mechanical observation set from repository bytes."""
        probes: dict[str, Callable[..., Any]] = {
            "file-containment": probe_file_containment,
            "python-imports": probe_python_imports,
            "manifest-dependencies": probe_manifest_dependencies,
        }
        if kind == "exact-search":
            if not pattern:
                raise click.ClickException("--pattern is required for --kind exact-search")
            result = probe_exact_search(
                repo_root,
                target_ref=target_ref,
                pattern=pattern,
                include_glob=include_glob,
            )
        else:
            result = probes[kind](repo_root, target_ref=target_ref)
        payload = to_dict(result)
        payload["code"] = "SEMANTIC_PROBE_COMPLETE"
        _write_payload(output, payload)
        _emit(payload, output_json=output_json)

    @semantic_group.command(name="map-build")
    @click.option("--map-id", required=True)
    @click.option("--target-ref", required=True)
    @click.option(
        "--observations",
        "observation_paths",
        multiple=True,
        required=True,
        type=click.Path(exists=True, dir_okay=False, path_type=Path),
        help="One or more semantic probe JSON results",
    )
    @click.option("--claim-ref", "claim_refs", multiple=True)
    @click.option("--uncertainty-ref", "uncertainty_refs", multiple=True)
    @click.option("--limit", "limits", multiple=True)
    @click.option("--output", type=click.Path(path_type=Path), required=True)
    @click.option("--json", "output_json", is_flag=True)
    def semantic_map_build(
        map_id: str,
        target_ref: str,
        observation_paths: tuple[Path, ...],
        claim_refs: tuple[str, ...],
        uncertainty_refs: tuple[str, ...],
        limits: tuple[str, ...],
        output: Path,
        output_json: bool,
    ) -> None:
        """Build a bounded map from supplied observations; infer no architecture."""
        observations: list[SemanticObservation] = []
        for path in observation_paths:
            observations.extend(_read_probe_observations(path))
        try:
            result = build_repository_semantic_map(
                map_id=map_id,
                target_ref=target_ref,
                observations=observations,
                claim_refs=claim_refs,
                uncertainty_refs=uncertainty_refs,
                explicit_limits=limits,
            )
        except ValueError as exc:
            raise click.ClickException(str(exc)) from exc
        payload = to_dict(result)
        payload["code"] = "REPOSITORY_SEMANTIC_MAP_BUILT"
        _write_payload(output, payload)
        _emit(payload, output_json=output_json)

    @semantic_group.command(name="state-append")
    @click.option("--state-file", required=True, type=click.Path(path_type=Path))
    @click.option("--entry-id", required=True)
    @click.option("--source-skill", required=True)
    @click.option("--artifact-ref", required=True)
    @click.option("--target-ref", required=True)
    @click.option("--profile-ref", default=None)
    @click.option("--evidence-ref", "evidence_refs", multiple=True)
    @click.option("--claim-ref", "claim_refs", multiple=True)
    @click.option("--uncertainty-ref", "uncertainty_refs", multiple=True)
    @click.option("--parent", "parent_entry_ids", multiple=True)
    @click.option("--note", "notes", multiple=True)
    @click.option("--json", "output_json", is_flag=True)
    def semantic_state_append(
        state_file: Path,
        entry_id: str,
        source_skill: str,
        artifact_ref: str,
        target_ref: str,
        profile_ref: str | None,
        evidence_refs: tuple[str, ...],
        claim_refs: tuple[str, ...],
        uncertainty_refs: tuple[str, ...],
        parent_entry_ids: tuple[str, ...],
        notes: tuple[str, ...],
        output_json: bool,
    ) -> None:
        """Append references to semantic work without copying hidden reasoning."""
        store = SemanticStateStore(state_file)
        try:
            digest = store.append(
                SemanticStateEntry(
                    entry_id=entry_id,
                    source_skill=source_skill,
                    artifact_ref=artifact_ref,
                    target_ref=target_ref,
                    semantic_profile_ref=profile_ref,
                    evidence_refs=evidence_refs,
                    claim_refs=claim_refs,
                    uncertainty_refs=uncertainty_refs,
                    parent_entry_ids=parent_entry_ids,
                    notes=notes,
                )
            )
        except ValueError as exc:
            raise click.ClickException(str(exc)) from exc
        _emit(
            {
                "ok": True,
                "code": "SEMANTIC_STATE_APPENDED",
                "entry_id": entry_id,
                "entry_digest": digest,
                "semantic_truth_established": False,
            },
            output_json=output_json,
        )

    @semantic_group.command(name="state-show")
    @click.option("--state-file", required=True, type=click.Path(exists=True, dir_okay=False, path_type=Path))
    @click.option("--json", "output_json", is_flag=True)
    def semantic_state_show(state_file: Path, output_json: bool) -> None:
        """Show and validate the cross-Skill companion state chain."""
        records, diagnostics = SemanticStateStore(state_file).load_raw()
        _emit(
            {
                "ok": not diagnostics,
                "code": "SEMANTIC_STATE_VALID" if not diagnostics else "SEMANTIC_STATE_INVALID",
                "records": records,
                "diagnostics": [to_dict(item) for item in diagnostics],
                "semantic_truth_established": False,
            },
            output_json=output_json,
        )
        if diagnostics:
            raise click.exceptions.Exit(3)

    @semantic_group.command(name="conformance")
    @click.option("--manifests-dir", required=True, type=click.Path(exists=True, file_okay=False, path_type=Path))
    @click.option("--domain-packs-dir", default=None, type=click.Path(exists=True, file_okay=False, path_type=Path))
    @click.option("--repo-root", default=None, type=click.Path(exists=True, file_okay=False, path_type=Path))
    @click.option("--json", "output_json", is_flag=True)
    def semantic_conformance(
        manifests_dir: Path,
        domain_packs_dir: Path | None,
        repo_root: Path | None,
        output_json: bool,
    ) -> None:
        """Validate manifest/ontology consistency without judging Skill quality."""
        result = validate_conformance(
            manifests_dir,
            domain_packs_dir=domain_packs_dir,
            repo_root=repo_root,
        )
        payload = {
            "ok": result.valid,
            "code": "SEMANTIC_CONFORMANCE_VALID" if result.valid else "SEMANTIC_CONFORMANCE_INVALID",
            "skill_manifest_count": result.skill_manifest_count,
            "domain_pack_count": result.domain_pack_count,
            "diagnostics": [to_dict(item) for item in result.diagnostics],
            "semantic_truth_established": False,
        }
        _emit(payload, output_json=output_json)
        if not result.valid:
            raise click.exceptions.Exit(3)

    @semantic_group.command(name="catalog")
    @click.option("--manifests-dir", required=True, type=click.Path(exists=True, file_okay=False, path_type=Path))
    @click.option("--domain-packs-dir", default=None, type=click.Path(exists=True, file_okay=False, path_type=Path))
    @click.option("--repo-root", default=None, type=click.Path(exists=True, file_okay=False, path_type=Path))
    @click.option("--skill-id", default=None, help="Optional exact Skill manifest id filter")
    @click.option("--domain-id", default=None, help="Optional exact Domain Pack/domain filter")
    @click.option("--json", "output_json", is_flag=True)
    def semantic_catalog(
        manifests_dir: Path,
        domain_packs_dir: Path | None,
        repo_root: Path | None,
        skill_id: str | None,
        domain_id: str | None,
        output_json: bool,
    ) -> None:
        """Inspect declared Skill/Domain Pack metadata without selecting a capability."""
        normalized_skill = skill_id.strip() if skill_id else None
        normalized_domain = domain_id.strip() if domain_id else None
        if skill_id is not None and not normalized_skill:
            raise click.ClickException("--skill-id must be non-empty when supplied")
        if domain_id is not None and not normalized_domain:
            raise click.ClickException("--domain-id must be non-empty when supplied")
        result = build_semantic_catalog(
            manifests_dir,
            domain_packs_dir=domain_packs_dir,
            repo_root=repo_root,
            skill_id=normalized_skill,
            domain_id=normalized_domain,
        )
        payload = {
            "ok": not result.diagnostics,
            "code": "SEMANTIC_CATALOG",
            "skill_manifest_count": len(result.skill_manifests),
            "domain_pack_count": len(result.domain_packs),
            "skill_manifests": list(result.skill_manifests),
            "domain_packs": list(result.domain_packs),
            "catalog_diagnostics": [to_dict(item) for item in result.diagnostics],
            "repository_conformance_valid": result.conformance_valid,
            "selection_performed": False,
            "semantic_truth_established": False,
            "explicit_limit": "Catalog inspection exposes declared metadata only; it does not select, rank, or warrant a Skill/capability.",
        }
        _emit(payload, output_json=output_json)
        if result.diagnostics:
            raise click.exceptions.Exit(3)

    @semantic_group.group(name="method")
    def semantic_method() -> None:
        """Optional experience-informed methods: agent judgment, reviewed knowledge."""

    @semantic_method.command(name="context")
    @click.option("--question", required=True,
                  help="Current consequential decision question; lexical discovery, not method selection")
    @click.option("--lesson", "nominated_lesson_ids", multiple=True,
                  help="Review exact authored lesson ID independently of discovery rank (repeat up to eight)")
    @click.option("--path", "source_paths", multiple=True,
                  help="Optional relevant repository-relative source path (repeat up to eight);"
                       " explicit evidence and reviewed context routes, not semantic applicability")
    @click.option("--repo", "repo_dir", default=Path("."),
                  type=click.Path(exists=True, file_okay=False, path_type=Path),
                  help="Current Git worktree; source-pinned knowledge is indexed outside it")
    @click.option("--ref", default="HEAD", show_default=True,
                  help="Exact committed source revision (default: HEAD)")
    @click.option("--index-dir", "index_dir", type=click.Path(path_type=Path), default=None,
                  envvar="SENSEMAKING_INDEX_DIR", show_envvar=True,
                  help="Derived cache directory outside the checkout (default: per-user cache)")
    @click.option("--limit", type=click.IntRange(1, 25), default=8,
                  help="Maximum explicit candidates per precedent family to inspect")
    @click.option("--include-trials", is_flag=True,
                  help="Include historical trial precedents, even without a prior lesson link")
    @click.option("--json", "output_json", is_flag=True)
    def semantic_method_context(
        question: str, source_paths: tuple[str, ...], repo_dir: Path,
        ref: str, limit: int, include_trials: bool, output_json: bool,
        nominated_lesson_ids: tuple[str, ...], index_dir: Path | None,
    ) -> None:
        """Read candidate procedures and later cited episodes before an agent decision.

        Reads the existing reviewed lesson index and one-hop source links;
        does not determine whether any candidate is applicable or beneficial.
        """
        from .workspace_knowledge import run_method_context

        try:
            payload = run_method_context(
                repo=repo_dir, ref=ref, question=question, limit=limit,
                source_paths=source_paths, include_trials=include_trials,
                nominated_lesson_ids=nominated_lesson_ids, index_dir=index_dir,
            )
        except (ValueError, OSError, UnicodeError, KeyError, TypeError) as exc:
            raise click.ClickException(str(exc)) from exc
        _emit(payload, output_json=output_json)

    @semantic_method.command(name="record")
    @click.option("--repo", "repo_dir", default=Path("."),
                  type=click.Path(exists=True, file_okay=False, path_type=Path))
    @click.option("--episode", "episode_path", required=True,
                  help="Tracked source-attributed episode JSON, authored by the active agent")
    @click.option("--output", "output_path", required=True,
                  help="New exclusive knowledge proposal (or detached path with --draft-only); never overwrites")
    @click.option("--draft-only", is_flag=True,
                  help="Keep the unreviewed proposal outside active knowledge")
    @click.option("--json", "output_json", is_flag=True)
    def semantic_method_record(
        repo_dir: Path, episode_path: str, output_path: str, draft_only: bool, output_json: bool,
    ) -> None:
        """Materialize an agent-authored adaptation/rejection as reviewable records.

        Does not infer a method, record its success automatically, commit,
        grant permissions, or change existing lessons and policies.
        """
        from .method_adaptation import record_method_episode

        try:
            payload = record_method_episode(
                repo_dir, episode_path, output_path, draft_only=draft_only,
            )
        except (ValueError, OSError, UnicodeError, KeyError, TypeError) as exc:
            raise click.ClickException(str(exc)) from exc
        _emit(payload, output_json=output_json)

    @semantic_method.group(name="trial")
    def semantic_method_trial() -> None:
        """Optional predecision method trials with later observed results."""

    @semantic_method_trial.command(name="open")
    @click.option("--repo", "repo_dir", default=Path("."),
                  type=click.Path(exists=True, file_okay=False, path_type=Path))
    @click.option("--episode", "episode_path", required=True,
                  help="Tracked predecision trial episode JSON authored by the active agent")
    @click.option("--output", "output_path", required=True,
                  help="New exclusive knowledge proposal (or detached path with --draft-only); never overwrites")
    @click.option("--draft-only", is_flag=True,
                  help="Keep unreviewed output outside active knowledge")
    @click.option("--json", "output_json", is_flag=True)
    def semantic_method_trial_open(
        repo_dir: Path, episode_path: str, output_path: str, output_json: bool,
        draft_only: bool,
    ) -> None:
        """Materialize an OPEN trial decision before the work; never select a method."""
        from .method_trial import open_method_trial

        try:
            payload = open_method_trial(
                repo_dir, episode_path, output_path, draft_only=draft_only,
            )
        except (ValueError, OSError, UnicodeError, KeyError, TypeError) as exc:
            raise click.ClickException(str(exc)) from exc
        _emit(payload, output_json=output_json)

    @semantic_method_trial.command(name="close")
    @click.option("--repo", "repo_dir", default=Path("."),
                  type=click.Path(exists=True, file_okay=False, path_type=Path))
    @click.option("--episode", "episode_path", required=True,
                  help="Tracked observed-result episode JSON authored by the active agent")
    @click.option("--output", "output_path", required=True,
                  help="New exclusive knowledge proposal (or detached path with --draft-only); never overwrites")
    @click.option("--draft-only", is_flag=True,
                  help="Keep unreviewed output outside active knowledge")
    @click.option("--json", "output_json", is_flag=True)
    def semantic_method_trial_close(
        repo_dir: Path, episode_path: str, output_path: str, output_json: bool,
        draft_only: bool,
    ) -> None:
        """Append an observed result to a committed, open trial; never infer effectiveness."""
        from .method_trial import close_method_trial

        try:
            payload = close_method_trial(
                repo_dir, episode_path, output_path, draft_only=draft_only,
            )
        except (ValueError, OSError, UnicodeError, KeyError, TypeError) as exc:
            raise click.ClickException(str(exc)) from exc
        _emit(payload, output_json=output_json)

    @semantic_method_trial.command(name="show")
    @click.option("--repo", "repo_dir", default=Path("."),
                  type=click.Path(exists=True, file_okay=False, path_type=Path))
    @click.option("--ref", required=True,
                  help="Exact committed revision whose derived index supplies the trial")
    @click.option("--trial", "trial_id", required=True,
                  help="Exact method-trial decision claim id")
    @click.option("--limit", type=click.IntRange(1, 250), default=50,
                  show_default=True,
                  help="Explain envelope record limit; truncation fails closed")
    @click.option("--json", "output_json", is_flag=True)
    def semantic_method_trial_show(
        repo_dir: Path, ref: str, trial_id: str, limit: int, output_json: bool,
    ) -> None:
        """Show the predecision commitment and its optional observed result."""
        from .method_trial import (
            build_method_trial_view, trial_ancestry, trial_commitment_anchor,
        )
        from .workspace_knowledge import run_workspace_query

        try:
            payload = run_workspace_query(
                repo=repo_dir, ref=ref, operation="explain", subject=trial_id,
                limit=limit,
            )
            if payload.get("truncated"):
                raise click.ClickException(
                    "the explain envelope is truncated at limit "
                    f"{limit}; raise --limit before inspecting the trial"
                )
            view = build_method_trial_view(
                trial_id, payload.get("claims", []), payload.get("relations", []),
                ancestry=trial_ancestry(repo_dir),
                commitment_anchor=trial_commitment_anchor(repo_dir),
            )
        except (ValueError, OSError, UnicodeError, KeyError, TypeError) as exc:
            raise click.ClickException(str(exc)) from exc
        view.update({
            "repository": payload.get("repository"),
            "target_ref": payload.get("target_ref"),
            "workspace_context": payload.get("workspace_context", {}),
            "workspace_index": payload.get("workspace_index", {}),
        })
        _emit(view, output_json=output_json)

    @semantic_group.group(name="decision")
    def semantic_decision() -> None:
        """Optional consequence-informed reviews over architecture options or product possibilities."""

    @semantic_decision.command(name="record")
    @click.option("--repo", "repo_dir", default=Path("."),
                  type=click.Path(exists=True, file_okay=False, path_type=Path))
    @click.option("--episode", "episode_path", required=True,
                  help="Tracked source-attributed review episode JSON, authored by the active agent")
    @click.option("--output", "output_path", required=True,
                  help="New exclusive knowledge proposal (or detached path with --draft-only); never overwrites")
    @click.option("--draft-only", is_flag=True,
                  help="Keep unreviewed output outside active knowledge")
    @click.option("--json", "output_json", is_flag=True)
    def semantic_decision_record(
        repo_dir: Path, episode_path: str, output_path: str, output_json: bool,
        draft_only: bool,
    ) -> None:
        """Materialize an agent-authored decision review as an attributed decision.

        Does not choose a disposition, infer benefit, change the source option
        or possibility, commit, or grant permissions. The review remains evidence.
        """
        from .decision_review import record_decision_review

        try:
            payload = record_decision_review(
                repo_dir, episode_path, output_path, draft_only=draft_only,
            )
        except (ValueError, OSError, UnicodeError, KeyError, TypeError) as exc:
            raise click.ClickException(str(exc)) from exc
        _emit(payload, output_json=output_json)

    @semantic_group.group(name="possibility")
    def semantic_possibility() -> None:
        """Optional agent-authored prospective synthesis and value hypotheses."""

    @semantic_possibility.command(name="record")
    @click.option("--repo", "repo_dir", default=Path("."),
                  type=click.Path(exists=True, file_okay=False, path_type=Path))
    @click.option("--episode", "episode_path", required=True,
                  help="Tracked source-attributed synthesis episode JSON, authored by the active agent")
    @click.option("--output", "output_path", required=True,
                  help="New exclusive .sensemaking/knowledge/*.json proposal, or detached draft path with --draft-only")
    @click.option("--draft-only", is_flag=True,
                  help="Keep unreviewed output under .sensemaking/proposals/ or artifacts/history/")
    @click.option("--json", "output_json", is_flag=True)
    def semantic_possibility_record(
        repo_dir: Path, episode_path: str, output_path: str, draft_only: bool, output_json: bool,
    ) -> None:
        """Materialize an agent-authored possibility synthesis as a hypothetical record.

        Does not generate or rank possibilities, claim realization, select a
        direction, commit, or grant permissions. Ordinary Git review remains.
        """
        from .possibility_synthesis import record_possibility_synthesis

        try:
            payload = record_possibility_synthesis(
                repo_dir, episode_path, output_path, draft_only=draft_only,
            )
        except (ValueError, OSError, UnicodeError, KeyError, TypeError) as exc:
            raise click.ClickException(str(exc)) from exc
        _emit(payload, output_json=output_json)

    @semantic_possibility.command(name="record-value")
    @click.option("--repo", "repo_dir", default=Path("."),
                  type=click.Path(exists=True, file_okay=False, path_type=Path))
    @click.option("--episode", "episode_path", required=True,
                  help="Tracked agent-authored value hypothesis episode JSON")
    @click.option("--output", "output_path", required=True,
                  help="New exclusive knowledge proposal or detached draft with --draft-only")
    @click.option("--draft-only", is_flag=True,
                  help="Keep unreviewed output outside active knowledge")
    @click.option("--json", "output_json", is_flag=True)
    def semantic_possibility_record_value(
        repo_dir: Path, episode_path: str, output_path: str, draft_only: bool, output_json: bool,
    ) -> None:
        """Author a separate value hypothesis for an existing product possibility."""
        from .possibility_synthesis import record_possibility_value

        try:
            payload = record_possibility_value(
                repo_dir, episode_path, output_path, draft_only=draft_only,
            )
        except (ValueError, OSError, UnicodeError, KeyError, TypeError) as exc:
            raise click.ClickException(str(exc)) from exc
        _emit(payload, output_json=output_json)

    @semantic_possibility.command(name="contrast")
    @click.option("--repo", "repo_dir", default=Path("."),
                  type=click.Path(exists=True, file_okay=False, path_type=Path))
    @click.option("--ref", required=True,
                  help="Exact committed revision whose derived index supplies the ecology")
    @click.option("--subject", required=True,
                  help="Goal or opportunity claim id whose authored candidates are contrasted")
    @click.option("--scenarios", "scenarios_path", required=True,
                  type=click.Path(exists=True, dir_okay=False, path_type=Path),
                  help="JSON scenario document with agent-authored held/negated assumptions")
    @click.option("--limit", default=25, type=click.IntRange(1, 100))
    @click.option("--json", "output_json", is_flag=True)
    def semantic_possibility_contrast(
        repo_dir: Path, ref: str, subject: str, scenarios_path: Path,
        limit: int, output_json: bool,
    ) -> None:
        """Contrast authored possibilities under agent-authored assumption scenarios.

        Does not infer assumptions, generate possibilities, rank scenarios,
        select a direction or authorize action.
        """
        from .possibility_contrast import build_possibility_contrast
        from .workspace_knowledge import run_workspace_query

        try:
            query = run_workspace_query(
                repo=repo_dir, ref=ref, operation="possibility-ecology",
                subject=subject, limit=limit,
            )
            if query["possibility_ecology"]["focus_kind"] not in {"goal", "opportunity"}:
                raise ValueError("possibility contrast requires a goal or opportunity claim")
            document = json.loads(scenarios_path.read_text(encoding="utf-8-sig"))
            contrast = build_possibility_contrast(
                query["possibility_ecology"], document
            )
        except (ValueError, OSError, UnicodeError, KeyError, TypeError,
                json.JSONDecodeError) as exc:
            raise click.ClickException(str(exc)) from exc
        payload = {
            "code": "SEMANTIC_POSSIBILITY_CONTRAST",
            "repository": query.get("repository"),
            "target_ref": query.get("target_ref"),
            "workspace_context": query.get("workspace_context", {}),
            "workspace_index": query.get("workspace_index", {}),
            "source_scope": query.get("source_scope", []),
            **contrast,
        }
        _emit(payload, output_json=output_json)

    @semantic_possibility.command(name="draft-condition-contrast")
    @click.option("--repo", "repo_dir", default=Path("."),
                  type=click.Path(exists=True, file_okay=False, path_type=Path))
    @click.option("--draft-a", required=True, help="Full commit:artifacts/history/...json")
    @click.option("--candidate-a", required=True, help="Hypothetical opportunity ID in draft A")
    @click.option("--draft-b", required=True, help="Full commit:artifacts/history/...json")
    @click.option("--candidate-b", required=True, help="Hypothetical opportunity ID in draft B")
    @click.option("--condition", "conditions", multiple=True, required=True,
                  help="Repeat 1..8 exact condition IDs to inspect in both drafts")
    @click.option("--json", "output_json", is_flag=True)
    def semantic_draft_condition_contrast(
        repo_dir: Path, draft_a: str, candidate_a: str, draft_b: str, candidate_b: str,
        conditions: tuple[str, ...], output_json: bool,
    ) -> None:
        """Contrast explicit condition roles in detached designs without an index."""
        from .draft_condition_contrast import contrast_draft_conditions

        try:
            payload = contrast_draft_conditions(
                repo_dir, draft_a, candidate_a, draft_b, candidate_b, conditions,
            )
        except (ValueError, OSError, UnicodeError, KeyError, TypeError, RecursionError) as exc:
            raise click.ClickException(str(exc)) from exc
        _emit(payload, output_json=output_json)

    @semantic_possibility.command(name="draft-condition-discover")
    @click.option("--repo", "repo_dir", default=Path("."),
                  type=click.Path(exists=True, file_okay=False, path_type=Path))
    @click.option("--ref", required=True, help="Exact committed revision to inspect")
    @click.option("--condition", required=True, help="Exact authored condition ID")
    @click.option("--prefix", default="", help="Optional literal historical draft basename prefix")
    @click.option("--json", "output_json", is_flag=True)
    def semantic_draft_condition_discover(
        repo_dir: Path, ref: str, condition: str, prefix: str, output_json: bool,
    ) -> None:
        """Discover linked provisional designs in a bounded committed draft corpus."""
        from .draft_condition_contrast import discover_draft_conditions

        try:
            payload = discover_draft_conditions(repo_dir, ref, condition, prefix=prefix)
        except (ValueError, OSError, UnicodeError, KeyError, TypeError, RecursionError) as exc:
            raise click.ClickException(str(exc)) from exc
        _emit(payload, output_json=output_json)

    @semantic_group.command(name="responsibility-render")
    @click.option(
        "--register",
        "register_path",
        default=Path(".sensemaking/register/developmental-responsibilities.json"),
        type=click.Path(exists=True, dir_okay=False, path_type=Path),
        help="Typed responsibility register JSON file.",
    )
    @click.option(
        "--output",
        "output_path",
        default=Path("docs/developmental-responsibilities.md"),
        type=click.Path(dir_okay=False, path_type=Path),
        help="Current-state Markdown projection output path.",
    )
    @click.option(
        "--history-output",
        "history_output_path",
        default=Path("docs/developmental-history.md"),
        type=click.Path(dir_okay=False, path_type=Path),
        help="Transition-history Markdown projection output path.",
    )
    @click.option(
        "--check",
        is_flag=True,
        help="Read-only check: verify projections match the typed register without writing.",
    )
    @click.option("--json", "output_json", is_flag=True)
    def semantic_responsibility_render(
        register_path: Path,
        output_path: Path,
        history_output_path: Path,
        check: bool,
        output_json: bool,
    ) -> None:
        """Validate and render the Living Developmental Responsibility Register."""
        from .semantic_architecture.responsibility_register import (
            load_register,
            render_responsibility_history,
            render_responsibility_register,
        )

        try:
            data = load_register(register_path)
            register_md = render_responsibility_register(data)
            history_md = render_responsibility_history(data)
        except (ValueError, OSError, json.JSONDecodeError) as exc:
            raise click.ClickException(str(exc)) from exc

        if check:
            mismatches = []
            if not output_path.exists() or output_path.read_text(encoding="utf-8") != register_md:
                mismatches.append(str(output_path))
            if not history_output_path.exists() or history_output_path.read_text(encoding="utf-8") != history_md:
                mismatches.append(str(history_output_path))
            if mismatches:
                raise click.ClickException(
                    f"responsibility projections out of sync: {', '.join(mismatches)}"
                )
            _emit(
                {
                    "code": "SEMANTIC_RESPONSIBILITY_PROJECTION_CHECKED",
                    "register": str(register_path),
                    "output": str(output_path),
                    "history_output": str(history_output_path),
                    "responsibility_count": len(data["responsibilities"]),
                    "transition_count": len(data["transitions"]),
                    "action_authorized": False,
                    "semantic_truth_established": False,
                },
                output_json=output_json,
            )
            return

        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(register_md, encoding="utf-8")
        history_output_path.parent.mkdir(parents=True, exist_ok=True)
        history_output_path.write_text(history_md, encoding="utf-8")
        _emit(
            {
                "code": "SEMANTIC_RESPONSIBILITY_PROJECTION_RENDERED",
                "register": str(register_path),
                "output": str(output_path),
                "history_output": str(history_output_path),
                "responsibility_count": len(data["responsibilities"]),
                "transition_count": len(data["transitions"]),
                "action_authorized": False,
                "semantic_truth_established": False,
            },
            output_json=output_json,
        )

    @semantic_group.command(name="responsibility-query")
    @click.option(
        "--register",
        "register_path",
        default=Path(".sensemaking/register/developmental-responsibilities.json"),
        type=click.Path(exists=True, dir_okay=False, path_type=Path),
        help="Typed responsibility register JSON file.",
    )
    @click.option(
        "--state",
        "state_filter",
        default="",
        help="Optional comma-separated lifecycle_state filter (e.g. in_progress,blocked,reopened).",
    )
    @click.option(
        "--priority",
        "priority_filter",
        default="",
        help="Optional comma-separated priority filter (P0,P1,P2).",
    )
    @click.option("--json", "output_json", is_flag=True)
    def semantic_responsibility_query(
        register_path: Path,
        state_filter: str,
        priority_filter: str,
        output_json: bool,
    ) -> None:
        """Read-only mechanical filter over the Living Developmental Responsibility Register."""
        from .semantic_architecture.responsibility_register import load_register, query_register

        states = tuple(s.strip() for s in state_filter.split(",") if s.strip())
        priorities = tuple(p.strip() for p in priority_filter.split(",") if p.strip())
        try:
            data = load_register(register_path)
            payload = query_register(data, states=states, priorities=priorities)
        except (ValueError, OSError, json.JSONDecodeError) as exc:
            raise click.ClickException(str(exc)) from exc
        _emit(payload, output_json=output_json)

    @semantic_group.command(name="responsibility-impact")
    @click.option(
        "--register",
        "register_path",
        default=Path(".sensemaking/register/developmental-responsibilities.json"),
        type=click.Path(exists=True, dir_okay=False, path_type=Path),
        help="Typed responsibility register JSON file.",
    )
    @click.option(
        "--id",
        "responsibility_id",
        required=True,
        help="Stable responsibility ID to trace (e.g. GDA-001).",
    )
    @click.option("--json", "output_json", is_flag=True)
    def semantic_responsibility_impact(
        register_path: Path,
        responsibility_id: str,
        output_json: bool,
    ) -> None:
        """Read-only mechanical impact trace for backward nested feedback."""
        from .semantic_architecture.responsibility_register import load_register, trace_feedback_impact

        try:
            data = load_register(register_path)
            resolved = register_path.resolve()
            inferred_root = (
                resolved.parents[2]
                if len(resolved.parents) >= 3 and resolved.parent.name == "register"
                else None
            )
            payload = trace_feedback_impact(data, responsibility_id, repo_root=inferred_root)
        except (ValueError, OSError, json.JSONDecodeError) as exc:
            raise click.ClickException(str(exc)) from exc
        _emit(payload, output_json=output_json)

    @semantic_group.command(name="continuity-init")
    @click.option(
        "--repo",
        "repo_root",
        default=Path("."),
        type=click.Path(exists=True, file_okay=False, path_type=Path),
        help="Target repository root to initialize with lightweight continuity files.",
    )
    @click.option(
        "--repository",
        "repository_label",
        default=None,
        help="Repository display name (defaults to target directory name).",
    )
    @click.option(
        "--program",
        default="Initial development program",
        help="Initial program name for the starter register and brief.",
    )
    @click.option(
        "--responsibility-id",
        default="INIT-001",
        help="Stable ID for the starter responsibility (e.g. INIT-001).",
    )
    @click.option(
        "--title",
        default="Establish initial beneficiary outcome",
        help="Title for the starter responsibility.",
    )
    @click.option(
        "--outcome",
        "intended_accomplishment",
        default="Define and validate the first concrete beneficiary outcome for this repository.",
        help="Intended accomplishment for the starter responsibility.",
    )
    @click.option(
        "--force",
        is_flag=True,
        help="Overwrite existing continuity files if already present.",
    )
    @click.option("--json", "output_json", is_flag=True)
    def semantic_continuity_init(
        repo_root: Path,
        repository_label: str | None,
        program: str,
        responsibility_id: str,
        title: str,
        intended_accomplishment: str,
        force: bool,
        output_json: bool,
    ) -> None:
        """Initialize lightweight, opt-in Sensemaking continuity files on a repository."""
        from .semantic_architecture.responsibility_register import init_continuity_workspace

        try:
            payload = init_continuity_workspace(
                repo_root,
                repository=repository_label,
                program=program,
                responsibility_id=responsibility_id,
                title=title,
                intended_accomplishment=intended_accomplishment,
                force=force,
            )
        except (ValueError, FileExistsError, OSError) as exc:
            raise click.ClickException(str(exc)) from exc
        _emit(payload, output_json=output_json)

    @semantic_group.command(name="responsibility-add")
    @click.option(
        "--register",
        "register_path",
        default=Path(".sensemaking/register/developmental-responsibilities.json"),
        type=click.Path(exists=True, dir_okay=False, path_type=Path),
        help="Typed responsibility register JSON file.",
    )
    @click.option(
        "--output",
        "output_path",
        default=Path("docs/developmental-responsibilities.md"),
        type=click.Path(dir_okay=False, path_type=Path),
        help="Current-state Markdown projection output path.",
    )
    @click.option(
        "--history-output",
        "history_output_path",
        default=Path("docs/developmental-history.md"),
        type=click.Path(dir_okay=False, path_type=Path),
        help="Transition-history Markdown projection output path.",
    )
    @click.option("--id", "responsibility_id", required=True, help="Stable responsibility ID (e.g. INIT-002).")
    @click.option("--title", required=True, help="Short title for the responsibility.")
    @click.option(
        "--outcome",
        "intended_accomplishment",
        required=True,
        help="Intended beneficiary outcome for the responsibility.",
    )
    @click.option("--priority", default="P2", help="Priority level (P0, P1, or P2).")
    @click.option("--program", "parent_program", default=None, help="Parent program (defaults to register program).")
    @click.option(
        "--origin-authority",
        default="Proposed via semantic responsibility-add; no owner ratification implied.",
        help="Explicit origin authority string.",
    )
    @click.option(
        "--rationale",
        default="Track a consequential developmental commitment across cycles.",
        help="Rationale for the responsibility.",
    )
    @click.option(
        "--strategy",
        "realization_strategy",
        default="Record prediction, displaced rival, and falsification condition before advancing.",
        help="Realization strategy.",
    )
    @click.option(
        "--fulfillment-criteria",
        default="Observed real-world outcome satisfying the intended accomplishment.",
        help="Criteria that would fulfill the responsibility.",
    )
    @click.option(
        "--evidence-and-limits",
        default="Proposed responsibility only; no implementation or verification evidence yet.",
        help="Current evidence and limits.",
    )
    @click.option(
        "--reconsideration-conditions",
        default="Simplify, pivot, or retire if reality contradicts the premise.",
        help="Conditions that reopen or pivot this responsibility.",
    )
    @click.option(
        "--dependency",
        "dependencies",
        multiple=True,
        help="Repeatable upstream dependency ID.",
    )
    @click.option(
        "--related",
        "related_responsibilities",
        multiple=True,
        help="Repeatable related responsibility ID.",
    )
    @click.option("--json", "output_json", is_flag=True)
    def semantic_responsibility_add(
        register_path: Path,
        output_path: Path,
        history_output_path: Path,
        responsibility_id: str,
        title: str,
        intended_accomplishment: str,
        priority: str,
        parent_program: str | None,
        origin_authority: str,
        rationale: str,
        realization_strategy: str,
        fulfillment_criteria: str,
        evidence_and_limits: str,
        reconsideration_conditions: str,
        dependencies: tuple[str, ...],
        related_responsibilities: tuple[str, ...],
        output_json: bool,
    ) -> None:
        """Append a schema-validated responsibility in proposed state and re-render projections."""
        from .semantic_architecture.responsibility_register import add_responsibility

        try:
            payload = add_responsibility(
                register_path,
                responsibility_id=responsibility_id,
                title=title,
                intended_accomplishment=intended_accomplishment,
                priority=priority,
                parent_program=parent_program,
                origin_authority=origin_authority,
                rationale=rationale,
                realization_strategy=realization_strategy,
                fulfillment_criteria=fulfillment_criteria,
                evidence_and_limits=evidence_and_limits,
                reconsideration_conditions=reconsideration_conditions,
                dependencies=dependencies,
                related_responsibilities=related_responsibilities,
                output_path=output_path,
                history_output_path=history_output_path,
            )
        except (ValueError, OSError, json.JSONDecodeError) as exc:
            raise click.ClickException(str(exc)) from exc
        _emit(payload, output_json=output_json)

    @semantic_group.command(name="responsibility-transition")
    @click.option(
        "--register",
        "register_path",
        default=Path(".sensemaking/register/developmental-responsibilities.json"),
        type=click.Path(exists=True, dir_okay=False, path_type=Path),
        help="Typed responsibility register JSON file.",
    )
    @click.option(
        "--output",
        "output_path",
        default=Path("docs/developmental-responsibilities.md"),
        type=click.Path(dir_okay=False, path_type=Path),
        help="Current-state Markdown projection output path.",
    )
    @click.option(
        "--history-output",
        "history_output_path",
        default=Path("docs/developmental-history.md"),
        type=click.Path(dir_okay=False, path_type=Path),
        help="Transition-history Markdown projection output path.",
    )
    @click.option("--id", "responsibility_id", required=True, help="Target responsibility ID (e.g. GDA-014).")
    @click.option("--to-state", "resulting_state", required=True, help="Resulting lifecycle state.")
    @click.option("--reason", required=True, help="Explicit reason for the transition.")
    @click.option("--evidence", required=True, help="Explicit observed evidence for the transition.")
    @click.option(
        "--authority",
        required=True,
        help="Explicit authority basis (required; never fabricated).",
    )
    @click.option(
        "--transition-id",
        default=None,
        help="Optional explicit transition ID (auto-generates next TR-NNN if omitted).",
    )
    @click.option(
        "--successor-link",
        "successor_links",
        multiple=True,
        help="Repeatable successor link (artifact path, ID, or continuity record).",
    )
    @click.option(
        "--evidence-and-limits",
        default=None,
        help="Optional updated evidence_and_limits text for the responsibility.",
    )
    @click.option("--json", "output_json", is_flag=True)
    def semantic_responsibility_transition(
        register_path: Path,
        output_path: Path,
        history_output_path: Path,
        responsibility_id: str,
        resulting_state: str,
        reason: str,
        evidence: str,
        authority: str,
        transition_id: str | None,
        successor_links: tuple[str, ...],
        evidence_and_limits: str | None,
        output_json: bool,
    ) -> None:
        """Append a schema-validated lifecycle transition and re-render projections."""
        from .semantic_architecture.responsibility_register import record_transition

        try:
            payload = record_transition(
                register_path,
                responsibility_id=responsibility_id,
                resulting_state=resulting_state,
                reason=reason,
                evidence=evidence,
                authority=authority,
                transition_id=transition_id,
                successor_links=successor_links,
                evidence_and_limits=evidence_and_limits,
                output_path=output_path,
                history_output_path=history_output_path,
            )
        except (ValueError, OSError, json.JSONDecodeError) as exc:
            raise click.ClickException(str(exc)) from exc
        _emit(payload, output_json=output_json)

    @semantic_group.command(name="knowledge-lesson-add")
    @click.option(
        "--path",
        "knowledge_path",
        type=click.Path(dir_okay=False, path_type=Path),
        default=Path("docs/developmental-knowledge.md"),
        show_default=True,
        help="Path to Living Developmental Knowledge Markdown file",
    )
    @click.option("--title", required=True, help="Short lesson title")
    @click.option(
        "--status",
        default="active",
        show_default=True,
        help="Knowledge lifecycle standing (active, revised, superseded, delayed_observation)",
    )
    @click.option("--prior", "prior_understanding", required=True, help="Prior understanding before this cycle")
    @click.option("--observed", "observed_surprise", required=True, help="Observed surprise or reality signal")
    @click.option("--causal", "causal_explanation", required=True, help="Causal explanation of the mechanism")
    @click.option("--enabled", "newly_enabled", required=True, help="Product consequence and newly enabled possibility")
    @click.option("--transferable", "transferable_insight", required=True, help="Transferable insight for other contexts")
    @click.option("--open-question", "open_question", required=True, help="Remaining open question")
    @click.option("--related", "related_records", required=True, help="Related responsibility, transition, or stage IDs")
    @click.option("--json", "output_json", is_flag=True)
    def semantic_knowledge_lesson_add(
        knowledge_path: Path,
        title: str,
        status: str,
        prior_understanding: str,
        observed_surprise: str,
        causal_explanation: str,
        newly_enabled: str,
        transferable_insight: str,
        open_question: str,
        related_records: str,
        output_json: bool,
    ) -> None:
        """Append a validated causal lesson to Living Developmental Knowledge."""
        from .semantic_architecture.developmental_knowledge import append_knowledge_lesson

        try:
            payload = append_knowledge_lesson(
                knowledge_path,
                title=title,
                status=status,
                prior_understanding=prior_understanding,
                observed_surprise=observed_surprise,
                causal_explanation=causal_explanation,
                newly_enabled=newly_enabled,
                transferable_insight=transferable_insight,
                open_question=open_question,
                related_records=related_records,
            )
        except (ValueError, OSError) as exc:
            raise click.ClickException(str(exc)) from exc
        _emit(payload, output_json=output_json)

    @semantic_group.command(name="continuity-reconcile-check")
    @click.option(
        "--repo",
        "repo_dir",
        type=click.Path(exists=True, file_okay=False, path_type=Path),
        default=Path("."),
        show_default=True,
        help="Repository root directory to check",
    )
    @click.option("--json", "output_json", is_flag=True)
    def semantic_continuity_reconcile_check(repo_dir: Path, output_json: bool) -> None:
        """Check substantive reconciliation across Forward, Adaptive, Register, and Living Knowledge."""
        from .semantic_architecture.substantive_reconciliation import (
            check_substantive_reconciliation,
        )

        try:
            payload = check_substantive_reconciliation(repo_dir)
        except (ValueError, OSError, json.JSONDecodeError) as exc:
            raise click.ClickException(str(exc)) from exc
        _emit(payload, output_json=output_json)
        if not payload["clean"]:
            raise SystemExit(1)

    @semantic_group.command(name="knowledge-lesson-revise")
    @click.option(
        "--path",
        "knowledge_path",
        type=click.Path(dir_okay=False, path_type=Path),
        default=Path("docs/developmental-knowledge.md"),
        show_default=True,
        help="Path to Living Developmental Knowledge Markdown file",
    )
    @click.option("--lesson", "lesson_number", type=int, required=True, help="Existing lesson number to revise")
    @click.option(
        "--status",
        default="revised",
        show_default=True,
        help="Updated lifecycle standing (active, revised, superseded, delayed_observation)",
    )
    @click.option("--revision-note", required=True, help="Why the lesson was revised or superseded")
    @click.option("--causal", "causal_explanation", default=None, help="Optional updated causal explanation")
    @click.option("--enabled", "newly_enabled", default=None, help="Optional updated product consequence / newly enabled possibility")
    @click.option("--open-question", "open_question", default=None, help="Optional updated open question")
    @click.option("--json", "output_json", is_flag=True)
    def semantic_knowledge_lesson_revise(
        knowledge_path: Path,
        lesson_number: int,
        status: str,
        revision_note: str,
        causal_explanation: str | None,
        newly_enabled: str | None,
        open_question: str | None,
        output_json: bool,
    ) -> None:
        """Revise an existing causal lesson while preserving Prior understanding."""
        from .semantic_architecture.developmental_knowledge import revise_knowledge_lesson

        try:
            payload = revise_knowledge_lesson(
                knowledge_path,
                lesson_number=lesson_number,
                status=status,
                revision_note=revision_note,
                causal_explanation=causal_explanation,
                newly_enabled=newly_enabled,
                open_question=open_question,
            )
        except (ValueError, OSError) as exc:
            raise click.ClickException(str(exc)) from exc
        _emit(payload, output_json=output_json)

    @semantic_group.command(name="adaptive-supersede-draft")
    @click.option(
        "--repo",
        "repo_dir",
        type=click.Path(exists=True, file_okay=False, path_type=Path),
        default=Path("."),
        show_default=True,
        help="Repository root directory",
    )
    @click.option("--statement", required=True, help="New active Adaptive Selection statement")
    @click.option("--effect", required=True, help="Effect of superseding the prior selection")
    @click.option("--reconsider-when", required=True, help="Reconsideration trigger for the new selection")
    @click.option("--move", required=True, help="Primary selected competing move description")
    @click.option("--evidence-path", required=True, help="Repository-relative path to immutable evidence file")
    @click.option(
        "--verdict",
        default="compounding",
        show_default=True,
        help="Reality-check verdict (compounding, hard-gains, mixed)",
    )
    @click.option("--json", "output_json", is_flag=True)
    def semantic_adaptive_supersede_draft(
        repo_dir: Path,
        statement: str,
        effect: str,
        reconsider_when: str,
        move: str,
        evidence_path: str,
        verdict: str,
        output_json: bool,
    ) -> None:
        """Draft a schema-valid superseding Adaptive Selection findings array (read-only)."""
        from .semantic_architecture.supersession_draft import build_adaptive_supersession_draft

        try:
            payload = build_adaptive_supersession_draft(
                repo_dir,
                statement=statement,
                effect=effect,
                reconsider_when=reconsider_when,
                move=move,
                evidence_path=evidence_path,
                verdict=verdict,
            )
        except (ValueError, OSError, json.JSONDecodeError) as exc:
            raise click.ClickException(str(exc)) from exc
        _emit(payload, output_json=output_json)

    @semantic_group.command(name="cli-map")
    @click.option("--json", "output_json", is_flag=True)
    def semantic_cli_map(output_json: bool) -> None:
        """Classify all registered semantic subcommands into Core Continuity, Steward, and Specialized tiers."""
        from .semantic_architecture.cli_surface_map import build_cli_surface_map

        command_help = {
            name: cmd.get_short_help_str(limit=100)
            for name, cmd in semantic_group.commands.items()
        }
        payload = build_cli_surface_map(
            list(semantic_group.commands.keys()),
            command_help=command_help,
        )
        _emit(payload, output_json=output_json)

    @semantic_group.command(name="knowledge-lesson-audit")
    @click.option(
        "--path",
        "knowledge_path",
        type=click.Path(dir_okay=False, path_type=Path),
        default=Path("docs/developmental-knowledge.md"),
        show_default=True,
        help="Path to Living Developmental Knowledge Markdown file",
    )
    @click.option("--json", "output_json", is_flag=True)
    def semantic_knowledge_lesson_audit(knowledge_path: Path, output_json: bool) -> None:
        """Audit Living Developmental Knowledge: counts by status, open questions, and delayed observations."""
        from .semantic_architecture.developmental_knowledge import summarize_knowledge_lessons

        try:
            payload = summarize_knowledge_lessons(knowledge_path)
        except (ValueError, OSError) as exc:
            raise click.ClickException(str(exc)) from exc
        _emit(payload, output_json=output_json)

    @semantic_group.command(name="continuity-status")
    @click.option(
        "--repo",
        "repo_dir",
        type=click.Path(file_okay=False, path_type=Path),
        default=Path("."),
        show_default=True,
        help="Repository root directory",
    )
    @click.option("--json", "output_json", is_flag=True)
    def semantic_continuity_status(repo_dir: Path, output_json: bool) -> None:
        """Unified read-only continuity snapshot (brief, reconciliation, living knowledge, subsystems)."""
        from .semantic_architecture.continuity_status import collect_continuity_status

        try:
            payload = collect_continuity_status(repo_dir)
        except (ValueError, OSError) as exc:
            raise click.ClickException(str(exc)) from exc
        _emit(payload, output_json=output_json)









