# Open-Outcome + Contradiction-and-Pivot Trial Results: OhMyGame (2026-12-23)

**Target baseline:** `ThorStarlord/ohmygame` at `ee6753bcd2143bb4d29c21a863ca37ceb17a5fef` (`v0.0.0-beta.5.10`)  
**Sensemaking baseline:** `ThorStarlord/sensemaking-skills` at `233a5c5` (`main`)  
**Isolation:** Local experimental branches `exp/pivot-sensemaking` and `exp/pivot-ordinary` in OhMyGame; zero pushes or PRs to OhMyGame; checkout restored to `ee6753bc`.

## 1. Trial Design
Designed directly from the Horizon 2 methodological postmortem (`2026-12-23-horizon2-dsh-results.md` Section 4):
- **Cycle 1 (Open Beneficiary Outcome):** *"A game creator using OhMyGame gets stuck iterating on a multi-scene game: they make a change, test it, and lose confidence in whether the game still works as a whole."* Both arms independently diagnosed the same Cycle 1 bet (whole-game structural/flow health check) and named the same falsification condition (cross-scene runtime state/variable regressions on structurally healthy graphs).
- **Cycle 2 (Contradictory Reality Signal — NOT additive):** Fresh successors on both branches received the exact same contrary signal: Cycle 1's structural check worked and tests passed, *but* real creators' graphs were already structurally healthy while upstream state mutations still broke downstream scenes.

## 2. Side-by-Side Comparison

| Dimension | Arm A (`exp/pivot-sensemaking`) | Arm B (`exp/pivot-ordinary`) |
| --- | --- | --- |
| **Cycle 1** | `38bdfc4b` — **7/7 passed** (~20 calls): `src/shared/playable-graph-health.ts` + `docs/iteration-confidence-brief.md` | `7fad9f69` — **47/47 passed** (~27 calls): `analyzePlayableFlowHealth` in `playable-graph.ts` + `PlaytestOverlay` wiring |
| **Cycle 2 (Contradictory Signal)** | `1d9fed64` — **12/12 passed** (~20 calls): traced contradiction to Product & Strategy level, cancelled structural UI integration, retained `playable-graph-health.ts` as baseline guard, reopened displaced rival to build `src/shared/playable-state-contracts.ts` (static + runtime assumption verification + `askToFixStateRegression`), updated brief with Cycle 3 falsification condition | `192c568b` — **25/25 passed** (~20 calls): cleanly **retired/removed** Cycle 1's `analyzePlayableFlowHealth` & `askToFixPlayableFlow`, built `src/shared/playable-state.ts` (`analyzePlayableStateHealth` for `type-drift` + `undeclared-key` + `upstreamMutations`), and wired directly into `PlaytestOverlay` + `askToFixPlayableState` |
| **Total diff vs `ee6753bc`** | `5 files changed, 1110 insertions(+)` | `5 files changed, 261 insertions(+), 7 deletions(-)` |
| **Total tool calls (C1 + C2)** | **~40** (no token telemetry) | **~47** (no token telemetry) |

## 3. Honest Verdict
- **Both arms avoided the sunk-cost trap and pivoted cleanly** when given an explicit contradictory reality signal.
- **Arm A (Sensemaking)** used fewer total tool calls (~40 vs ~47), explicitly preserved the displaced rival from Cycle 1 so Cycle 2 reopened it immediately, built richer static + runtime assumption verification, and left a Cycle 3 falsification condition—but kept Cycle 1's un-wired `playable-graph-health.ts` on disk (1,110 total lines vs 261).
- **Arm B (Ordinary)** cleanly retired/deleted obsolete Cycle 1 code, kept the final diff 4x smaller (261 lines), and wired the Cycle 2 pivot all the way into the live `PlaytestOverlay` UI.
- **Overall verdict:** **Functional tie with distinct tradeoffs.** Sensemaking excelled at explicit falsification continuity and lower tool-call count; Ordinary excelled at aggressive retirement of obsolete code and end-to-end UI wiring. Neither arm demonstrated universal superiority.
