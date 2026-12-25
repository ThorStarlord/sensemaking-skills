# Subsystem: `patch-rehearsal`

## Purpose & Scope
Rehearses an explicit text patch against a committed Git BASE revision in isolation (never mutating the active checkout or executing target code/tests) and inspects BASE-only review context, Python call contracts, knowledge co-design, or Godot scene references.

## Owning Files & CLI Entrypoints
- `src/sensemaking_skills/semantic_cli.py` (`patch-rehearsal`, `patch-rehearsal-contrast`)
- CLI: `sensemaking-skills semantic patch-rehearsal --repo . --ref <base_sha> --patch-file <file> [--source-path <path> --source-symbol <sym> --include-call-contract] --json`

## Last Probed & Current Standing
- **Last probed:** `7bc9d16` (PR #1478)
- **Standing:** Healthy *(verified safe on real Python signature diff)*

## Observed Findings & Known Invariants
- Exercised on PR #1477's actual diff (`f6f73e1` → `dcbd5ce`) targeting `build_cli_surface_map`: succeeded on the first try, returning `SEMANTIC_PATCH_REHEARSAL` with `active_checkout_patch_applied=false`, `target_code_executed=false`, `tests_executed=false`, and `explicit_limits`.
- Despite 30+ specialized flags (Python call contracts, Godot `.tscn` scenes, knowledge co-design), all optional analyses default off so focused Python rehearsals remain safe and ergonomic.

## Open Questions & Linked Lessons / PRs
- **Open question:** Should `patch-rehearsal --help` group its 30+ flags into Python, Knowledge Co-Design, and Godot Scene sections for faster scanning?
- **Links:** Lesson 10 (`docs/developmental-knowledge.md`), PR #1478.
