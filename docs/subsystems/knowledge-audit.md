# Subsystem: `knowledge-audit` & `cli-map`

## Purpose & Scope
- `knowledge-audit`: Audits source drift between an indexed historical SQLite snapshot (`--indexed-ref`) and a current Git commit (`--current-ref`) without asserting whether historical claims remain semantically valid.
- `cli-map`: Classifies all 56 registered `semantic` subcommands into 3 role tiers (`core_continuity`, `steward_and_projections`, `specialized_or_domain`) with live Click short help descriptions.

## Owning Files & CLI Entrypoints
- `src/sensemaking_skills/semantic_architecture/cli_surface_map.py`
- `src/sensemaking_skills/semantic_cli.py`
- `tests/test_cli_surface_map.py`
- CLI: `sensemaking-skills semantic knowledge-audit --db <db> --repo . --repository <repo> --indexed-ref <sha> --current-ref <sha> --json`
- CLI: `sensemaking-skills semantic cli-map --json`

## Last Probed & Current Standing
- **Last probed:** `dcbd5ce` (PR #1477)
- **Standing:** Healthy *(live Click descriptions added to `cli-map`)*

## Observed Findings & Known Invariants
- Exercised `knowledge-audit --temporary-checkout` across a live 10-commit span (`320d83b` → `f6f73e1`): cleanly returned `SEMANTIC_KNOWLEDGE_SOURCE_AUDIT` with 100 affected records (`truncated: true` at default limit 100) and 6 explicit limits (`action_authorized: False`, `semantic_truth_established: False`).
- Extended `cli-map` in PR #1477 to pull live Click `get_short_help_str()` descriptions directly from the command registry so all 56 commands stay self-describing with zero manual drift.

## Open Questions & Linked Lessons / PRs
- **Links:** Lesson 9 (`docs/developmental-knowledge.md`), PR #1477.
