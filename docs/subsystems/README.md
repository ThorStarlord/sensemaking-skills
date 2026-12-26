# Subsystem Living Artifacts & Index

This directory provides a **dedicated local home for major subsystems** of `sensemaking-skills`, paired with the **Subsystem Index** below so any agent can see at a glance which subsystems have been probed, what changed in each, and which remain untouched.

## Contract (Lightweight & On-Demand)

1. **Create on demand:** Only create `docs/subsystems/<name>.md` when a major subsystem is actually probed or actively developed. Never pre-create empty stubs for all 56 CLI commands.
2. **Local update scope:** Update a subsystem's file only when you probe or modify *that* subsystem—never touch unrelated subsystem files during ordinary PRs.
3. **Compact structure (~30–50 lines):** Every subsystem artifact covers:
   - **Purpose & Scope**
   - **Owning Files & CLI Entrypoints**
   - **Last Probed & Current Standing**
   - **Observed Findings & Known Invariants**
   - **Open Questions & Linked Lessons / PRs**
4. **Relationship to repo-wide artifacts:**
   - `docs/development-brief.md` answers *where are we now?* (repo-wide)
   - `docs/developmental-responsibilities.md` answers *what have we committed to accomplishing?* (repo-wide)
   - `docs/developmental-knowledge.md` answers *what cross-cutting causal lessons have we earned?* (repo-wide)
   - `docs/subsystems/<name>.md` answers *what do we know about this specific subsystem right now?* (subsystem-local)

---

## Subsystem Index

| Subsystem | Artifact | Last Probed | Standing | Key Lessons / PRs |
| :--- | :--- | :--- | :--- | :--- |
| **`setup-skills` & Install Profiles** | [`setup-skills.md`](setup-skills.md) | `842ff23` (PR #1502) | Healthy *(`entrypoint` expanded 31→37; `full` default)* | Lesson 8, PR #1502 |
| **`knowledge-audit` & `cli-map`** | [`knowledge-audit.md`](knowledge-audit.md) | `dcbd5ce` (PR #1477) | Healthy *(live Click descriptions added)* | Lesson 9 |
| **`patch-rehearsal`** | [`patch-rehearsal.md`](patch-rehearsal.md) | `7bc9d16` (PR #1478) | Healthy *(safe on Python diffs)* | Lesson 10 |
| **`decision-replay`** | [`decision-replay.md`](decision-replay.md) | `18bd723` (PR #1480) | Healthy *(verified on 5-commit span)* | Lesson 11 |
| **`workspace-orient` & Review Context** | [`workspace-orient.md`](workspace-orient.md) | `5711003` (PR #1487) | Healthy *(used uncoached on `ohmygame`)* | Lessons 11, 13 |
| **`verification-plan`** | [`verification-plan.md`](verification-plan.md) | `bf35afb` (PR #1485) | Healthy *(verified live)* | PR #1485 |
| **`refactor-rename`** | [`refactor-rename.md`](refactor-rename.md) | `9f8b837` (PR #1489) | Healthy *(minor temp-cleanup warning)* | PR #1489 |
| **Untouched older subsystems** *(e.g. `scene-composition`, `design-lab`)* | *(Create on demand)* | *Unprobed* | Unprobed *(Door 2 candidates)* | — |
