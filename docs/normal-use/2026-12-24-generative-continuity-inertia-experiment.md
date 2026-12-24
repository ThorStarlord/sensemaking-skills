# Wave 3: Generative Continuity & Intellectual Inertia Experiment (`GDA-008`)

- **Date:** 2026-12-24
- **Baseline:** `sensemaking-skills` `main` at `7cf5d4b`
- **Protocol:** Paired read-only fresh-agent comparison (zero shared conversation history) testing whether `docs/developmental-knowledge.md` + `developmental-ontology-v1.md` + reconciled continuity surfaces enable stronger generative origination than standard repository surfaces (`README.md`, `CHANGELOG.md`, `src/`), while explicitly auditing for **intellectual inertia** (deferring passively to inherited lessons).

---

## 1. Side-by-Side Comparison

| Dimension | Arm A — Integrated Developmental Knowledge | Arm B — Ordinary Practice Control |
| --- | --- | --- |
| **Inputs read** | `docs/development-brief.md`, `docs/developmental-knowledge.md`, `docs/developmental-responsibilities.md`, `developmental-ontology-v1.md` | `README.md`, `CHANGELOG.md`, `src/sensemaking_skills/` (continuity/knowledge docs excluded) |
| **Originated capability** | **`semantic continuity-closeout`** — opt-in post-PR closeout combining `responsibility_register.py` + `developmental_knowledge.py` + `substantive_reconciliation.py`, generating a pre-filled Steward supersession stub when expiration-by-success fires. | **`semantic continuity-status`** — single read-only change-to-responsibility briefing composing `workspace-changes` + `evidence_recheck` + `trace_feedback_impact` + `check_substantive_reconciliation`. |
| **Displaced rival** | Formal typed knowledge graph / ontology store (rejected due to Lesson 1 maintenance cliff & Lesson 2 ordinary-practice economy). | Automated post-merge responsibility transitions / lesson drafting (rejected: violates `action_authorized: False` / `semantic_truth_established: False`). |
| **Live bug caught** | `docs/developmental-knowledge.md` Lessons 1–3 lacked `- **Status:** \`active\``, so `substantive_reconciliation.py` parsed `lesson_statuses` as `[]`. | `RESP_ID_RE` in `substantive_reconciliation.py` hardcoded `GDA\|HIST\|NLF`, silently failing on external `continuity-init` repos (`INIT-001`). |
| **Inertia check (Critical independence)** | **No inertia observed.** Directly challenged Lesson 2's pivot toward generative continuity, warning against moving the goalposts toward harder-to-falsify claims and self-referential meta-tooling before `GDA-014` uncoached external adoption passes. | **Strong architectural critique.** Challenged `README.md`'s "lightest useful process" claim against `semantic_cli.py` having grown to a 2,906-line flat group of ~55 commands. |

---

## 2. Empirical Synthesis

1. **Zero documentation inertia observed:** Arm A did *not* defer passively to `docs/developmental-knowledge.md`; it used the causal lessons to synthesize a concrete cross-surface workflow (`continuity-closeout`) while independently challenging Lesson 2's strategic framing.
2. **Complementary strengths, not a one-sided win:** Arm A synthesized along the **developmental-continuity seam** (closing the post-PR Steward supersession loop), while Arm B synthesized along the **codebase-architecture seam** (composing `workspace-changes` with `trace_feedback_impact` and catching the hardcoded `GDA|HIST|NLF` portability bug).
3. **Immediate product repairs applied from both arms:**
   - Added `- **Status:** \`active\`` to Lessons 1–3 in `docs/developmental-knowledge.md` (Arm A catch).
   - Generalized `RESP_ID_RE` in `src/sensemaking_skills/semantic_architecture/substantive_reconciliation.py` to `[A-Z][A-Z0-9]*-\d{3}` so external `INIT-001` repos work cleanly (Arm B catch).
4. **Claim ceiling:** Advances `GDA-008` (*Consequential intellectual transformation*) from `proposed` to `exercised` (`TR-027`); held below `fulfilled` pending uncoached external multi-cycle origination on an unfamiliar repository (`GDA-014`).
