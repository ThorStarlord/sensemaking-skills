# Historical status index: production-deployment approval records (2026-05-25 cycle)

This index identifies archived records whose recorded decision is an approval for production deployment, general availability or a go decision for general availability. The archived files are preserved unchanged; this index adds only present-authority status. It does not assess whether the recorded testing was accurate as history. Quotations are the decision text as written, with markup and emoji removed.

**Present authority.** `STATUS.md` records the repository in construction phase for `1.0.0rc5.dev0`, with release qualification open. ADR 0021 (production-readiness requirements) is SUPERSEDED and was never Accepted; ADR 0017 was superseded on 2026-08-18. None of the decisions below is current authority for production deployment, general availability or release.

| Archived record (`docs/archive/phase-reports/`) | Recorded decision, as written | Status now |
| --- | --- | --- |
| `COMPLETION-CHECKLIST-2026-05-25.md` | "Approval Decision: APPROVED FOR PRODUCTION DEPLOYMENT" (line 247) | Historical approval; superseded |
| `DEPLOYMENT-GUIDE-2026-05-25.md` | "Approval: APPROVED FOR DEPLOYMENT" (line 5) | Historical approval; superseded |
| `PHASE-4-5-PRODUCTION-GATE.md` | "Gate Decision: PASSED — APPROVED FOR PRODUCTION DEPLOYMENT" (line 39) | Historical approval; superseded |
| `PHASE-4-COMPLETE-FINAL-UPDATED.md` | "Approval Status: APPROVED FOR PRODUCTION DEPLOYMENT" (line 20) | Historical approval; superseded |
| `PHASE-4-FINAL-COMPLETION-2026-05-25.md` | "Gate Status: APPROVED FOR PRODUCTION DEPLOYMENT" (line 252) | Historical approval; superseded |
| `PRODUCTION-GATE-APPROVED-SCENARIO-5-FINAL.md` | "Status: APPROVED FOR PRODUCTION DEPLOYMENT" (line 162) | Historical approval; superseded |
| `PRODUCTION-DEPLOYMENT-READY-2026-05-25.md` | "...verified, tested, documented, and approved for production deployment" (line 328) | Historical approval; superseded |
| `SESSION-COMPLETE-2026-05-25-FINAL.md` | "Status: APPROVED FOR PRODUCTION DEPLOYMENT" (line 248) | Historical approval; superseded |
| `WORK-SUMMARY-2026-05-25-FINAL.md` | Records an update to "APPROVED FOR PRODUCTION DEPLOYMENT" (line 62) | Historical approval; superseded |
| `PILOT-ROLLOUT-WEEK2-EXECUTION-LOG.md` | "Decision: GO FOR GENERAL AVAILABILITY" (line 246) | Historical go decision; superseded |
| `PILOT-ROLLOUT-WEEK2-RESULTS.md` | "Decision: GO FOR WEEK 3 GENERAL AVAILABILITY" (line 18) | Historical go decision; superseded |
| `DEPLOYMENT-COMPLETE-FINAL-STATUS.md` | "Decision: GO FOR WEEK 3 GENERAL AVAILABILITY" (line 58) | Historical go decision; superseded |
| `SESSION-SUMMARY-DEPLOYMENT-COMPLETE.md` | "Go/no-go decision made: GO FOR GENERAL AVAILABILITY" (line 61) | Historical go decision; superseded |

**Not annotated here.** Other records in this folder call the system "production ready" in status summaries (for example `FINAL-PROJECT-STATUS.md`, `IMPLEMENTATION_COMPLETE.md` and `README-DEPLOYMENT-2026-05-25.md`). They are historical status claims rather than approval records, and they carry no present authority. Records such as `GATE-REVIEW-READY-2026-05-25.md` and `SCENARIO-5-CLEAN-TEST-EVIDENCE.md` contain gate-review or gate-evidence sections; they do not record an approval decision and are not classified here.

Use `STATUS.md` and the current accepted ADRs for present state. Use this index only to find the archived records.
