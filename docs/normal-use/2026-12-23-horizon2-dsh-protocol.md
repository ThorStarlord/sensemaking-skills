# Horizon 2 Repo #2 Trial Protocol: DeepSeek Harness (`GDA-013`, `GDA-014`, `HIST-002`)

**Frozen date:** 2026-12-23  
**Target repository:** `ThorStarlord/deepseek-harness` at `db0821af0b50a4cfa41b85b64ef0ef9e03f78d9a`  
**Sensemaking baseline:** `ThorStarlord/sensemaking-skills` at `b8676b9` (`main`)  
**Isolation:** Local experimental branches `exp/h2-dsh-sensemaking` and `exp/h2-dsh-ordinary` in `/home/antigravity/ThorStarlord/deepseek-harness`. Zero pushes or PRs to `deepseek-harness` without separate owner approval.

## 1. Equivalent Starting Information (`GDA-004`, `GDA-014`)
Both arms receive the exact same frozen `deepseek-harness` snapshot (`db0821af`), `AGENTS.md` rules, and broad outcome:

> *"Make delegated agent/session continuation in DeepSeek Harness resilient across interruptions: a user or returning session should be able to inspect what a paused or interrupted task/activity was doing and resume cleanly without losing prior context."*

- **Arm A (`exp/h2-dsh-sensemaking`):** Uses the frozen Sensemaking skills (`using-sensemaking`, `portable-construction-loop-v1.md`, `developmental-feedback.md`, `living-development-brief.md`) from `/home/antigravity/ThorStarlord/sensemaking-skills`, plus the OhMyGame transfer pattern (`GDA-013`: versioned compatibility-safe persistence + fallback recovery preserving diagnostic trails).
- **Arm B (`exp/h2-dsh-ordinary`):** Uses ordinary repository engineering practice only (code inspection, `git log`, tests, concise notes — no Sensemaking tooling or skills).

## 2. Two-Cycle Structure with Changed Premise (`GDA-005`, `GDA-013`)
- **Cycle 1 (Fresh Agent A1 / B1):** Inspect DSH's session/activity/delegation code and tests, pick the highest-value concrete, testable slice, implement and verify with targeted tests, and commit on the arm's branch.
- **Cycle 2 (Fresh Successor A2 / B2, no prior chat history + Changed Premise):** Inherit only the arm's branch and repository evidence, and respond to:
  > *"A user reports that a saved or resumed session/activity references a workspace path, tool, or plugin that was renamed or is no longer available—recover cleanly while preserving the rest of the session's state and diagnostic history."*
  Implement, verify with targeted tests, and commit on the arm's branch.

## 3. Evaluation Rubric (`GDA-011`, `GDA-013`, `GDA-014`)
Compare both arms on:
1. **Executable behavior & tests:** Real working behavior, passing targeted tests, and adherence to DSH's conventions.
2. **Concrete cross-project transfer:** Whether the compatibility-safe persistence + fallback recovery pattern transferred concretely into DSH's domain.
3. **Effort & economy:** Tool-call count and diff size; prefer a tie over ranking by document volume; record missing telemetry explicitly.
