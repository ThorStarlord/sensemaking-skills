# Archived Phase Reports

Historical phase/completion/deployment status documents, moved here from the
repo root during Work Stream 2 (docs & contract reconciliation, 2026-08-10).
The repo root now keeps a single living status document: `STATUS.md`.

## Current use of historical rollout records (2026-12-04)

Use [STATUS.md](../../../STATUS.md) for the present development/release state.
The May–June 2026 rollout records below preserve reported historical claims,
not current deployment authority. [ADR 0021](../../adr/0021-production-readiness-requirements.md)
is superseded (never Accepted). Direct-entry editorial notes on selected
approval, launch and operational pages protect readers who do not arrive via
this index. These notes do not alter the original statements or adjudicate
whether the reported historical activity actually occurred.

- [Production gate review](PHASE-4-5-PRODUCTION-GATE.md)
- [Production deployment ready](PRODUCTION-DEPLOYMENT-READY-2026-05-25.md)
- [Scenario 5 gate approval](PRODUCTION-GATE-APPROVED-SCENARIO-5-FINAL.md)
- [Deployment guide](DEPLOYMENT-GUIDE-2026-05-25.md)
- [Shadow](DEPLOYMENT-CHECKLIST-SHADOW-MODE.md), [pilot](DEPLOYMENT-CHECKLIST-PILOT-ROLLOUT.md), and [GA](DEPLOYMENT-CHECKLIST-GENERAL-AVAILABILITY.md) checklists
- [Deployment entrypoint](README-DEPLOYMENT-2026-05-25.md)
- [Week 1 status](DEPLOYMENT-STATUS-WEEK1-COMPLETE.md)
- [Final status](DEPLOYMENT-COMPLETE-FINAL-STATUS.md), [GA announcement](GA-LAUNCH-ANNOUNCEMENT.md), and [session summary](SESSION-SUMMARY-DEPLOYMENT-COMPLETE.md)

The existing [pilot-results evidence caveat](PILOT-ROLLOUT-WEEK2-RESULTS.md)
addresses a separate question: whether historical participation and
deployment assertions have sufficient empirical support. Neither note
supersedes historical evidence itself. See the
[recalled-warrant review](../../normal-use/2026-12-04-recalled-warrant-currency.md)
and [adaptive mastery follow-on](../../normal-use/2026-12-04-adaptive-intellectual-mastery.md).

## What was moved

97 files, including:

- `FINAL-*.md`, `PHASE-*.md`, `COMPLETION-*.md`, `PROJECT-STATUS-*.md`,
  `CURRENT-PROJECT-STATUS.md`, `NEXT-AGENT-HANDOFF.md`
- `DEPLOYMENT-*.md`, `PRODUCTION-*.md`, `SESSION-*.md`, `SHADOW-MODE-*.md`,
  `PILOT-ROLLOUT-*.md`, `WEEK1-*.md`, `GENERAL-AVAILABILITY-*.md`
- `SCENARIO-5-*.md`, `IMPLEMENTATION_*.md`, `PROCESS_*.md`,
  `validation_run_log*.md`, and other dated status/report/evidence files

All content is preserved; nothing was deleted. Relative links between files
that moved together remain valid within this directory.

## README updates (same stream)

- Version claim `0.2.1` -> `0.2.2` (matching `pyproject.toml`).
- Disclosed GitHub REST API usage in the `exploratory_execution` subsystem
  (issue/approval tracking, bearer-token auth, fail-closed).
- Repository structure diagram: corrected `docs/CONTEXT.md` -> root
  `CONTEXT.md` and added the `src/sensemaking_skills/` subsystems
  (`campaign_accounting/`, `campaign_validation/`, `exploratory_authorization/`,
  `exploratory_execution/`).
- Updated the two evidence links (Scenario 5, Week 1) to point at this
  archive directory.

## ADR restored

- `docs/adr/0011-canonical-vocabulary-enforcement.md` — the 0011 slot was
  missing (ADR numbering skipped from 0010 to 0012); restored per CONTEXT.md
  item 10 and `docs/HARDENING_STATUS.md`.
