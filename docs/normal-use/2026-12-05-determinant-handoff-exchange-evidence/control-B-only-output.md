# Control output: reader without the candidate operation (B and Q only)

Returned by the subagent. Access log as reported: Q (one read), B (three ranges). No commands, no repository files.

**1. Originating step and what receivers needed**

repository-diagnostician was given the owner's verbatim question, a recovered known_intent summary, and read-only repository access (B2). It returned a 15-section vNext brief (B3). Its weakest boundary is execution-governance overinvestment (about 29,401 lines, about 40% of tracked Python, Markdown and YAML lines). Its Section 11 recommends a CI-test fix and a moratorium on new governance scope "in the same pass." Its one owner-intent uncertainty is the three-way track ranking, marked thin. The vnext-review-consumer needed the full brief plus one proposed direction, so it could judge that direction without re-investigating. The interaction layer needed the brief plus known intent to classify uncertainty, ask one neutral question, and synthesize.

**2. Where each handoff failed**

- Brief to durable file (artifact production). The full brief was in the subagent's return, but file 01 on disk was a paraphrase pointing to "the parent conversation's tool-result" (B3, B5). The orchestrator persisted a summary, not the artifact.
- Consumer, attempt 1 (B4-B5). The brief slot held a placeholder, so the brief was never delivered (artifact delivery; missing prerequisite). The root cause is a harness with no structural input supply, so the brief is retyped by hand (host or harness limitation). The receiver had repository access, searched, read the pointer and owner-answer file 02, and used 02's content in its verdict (effective access; appropriation; access/isolation). It also breached its Boundary Rule 2 with a non-canonical verdict from repo files, and disclosed this (authority boundary). Mechanical completion occurred; integrated accomplishment did not.
- Consumer, corrected (B8-B9). Delivery, access and appropriation held: the output quotes brief-only facts such as the Section 11 wording and the domain list. The consequential change was small. Integrated accomplishment is not shown.
- Interaction layer, first in-conversation run (B15, B17). The owner reports it presented the CI fix and the moratorium as both "ready regardless of the owner's answer." This is a failure of intellectual composition. A brief-level contradiction contributed: Section 10 calls the moratorium "a policy decision, not code," but Section 11 says the bundle "requires no owner strategic decision."
- Interaction layer, attempt 1 (B10-B12). Same placeholder, same search, same contamination. The receiver's own report says it learned the prior question and answer.
- Interaction layer, corrected (B13-B14). Delivery held: its output reproduces brief figures such as 29,401 lines and the 2026-08-18 window. It made a real consequential transformation by splitting Section 11 into act-now and owner-decides. Integrated accomplishment is not shown; the CI fix was never implemented.

No semantic misunderstanding appears in the record.

**3. What receivers added**

The consumer's pursue_narrowed verdict rests on the brief's is_demonstrated_weakness=true: the CI fix addresses a symptom, not the broad weakness. That inference is sound, but it mostly restates Section 11's pairing as a scope gap, and it could not check the CI claim. Its proposal had already excluded the moratorium, so the owner's split came from the scope, not from the consumer.

The interaction layer added more. It reconciled the Section 10/11 contradiction, noticed that the brief's structured uncertainty never named the moratorium question, and separated the stop-investing half (evidence-backed, not decision-changing) from the focus half (decision-changing). Its three-way question restates the brief's own uncertainty.question, and its stop-investing advice repeats the brief.

The owner's ranking (vNext primary, citing construction cost already paid) came from the owner. The brief said it could not establish that ranking.

**4. What the record does not show**

- That the brief resolved the track question, as the retrospective (B17) claims. The brief said it could not; the owner answered.
- That is_demonstrated_weakness "produced a correct verdict difference." No run had the field false, so there is no counterfactual.
- That the CI root cause is established. The record shows no receiver opening test_runner.py or running the test, and every evidence excerpt's quote field reads "see file/lines." The failure message fits the clock diagnosis, but no one showed the fix restores green. The brief is a 2026-08-09 snapshot; today is 2026-12-05, so current CI state is unknown.
- That the brief is validated as the handoff boundary (KEEP). It rests on one clean consumer run and one clean interaction run, both on one brief. Both corrected prompts already carried the bundling problem: the interaction prompt says it tests how Section 11 is handled, and the consumer's proposal excludes the moratorium. Neither run tested whether the brief alone yields the split.

Limits: I did not see on-disk files 01, 02, 04 or 05, the first in-conversation synthesis, or the full text of the corrected dispatches (B8 and B13 show headers and excerpt markers only). I have no repository state.

**5. Smallest change**

No Sensemaking product change is warranted. The recurring failure is in dispatch composition: the placeholder appeared twice. Change existing practice only:

(a) Persist the subagent's full return verbatim to its durable file before dispatch, and cite that path in the prompt instead of retyping the content.
(b) Before sending, scan the prompt for placeholder text such as "omitted," "substitute," or "reproduce here."
(c) Add one line to artifact-consuming dispatches: if a named input is missing or is only a pointer, stop and report; do not search the repository.

Evidence it works: in the next artifact-consuming dispatches, no placeholder reaches a prompt; each receiver's access log lists only the files its prompt named; and a control dispatch with a deliberately missing path stops without searching. If the control searches, (c) is insufficient. The bundling error needs no product change yet; the owner's requested differently shaped replication is the right test.

**6. What could make this wrong**

The chronology. The record says its sections are "in the order they happened," yet the owner's answer (B15) sits after the downstream runs, while attempt 1's consumer read the answer file and its interaction layer reports knowing the recorded answer. One of these is wrong. If the reads were misreported, attempt 1 was not contaminated by the answer. If the answer came later, the corrected runs came before the owner decided. The prompt-framing and proposal-wording confounds in part 4 hold either way, because I read those prompts directly.

---

Note added by the orchestrator when retaining this output: the chronology point in section 6 is correct. The owner's answer (02) preceded the downstream runs, and attempt 1's consumer did read it. The errata in record-index-and-errata.md give the order. Point (c) in section 5, the receiver-side rule for a missing input, is not yet tested. The failed prompts gave no instruction on a missing brief, so a control dispatch with a deliberately missing path remains a candidate for a later test.
