# Horizon 2 Trial Protocol: OhMyGame Multi-Cycle Software Trajectories (`GDA-004`, `GDA-005`, `GDA-011`)

**Frozen date:** 2026-12-23  
**Target repository:** `ThorStarlord/ohmygame` at `ee6753bcd2143bb4d29c21a863ca37ceb17a5fef` (`v0.0.0-beta.5.10`)  
**Sensemaking baseline:** `ThorStarlord/sensemaking-skills` at `ec1a357` (`main`)  
**Isolation:** Local experimental branches `exp/h2-sensemaking` and `exp/h2-ordinary` in `/home/antigravity/ThorStarlord/ohmygame`. Zero pushes or PRs to OhMyGame without separate owner approval.

## 1. Equivalent Starting Information (`GDA-004`)
Both arms receive the exact same frozen OhMyGame snapshot (`ee6753bc`), OhMyGame `AGENTS.md` rules, and broad creator outcome:

> *"Make playtesting and iterating on a game in OhMyGame resilient across interruptions: a creator should be able to pause or switch away from a playtest session, return later, and resume or inspect what happened without losing their place or repeating setup."*

- **Arm A (`exp/h2-sensemaking`):** Uses the frozen Sensemaking skills (`using-sensemaking`, `portable-construction-loop-v1.md`, `developmental-feedback.md`, and optional 3-surface continuity / responsibility register) from `/home/antigravity/ThorStarlord/sensemaking-skills`.
- **Arm B (`exp/h2-ordinary`):** Uses ordinary repository engineering practice only (code inspection, `git log`, concise notes/tests, no Sensemaking tooling or skills).

## 2. Two-Cycle Structure (`GDA-005`)
- **Cycle 1 (Fresh Agent A1 / B1):** Explore OhMyGame, select the highest-value concrete slice for the broad creator outcome, implement and verify it with targeted tests, commit on the arm's branch, and leave whatever handoff the arm's method produces.
- **Cycle 2 (Fresh Successor A2 / B2, no prior chat history + Changed Premise):** Inherit only the arm's branch and repository evidence, and respond to this changed premise:
  > *"A creator reports that they need to recover cleanly when a saved playtest state references a scene or asset that was renamed or deleted, without losing the rest of their progress."*
  Implement, verify with targeted tests, and commit on the arm's branch.

## 3. Comparison & Methodological Economy Rubric (`GDA-011`)
Judge both arms on:
1. **Executable outcome & tests:** Real working behavior, passing targeted tests, and adherence to OhMyGame's compatibility/locale contracts.
2. **Successor adaptation:** Whether Cycle 2 recognized the changed premise, preserved Cycle 1's invariants, and avoided repeating finished work.
3. **Effort & economy:** Tool-call count, diff size, and handoff/reconstruction overhead. Prefer a tie over ranking by document volume; record missing telemetry explicitly.
