# Subsystem: `decision-replay`

## Purpose & Scope
Compares committed decision briefs against fixed-renderer replays across two indexed SQLite snapshots (`--before-db`/`--before-ref` vs. `--after-db`/`--after-ref`), with optional `--handoff-only` tracing of the current move, open questions, and changed evidence across intervening roadmaps.

## Owning Files & CLI Entrypoints
- `src/sensemaking_skills/semantic_cli.py` (`decision-replay`)
- CLI: `sensemaking-skills semantic decision-replay --repo . --repository <repo> --before-db <db1> --before-ref <sha1> --after-db <db2> --after-ref <sha2> [--handoff-only]`

## Last Probed & Current Standing
- **Last probed:** `18bd723` (PR #1480)
- **Standing:** Healthy *(verified on live 5-commit span)*

## Observed Findings & Known Invariants
- Exercised `--handoff-only` across `HEAD~5` → `HEAD` (spanning PRs #1475–#1479): succeeded cleanly on the first try, returning `record_matches_replay`, `handoff`, `before`, `after`, and `action_authorized: False`.

## Open Questions & Linked Lessons / PRs
- **Links:** Lesson 11 (`docs/developmental-knowledge.md`), PR #1480.
