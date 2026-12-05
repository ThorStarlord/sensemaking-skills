# Record index and errata

The first reading file (B-record) stated that its sections were in the order they happened, and placed the owner's answer after the downstream runs. Both statements were wrong. This file corrects them. Sources are the branch `origin/prototype/repo-sensemaker-vnext` under `docs/prototypes/real-use-experiment-2026-08-09/`, the local orchestration transcript of 2026-08-09, and the retained files in this folder.

## Order of events

1. `00-pre-registration.md`: the owner's question and the known intent, written before the diagnostician ran.
2. `01-repository-diagnostician-output.md`: the brief. The first version on disk was a paraphrase pointing back to the chat tool-result. The corrected version contains the full brief.
3. In-conversation interaction synthesis, before the owner was asked. It bundled the CI-test fix and the moratorium as both ready regardless of the owner's answer. `02` describes this.
4. `02-clarification-and-synthesis.md`: the owner's answer. vNext is primary, S3 is secondary, and EXP-0001 is time-boxed. The owner separated the CI fix (evidence-resolved) from the moratorium (a recommendation, not an authorised decision).
5. `03-downstream-consumer-attempt-1-FAILED.md`, dispatch 1265 (result 1266): the brief slot held a placeholder. The receiver searched the repository and read `00`, `01` and `02`, including the owner's answer. It returned a verdict it labelled invalid.
6. `04-downstream-consumer-output.md`, dispatch 1284 (retained in full as `corrected-dispatch-1284-full.txt`): the complete brief in the prompt, and no repository access beyond the receiver's own SKILL.md.
7. `06-interaction-layer-attempt-1-CONTAMINATED.md`, dispatch 1365: the brief slot held a placeholder again. The receiver searched and reached the experiment folder, including `02` and the retrospective. It flagged its own contamination.
8. `07-interaction-layer-output.md`, dispatch 1375: the complete brief in the prompt, an explicit bar on repository search, one tool call.
9. `05-retrospective.md`: a first version was committed with `00` to `04`, so it existed before the interaction runs. The second interaction attempt, step 7, could read it. It was amended with an addendum after `07`, in the same commit as `06` and `07`. Both states are the same file.
10. The assumption ledger, round 3b: the owner's review, written after `07`.

## Corrections to what earlier readers were given

- The failed prompts 1265 and 1365 told receivers not to re-diagnose the repository, and to stop and note if they wanted to open repository files. Neither said what a receiver should do if the brief was missing. The corrected prompt 1375 added an explicit bar on search. So the search in attempts 1 and 2 was not against an instruction in those prompts. It was a response to a missing input.
- The corrected prompts delivered the complete brief: 1284 was 20,355 bytes and 1375 was 16,063 bytes. The placeholder's stated reason, "prompt length", was therefore not a size limit that the record shows.

## Facts about the brief

- Section 10 calls the moratorium "a policy decision, not code". Section 11 pairs the moratorium with the CI-test fix "in the same pass" and says the combined action "requires no owner strategic decision". So the bundling error originates in Section 11 as well as in the in-conversation synthesis.
- All nine evidence excerpts in Section 8 have `quote: "see file/lines"`. Those are placeholders. The brief's evidence quotations were never filled in.
- No receiver opened the failing test file or ran it. The CI state the brief reports is dated 2026-08-09.

## Confounds in the corrected runs

- The corrected prompts were framed around the question they were testing. The interaction prompt asks how Section 11 is handled, so the corrected runs cannot show whether the brief alone yields the split.
- The downstream runs happened after the owner had decided. They tested the reasoning behind the decision. They did not feed it.

## Correction 1 (2026-12-05): dispatch 1284 was not the complete brief

The statements below were written earlier in this file and in the workpiece. They are kept as written. The corrections follow. The full comparison is in [dispatch-1284-fidelity-correction.md](dispatch-1284-fidelity-correction.md).

- **Stated, earlier:** "The corrected prompts delivered the complete brief: 1284 was 20,355 bytes and 1375 was 16,063 bytes."
  **Corrected:** Dispatch 1284 delivered an abridged brief, about 51% of the source's words (1,989 of 3,866). Section 14 is absent. Three of nine evidence entries are dropped. Section 15 is about 47% shorter, and Section 6.5 and Section 11 are reworded. The enact-versus-recommend contrast in Section 11 ("rather than merely recommends") is missing. The 20,355-byte figure is the size of the abridged text, not of the complete brief.
- **Stated, earlier:** dispatch 1284 is "retained in full", and its consumer read "the complete real brief ... verbatim".
  **Corrected:** The retained file is complete as a record of what was sent. What was sent was not the complete brief. The preamble's "verbatim" label is false.
- **Stated, earlier:** the 1375 prompt contained "the complete brief" (16,063 bytes).
  **Corrected:** The 1375 prompt is not retained in the record. The output's statement that the brief was pasted verbatim is unverified. The 16,063 figure comes from the orchestration transcript, which is not retained here. Not inspected.
- **Stated, earlier:** the round-2 revision and the workpiece described the interaction run as an independent reproduction of the split from the complete brief.
  **Corrected:** The reproduction used an input whose representation is unverified. Its evidential weight is lower than the earlier text stated.
- **Not changed:** the placeholder failures in dispatches 1265 and 1365, and the chronology in "Order of events", are unaffected by this correction.

Mission classification of the record's inputs: absent input (1265, 1365); informative but abridged representation (1284); complete text with unfilled evidence (source `01`, nine placeholder quotations); input not retained (1375). None of the four is established as a complete verbatim artifact that was delivered and verified.
