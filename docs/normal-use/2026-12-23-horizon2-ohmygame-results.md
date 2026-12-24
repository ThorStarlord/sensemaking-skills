# Horizon 2 Results: OhMyGame Two-Cycle Software Trajectories (`GDA-004`, `GDA-005`, `GDA-011`)

**Date:** 2026-12-23  
**Protocol:** [`2026-12-23-horizon2-ohmygame-protocol.md`](2026-12-23-horizon2-ohmygame-protocol.md)  
**Target baseline:** `ThorStarlord/ohmygame` at `ee6753bcd2143bb4d29c21a863ca37ceb17a5fef` (`v0.0.0-beta.5.10`)  
**Sensemaking baseline:** `ThorStarlord/sensemaking-skills` at `ec1a357` (`main`)  
**Isolation:** Local experimental branches `exp/h2-sensemaking` and `exp/h2-ordinary` in OhMyGame; zero pushes or PRs to OhMyGame; checkout restored to `ee6753bc`.

## 1. Side-by-Side Comparison

| Dimension | Arm A (`exp/h2-sensemaking`) | Arm B (`exp/h2-ordinary`) |
| --- | --- | --- |
| **Cycle 1 commit & tests** | `cf2df6d3` — **32/32 passed** (~25 calls): `src/renderer/playtest-checkpoint.ts` + `playtest.tsx` + `docs/playtest-resilience-brief.md` | `2dd062aa` — **33/33 passed** (~21 calls): `playable-playtest.tsx` + `playtest.tsx` + `usePlaytestSession` + `onResumeLast` UI + EN/zh-CN locales |
| **Cycle 2 commit & tests** | `c2cbb29d` — **35/35 passed** (~23 calls): 6-tier recovery (`exact -> renamed-by-title -> fallback-start-node -> fallback-recent-scene -> fallback-entry -> unrecoverable`), `missingAssetIds`, dismissible EN/zh-CN `role="status"` notice, updated brief | `382274d1` — **39/39 passed** (~20 calls): remaps renamed Scenes across `currentNode`/`backStack`/`start`, falls back via `backStack -> entryNodeId -> nodes[0]`, `missingAssetIds`, preserves `record.state`/`save`/`diagnostics`, labels `(missing)` in summary |
| **Total diff vs `ee6753bc`** | `7 files changed, 745 insertions(+)` | `6 files changed, 631 insertions(+), 5 deletions(-)` |
| **Total tool calls (C1 + C2)** | **~48** (agent-reported; no token telemetry) | **~41** (agent-reported; no token telemetry) |
| **OhMyGame `AGENTS.md` compliance** | Preserved `docs/compatibility.md` guards + EN/zh-CN locales | Preserved `docs/compatibility.md` guards + EN/zh-CN locales |

## 2. Honest Verdict & Methodological Economy (`GDA-011`)

- **Overall verdict: Functional tie, with a slight economy edge to Ordinary practice.**
- Both arms independently converged on versioned `localStorage` playtest checkpoints in Cycle 1 and cleanly adapted to renamed/deleted scenes and assets in Cycle 2 while preserving Cycle 1's compatibility guards and diagnostic trails.
- **Where Arm A (Sensemaking) was stronger:** Cleaner module boundary (`playtest-checkpoint.ts` separated from `playable-playtest.tsx`), explicit dismissible `role="status"` recovery banner, and a living brief (`docs/playtest-resilience-brief.md`) documenting open seams.
- **Where Arm B (Ordinary) was stronger:** Fewer tool calls (~41 vs ~48), smaller diff (631 vs 745 lines), shipped `"Resume last Scene"` UI + `usePlaytestSession` cross-window sync in Cycle 1, and remapped `backStack` in Cycle 2 without needing a separate brief file.
- **Key takeaway for `sensemaking-skills` (`GDA-011`):** On a well-structured codebase with clear local `AGENTS.md` rules and a bounded 2-cycle scope, **ordinary practice is a strong, slightly cheaper rival**. Sensemaking's continuity surfaces did not demonstrate superiority on this 2-cycle software slice; they should remain **lightweight and opt-in**, not mandatory ceremony for repos that already have strong local conventions.

## 3. Limits
- Token telemetry was unavailable (tool calls are agent-reported).
- No human creator playtest session ran in Electron/browser; verification was targeted `vitest` suites (`playable-playtest.test.ts`, `playable-playtest-controls.test.tsx`).
- Two cycles on one external repository (`ohmygame`); cross-project transfer (`GDA-013`) and uncoached adoption (`GDA-014`) remain open.
