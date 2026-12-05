# Fidelity correction: dispatch 1284 is an abridged representation, not the complete brief

**Status:** bounded correction to the 2026-12-05 handoff record, docs only. The
historical files in this folder and the vNext branch are unchanged. This note
corrects three statements: the retained dispatch's own preamble ("The full, real
brief is below, verbatim"), the consumer output's self-report (`04`, "the complete
real brief ... verbatim"), and the workpiece and errata that repeated them.

## Method

- **Source artifact:** `docs/prototypes/real-use-experiment-2026-08-09/01-repository-diagnostician-output.md`
  on `origin/prototype/repo-sensemaker-vnext` (head `b51822e7`; file last changed in `e7c8de36`).
- **Retained input:** [corrected-dispatch-1284-full.txt](corrected-dispatch-1284-full.txt) (20,355 bytes).
- **Comparison:** the brief from its `# Repository Sensemaking Brief` heading to end of
  file in the source, and to `--- END BRIEF ---` in the dispatch. Compared section
  headings, word counts, the `see file/lines` placeholder marker, and a word-level
  sequence diff. This is a comparison of content and structure, not a byte comparison.

## Results

| Item | Source `01` | Retained dispatch 1284 |
| --- | --- | --- |
| Brief length, words | 3,866 | 1,989 (51%) |
| Brief length, characters | 32,035 | 16,638 |
| Section 14 (ready-to-copy prompt, 138 words) | present | **absent** |
| Section 8 evidence quotes still `see file/lines` | 9 of 9 | 6 of 6 remaining; **3 entries dropped** (CONTEXT.md L322; CONTEXT.md L259-262; `experiments/solution-interaction-s2-v1/learning-v1.md` L144-152) |
| Section 15 (analysis), words | 1,041 | 547 (about 47% shorter) |
| Section 6.5 (fog type), words | 42 | 2 (the `primary_fog_type: product_fog` line kept; its rationale and the Section 15 cross-reference removed) |
| Section 12 (workflow), words | 83 | 26 |
| Section 2 (current shape), words | 165 | 57 |
| Section 5 (improvement opportunities), words | 109 | 40 |
| Section 11 (recommended next step), words | 96 | 61 |

**Section 11, the sentence that matters most for the owner's correction.** The source
says the combined action "directly enacts — rather than merely recommends — the 'stop
investing' half of the owner's question". The dispatch drops "rather than merely
recommends" entirely and says the fix "enacts the 'stop investing' half ... for the one
track evidence alone settles". The claim that the pairing "requires no owner strategic
decision" is kept in both. The explicit contrast between enacting and recommending is
the distinction the owner later relied on, and the dispatch no longer states it.

**Preamble and self-report.** The dispatch says the brief is "below, verbatim, exactly
as produced by a separate `repository-diagnostician` investigation". The consumer output
(`04`) says it received "the complete real brief ... verbatim" and that "every fact
load-bearing for the verdict was present verbatim in the brief". Both statements are
contradicted by the retained input. The facts the consumer's checks used (the
`owner_intent` uncertainty, its `thin` status, the `is_demonstrated_weakness` framing,
and the Section 11 pairing) do appear in the dispatch, but in paraphrased and condensed
wording. "Present in substance" is supported. "Verbatim" is not.

**Interaction dispatch 1375.** Its input is not retained in this folder or on the vNext
branch. The branch has only its output (`07-interaction-layer-output.md`), which states
that the complete brief was pasted "verbatim — all pasted directly into the prompt,
verified present before sending". The 16,063-byte figure in the errata comes from the
local orchestration transcript, which is not retained here. Under the mission rule,
1375 was not inspected and this limitation is preserved. The output's claim of
verbatim input is unverified.

## Representation categories applied to the record

These categories are distinct, and none of them is established by presence, by an
opening heading, or by a plausible verdict. They are not an ordered scale.

| Category | Meaning in this record | Instances |
| --- | --- | --- |
| **Absent input** | The artifact slot holds no artifact | Dispatch 1265 and dispatch 1365: placeholder text in place of the brief |
| **Informative but abridged representation** | Real content, but parts are omitted, condensed or paraphrased, and the text is not labelled as such | Dispatch 1284. Dispatch 1375 is unverified because its input is not retained |
| **Complete verbatim artifact** | The full artifact, unaltered | None retained for this brief. Source `01` is complete as text, but its nine Section 8 quotes are unfilled placeholders in the source itself |
| **Semantically adequate input** | Sufficient for the receiver's bounded responsibility to reach its conclusion without re-investigation | Partly, for 1284. The narrow CI-fix check it ran used Sections 6, 11 and 15 in paraphrased form. Adequacy against the complete brief was never tested |
| **Semantically defective input** | Contains a material error, or removes a distinction the task depends on | Source `01`: nine placeholder evidence quotes, and Section 11 bundles an evidence-resolved fix with a moratorium recommendation. Dispatch 1284: removes the enact-versus-recommend contrast in Section 11, drops Section 14 and the fog rationale, and drops three evidence entries |

## Corrections to earlier statements

1. The exchange workpiece described dispatch 1284 as "the complete brief in the prompt
   (20,355 bytes, retained in full)" and said the corrected dispatches "carried the full
   brief". Corrected in the workpiece: 1284 is an abridged representation.
2. The errata said "the corrected prompts delivered the complete brief". Corrected in
   an appended note, without deleting the original text.
3. The consumer output's verdict (`pursue_narrowed`) was produced from the abridged
   input. Its reasoning remains part of the record. Its claim of verbatim input is not
   accepted.
4. The worked inquiry in `docs/semantic-architecture/skill-system-intellectual-activity-worked-inquiry-v2.md`
   said "corrected inputs made the required material available" and that a corrected
   dispatch "can restore a prerequisite". Corrected there with a bounded note: the
   material was restored in substance, not in full.

## Limits that remain

- Source `01` is itself unfilled in Section 8. No receiver has seen the evidence it
  cites, and this correction does not check those quotations against their sources. The
  mission rule is that no consequential claim should rely on them without that check.
- The retained dispatch shows what was sent. It does not show how the orchestrator
  produced the abridged text: by hand, from a different version, or from memory. That
  process is not retained.
- The 1375 input is unavailable, so the record cannot say whether 1375 repeated the same
  defect.
