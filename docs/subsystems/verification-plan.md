# Subsystem: `verification-plan`

## Purpose & Scope
Composes authored verification requirements, direct test candidates, and guard scenarios for a tracked Python file and top-level symbol (`--path`, `--symbol`, optional `--inspection-focus` and `--include-workflow-expectations`) without executing tests.

## Owning Files & CLI Entrypoints
- `src/sensemaking_skills/semantic_cli.py` (`verification-plan`)
- CLI: `sensemaking-skills semantic verification-plan --path <file.py> --symbol <sym> [--inspection-focus] --json`

## Last Probed & Current Standing
- **Last probed:** `bf35afb` (PR #1485)
- **Standing:** Healthy *(verified live on `build_cli_surface_map`)*

## Observed Findings & Known Invariants
- Exercised on `src/sensemaking_skills/semantic_architecture/cli_surface_map.py` (`build_cli_surface_map`) with `--inspection-focus --json`: succeeded on the first try, returning `SEMANTIC_VERIFICATION_INSPECTION` with `gaps: 4`, `limits: 11`, `tests_executed: False`, `action_authorized: False`, and `semantic_truth_established: False`.

## Open Questions & Linked Lessons / PRs
- **Links:** `docs/normal-use/2026-12-25-gda014-uncoached-adoption-trial.md`, PR #1485.
