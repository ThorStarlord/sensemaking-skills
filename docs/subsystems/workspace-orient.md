# Subsystem: `workspace-orient` & `workspace-review-context`

## Purpose & Scope
- `workspace-orient`: Orients any cold Git checkout with **zero required flags**—without needing a prepared identity, clean worktree, or `.sensemaking/` index—reporting entry documents, language counts, manifests, and working-tree status.
- `workspace-review-context`: Prepares BASE context for committed diffs and optional working changes (`--scope-only` for lightweight scope/omission checks).

## Owning Files & CLI Entrypoints
- `src/sensemaking_skills/semantic_cli.py` (`workspace-orient`, `workspace-review-context`)
- `skills/using-sensemaking/references/cli-operations-v1.md`
- CLI: `sensemaking-skills semantic workspace-orient [--repo <path>] --json`
- CLI: `sensemaking-skills semantic workspace-review-context --base-ref <sha> --ref <sha> --scope-only --json`

## Last Probed & Current Standing
- **Last probed:** `5711003` (PRs #1480, #1486, #1487)
- **Standing:** Healthy *(verified on `sensemaking-skills` and used uncoached on `ThorStarlord/ohmygame`)*

## Observed Findings & Known Invariants
- Zero-flag `workspace-orient` works cleanly on both Python (`sensemaking-skills`) and TypeScript/Electron monorepos (`ohmygame`: 1,634 eligible files, 1,249 TS, 65 MD, 12 manifests).
- Surfaced at the top of `skills/using-sensemaking/references/cli-operations-v1.md` in PR #1486.
- Combines productively with `cli-map` and `core-loop-map.md` for cold-start external adoption (`GDA-014`).

## Open Questions & Linked Lessons / PRs
- **Open question:** Should `skills/using-sensemaking/references/ontology-first-entry-v1.md` also name `semantic workspace-orient --repo <path> --json` directly alongside `workspace-query`?
- **Links:** Lessons 11 & 13 (`docs/developmental-knowledge.md`), PRs #1480, #1486, #1487.
