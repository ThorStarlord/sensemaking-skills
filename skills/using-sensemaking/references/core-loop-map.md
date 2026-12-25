# Core Integrated Loop Map (Navigating the Packaged Skills)

`sensemaking-skills` packages ~70 Skills, but **only a small core loop** is needed for everyday sustained development. Load specialized Skills only when a concrete problem demands them.

**Execution mode:** In an authorized repository, using the core loop defaults to **write mode** (creating and updating living repository artifacts). Use **read-only mode** only when explicitly requested (e.g., dry run) or when write authority is absent.

## The 8-Step Integrated Loop

1. **Orient (`using-sensemaking`):** Read `docs/development-brief.md`, `docs/developmental-knowledge.md`, and run `sensemaking-skills semantic cli-map --json` if you need to locate core continuity commands.
2. **Outer-Loop Stages (when direction is open or reopened):**
   - Stage 1: `owner-intent-reconstruction`
   - Stage 2: `domain-understanding-development`
   - Stage 3: `product-design-construction` + `product-design-adequacy-assessment`
   - Stage 4: `product-architecture-alignment-review`
   - Stage 5: Roadmap & `development-strategy-review`
3. **Select Next Move:** Check `docs/adaptive-stage-selection.md`, `semantic responsibility-query`, and `docs/subsystems/README.md` (when present). Before polishing recently touched files, also consider a bounded investigative probe on an untouched older subsystem as a competing move.
4. **Build & Verify (Inner Loop):** Implement the simplest warranted slice and run targeted tests.
5. **Return Bridge Review:** Run the `Inner-to-outer return bridge review` method inside `development-strategy-review` to classify the return (Clean Completion, Generative Discovery, Realization Friction, Contradiction, or External Blockage).
6. **Update Commitments:** Record lifecycle changes via `semantic responsibility-transition` (or `responsibility-add`) and trace impact via `semantic responsibility-impact --id <ID> --json`.
7. **Update Living Knowledge:** Capture or evolve causal lessons via `semantic knowledge-lesson-add`, `semantic knowledge-lesson-revise`, and `semantic knowledge-lesson-audit`.
8. **Reconcile & Handoff:** Run `semantic continuity-reconcile-check --repo . --json` (and `semantic adaptive-supersede-draft` if an active selection expired by success) and refresh `docs/development-brief.md`.

## Install Profile Note

The 5 Forward specialist Skills (`owner-intent-reconstruction`, `domain-understanding-development`, `product-design-construction`, `product-design-adequacy-assessment`, `product-architecture-alignment-review`) and `development-strategy-review` are installed by the default `full` profile (`setup-skills`). They are **not** included in `--profile entrypoint` (which installs the 31-Skill repository-understanding subset).

