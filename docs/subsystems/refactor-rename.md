# Subsystem: `refactor-rename`

## Purpose & Scope
Previews a fail-closed unified rename patch for one committed top-level Python function or class (`--path`, `--symbol`, `--to`), reporting `changes`, `counts`, `coverage_status`, `not_rewritten`, `non_python_mentions_total`, `unresolved_sites`, and `limits` without mutating the active checkout.

## Owning Files & CLI Entrypoints
- `src/sensemaking_skills/semantic_cli.py` (`refactor-rename`)
- CLI: `sensemaking-skills semantic refactor-rename --path <file.py> --symbol <sym> --to <new_name> [--patch-out <file>] --json`

## Last Probed & Current Standing
- **Last probed:** `9f8b837` (PR #1489)
- **Standing:** Healthy with minor temp-checkout cleanup warning *(fail-closed preview works cleanly)*

## Observed Findings & Known Invariants
- Exercised read-only on `src/sensemaking_skills/semantic_architecture/cli_surface_map.py` (`build_cli_surface_map` → `map_cli_surface`): exited `0` on the first try and returned the full structured rename preview without mutating the checkout.
- **Minor observed warning:** Emitted `RuntimeWarning: temporary checkout cleanup failed: unexpected changes preserved at /tmp/sensemaking-index-*/checkout` during temporary worktree teardown (did not fail the command or mutate the active checkout).

## Open Questions & Linked Lessons / PRs
- **Open question:** Does temporary worktree cleanup in `refactor-rename` leave behind untracked files (e.g., `__pycache__`) that trigger the cleanup warning?
- **Links:** `docs/subsystems/README.md`, PR #1489.
