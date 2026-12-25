# Uncoached External Adoption Trial (GDA-014) & `verification-plan` Probe

- **Date:** 2026-12-25
- **Sensemaking revision:** `97fd068` (`ThorStarlord/sensemaking-skills`)
- **External target:** `ThorStarlord/deepseek-harness` (`master` @ `076de1e2`, read-only disposable orientation)
- **Responsibilities:** `GDA-014` (uncoached external adoption), `GDA-007` / `GDA-010` (living knowledge compression at >10 active lessons)

## 1. Uncoached Fresh-Agent Trial (`GDA-014`)

A fresh `self` subagent was given only the path to `skills/using-sensemaking/SKILL.md` and the CLI invocation (`PYTHONPATH=... python3 -m sensemaking_skills.cli`), with **zero hints** about `workspace-orient`, `cli-map`, `core-loop-map.md`, `continuity-init`, Door 1, or Door 2.

### Observed Behavior
- **What worked:** The agent loaded `using-sensemaking/SKILL.md`, followed `ontology-first-entry-v1.md` and `cli-operations-v1.md`, ran `skill-compat --json` (`compatible: true`), respected the read-only boundary, and produced a grounded, high-signal engineering recommendation for `deepseek-harness` (Priority 1: multi-repository orchestration in one conversation, citing PR #99, PR #64, `docs/fork-foundation.md`, and the roadmap's 3 open owner choices).
- **What was missed (critical falsification signal):** The uncoached agent **did not discover `core-loop-map.md`, `semantic cli-map`, or zero-flag `semantic workspace-orient`**.
- **Reported friction:**
  1. `using-sensemaking/SKILL.md` is 249 lines (~30 KB) with dense inline links, making the lean cold-start path hard to spot.
  2. Section 7 bolds creating a session receipt under `.sensemaking/receipts/` without noting the read-only/no-write-authority exception inline.
  3. `cli-operations-v1.md` focused on existing `.sensemaking/` graphs, Python files, or Godot scenes rather than surfacing zero-flag `workspace-orient` or `cli-map` for a cold TypeScript monorepo.

## 2. Live `semantic verification-plan` Probe

Ran `semantic verification-plan --path src/sensemaking_skills/semantic_architecture/cli_surface_map.py --symbol build_cli_surface_map --inspection-focus --json` on `97fd068`.
- **Result:** Exited `0` on the first try (`code: SEMANTIC_VERIFICATION_INSPECTION`, `gaps: 4`, `limits: 11`, `action_authorized: False`, `semantic_truth_established: False`, `tests_executed: False`).
- **Conclusion:** Completes live verification of all 6 probed subsystems (`setup-skills`, `knowledge-audit`, `patch-rehearsal`, `decision-replay`, `workspace-orient`, `verification-plan`).

## 3. Living Knowledge Compression Exercise (Lesson 7 Rule)

Recording Lesson 13 brought `docs/developmental-knowledge.md` to 13 total / 11 `active` lessons, crossing the Lesson 7 threshold (`active > 10`). Lesson 6 (*flat CLI sprawl*) was cleanly transitioned to `superseded` (superseded by Lessons 9 and 13), returning `active` lessons to 10 while preserving full causal history.

## 4. Re-Test #2 After PR #1486 (`ThorStarlord/ohmygame` @ `ee6753bc`)

A second uncoached fresh `self` subagent was given the exact same zero-hint prompt on `/home/antigravity/ThorStarlord/ohmygame` (`144bac4`).

### Observed Improvement & Remaining Friction
- **PR #1486 Section 7 fix verified:** Zero receipt-vs-read-only confusion; the agent immediately applied strict read-only inline reporting.
- **`semantic workspace-orient` discovered & used:** The agent ran `semantic workspace-orient --repo /home/antigravity/ThorStarlord/ohmygame`, getting `SEMANTIC_REPOSITORY_ORIENTATION` (1,634 eligible files: 1,249 TS, 65 MD, 26 JS, 1 Py; 12 manifests) and recommending a concrete, source-grounded security slice (encrypting plugin secrets at rest in `src/daemon/plugin-values.ts` using the existing Connections encryption pattern).
- **Remaining friction:** The agent loaded `ontology-first-entry-v1.md` (not `cli-operations-v1.md`) and found `workspace-orient` via `semantic --help` because `ontology-first-entry-v1.md` still named `workspace-query --operation product-outline` instead of `workspace-orient --repo <path> --json`.
