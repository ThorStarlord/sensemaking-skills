# Handoff as intellectual exchange: the vNext failures, the determinant principle and a bounded reader exchange

**Status:** retained intellectual workpiece, docs only. It is a read-only analysis of the vNext real-use record, plus one bounded exchange with fresh readers. It is not a tested claim about handoff reliability, comparative superiority over a direct agent, or collective emergence. Inputs, outputs and the failure transcripts are retained under [2026-12-05-determinant-handoff-exchange-evidence/](2026-12-05-determinant-handoff-exchange-evidence/). Start with its [record-index-and-errata.md](2026-12-05-determinant-handoff-exchange-evidence/record-index-and-errata.md), which corrects two framings of the record, and with [dispatch-1284-fidelity-correction.md](2026-12-05-determinant-handoff-exchange-evidence/dispatch-1284-fidelity-correction.md), which corrects a third: the "corrected" dispatch 1284 was an abridged representation labelled verbatim, not the complete brief. Where this workpiece below repeated the earlier description, it now states the corrected one.

## 0. Decision note

- **Question.** What made one agent's contribution productive material for another agent's activity in the vNext experiments, and why did the subagent handoffs fail?
- **Sources.** The vNext record on `origin/prototype/repo-sensemaker-vnext` under `docs/prototypes/real-use-experiment-2026-08-09/`, and round 3b of `docs/prototypes/repo-sensemaker-vnext.md`. The 2026-08-09 orchestration transcript (local, not committed; its failed dispatches and returns are retained as evidence). The runtime on `main` (`scripts/workflow-runtime.py`). Ontology v2 and its composition chapter on `main`. The Pinnacle design, section 7, on `main`.
- **Decision.** No product construction is warranted. The subagent handoffs failed because the orchestrator sent a placeholder instead of the artifact, and because the originating artifact was not durable at first. The runtime already passes inputs as durable resolved paths, so the failure sat in an ad hoc dispatch outside the runtime. The determinant principle is narrowed to a test-design check and is rejected as an explanation of this record. The transferable parts already exist in guidance: SKD-05, SKD-09, SKD-10 and SKD-18, the composition table, and ledger round 3b.

## 1. The recovered record

Rows follow the order in which things happened. Each row gives what the step was asked, what it produced, what its receiver needed, what reached it, and where a failure sat.

| Step | Asked / needed | What reached it | What it did | Where the failure sat |
| --- | --- | --- | --- | --- |
| Originating: repository-diagnostician (dispatch 1229) | The owner's question, the known intent, read-only investigation | Its own repository access | Produced a 15-section brief, about 33 KB (branch file `01`, 33,064 bytes). Its findings, as the brief reports them: `main` CI red, traced to a test coupled to a mutable package (`test_runner.py:172-188`); an overinvestment pattern (about 29,401 lines, about 40% of tracked source); a three-way track question classed `owner_intent`. Its Section 11 pairs the CI fix with a moratorium "in the same pass" and calls the combined action one that "requires no owner strategic decision" | No failure in production. The return reached the orchestrator as a tool result. The file written to disk (`01`) was a paraphrase pointing back to that result, so the artifact was not durable at first |
| In-conversation interaction synthesis (no subagent, before the owner was asked) | The brief, in the orchestrator's own context | The brief, in full | Bundled "fix the CI defect" and "adopt a moratorium" as both "repository-evidence-resolved, ready regardless of the owner's answer". The bundling followed Section 11's wording, which Section 10 contradicts: Section 10 calls the moratorium "a policy decision, not code" | Composition and authority. The error originates in the brief as well as the synthesis. The owner caught it in the live question |
| Owner's answer (`02`) | A neutral three-way question | The question, and the bundling described | Chose vNext as primary, S3 secondary, EXP-0001 time-boxed. Separated the CI fix ("repository-evidence-resolved defect candidate") from the moratorium ("evidence-supported product recommendation, not an automatically authorized decision"). Ruled out another round: "Do not start another feature-construction round from the findings" | Not a failure. This is the consequential transformation in the record, and it happened before every downstream run |
| Consumer, attempt 1 (vnext-review-consumer, dispatch 1265, file `03`) | The full brief, verbatim, and one proposed direction | A placeholder note in place of the brief, sent unfilled | Declined to fabricate the brief, which is correct. Searched the repository, read `00`, `01` and `02`, including the owner's answer that already existed. Returned a verdict it labelled non-canonical and "should not be counted as a valid exercise" | Delivery at composition, plus isolation, plus a read of the owner's decision |
| Consumer, corrected (dispatch 1284, file `04`) | The same | An abridged brief in the prompt (20,355 bytes, retained in full): about 51% of the source's words, Section 14 absent, three evidence entries dropped, Section 11 reworded. It was labelled "the full, real brief ... verbatim". Plus the proposed direction. Access log: its own SKILL.md only | `pursue_narrowed`. Flagged that its own check #2 and #3 text does not say whether an uncertainty elsewhere in the brief gates a proposal that does not touch it | Representation: an informative but abridged input, mislabelled as verbatim (see [the correction](2026-12-05-determinant-handoff-exchange-evidence/dispatch-1284-fidelity-correction.md)). The verdict mostly restates the brief's split as a scope gap. The proposal had already excluded the moratorium, so the split came from the input, not from the receiver. It ran after the owner's decision. Its verbatim self-report is not accepted |
| Interaction layer, attempt 1 (dispatch 1365, file `06`) | The complete brief, verbatim | A placeholder again, after attempt 1 had already failed the same way | Searched the experiment folder, including `02`, the owner's answer, and the retrospective's first version, then stopped and flagged its own contamination | Delivery at composition, repeated, plus isolation |
| Interaction layer, corrected (dispatch 1375, file `07`) | The same | Its output states that the complete brief was in the prompt, and gives a size of 16,063 bytes, plus an explicit bar on repository search. Its file records a presence check before sending. **The prompt itself is not retained in the record, so its representation is unverified** and was not inspected | Separated the CI fix from the moratorium and asked the same neutral three-way question | Unverified input. Its output reproduced the split on a fresh reader from the brief as it was described to it, so this is reproduction, not independent discovery across briefs. Its prompt also framed the question around Section 11 |

**Available but not used.** Two existing arrangements were in the repository and not exercised by the dispatches. The first is the runtime's artifact-path contract. `_resolve_step_inputs` returns `resolved_inputs` with `"type": "artifact_path"`, the step context carries `expected_output_path`, and a missing input is refused with a message naming its path (`scripts/workflow-runtime.py`). The contract is on `main` and was already present at the experiment's base commit `e790f30`. The second is delegation guidance: `skills/using-sensemaking/references/practical-agent-architecture-v0.md` section 9 and `evidence-and-closure-v1.md` section 6, under which a delegated result is evidence, not a decision. The dispatches specified responsibility and stop conditions. They did not specify how the artifact reaches the receiver.

**Errata to the record's own framing.** The first reading file stated that its sections were in the order they happened, and placed the owner's answer after the downstream runs. Both were wrong. The owner's answer preceded the first consumer attempt, and that attempt read it. The retrospective's first version was committed before the interaction runs, so the second interaction attempt could read it. The failed prompts 1265 and 1365 told receivers not to re-diagnose the repository, but said nothing about what to do when the brief was missing. The explicit search bar appears only in the corrected prompt 1375. The full chronology and these corrections are in [record-index-and-errata.md](2026-12-05-determinant-handoff-exchange-evidence/record-index-and-errata.md).

## 2. Where the failure sat

The distinctions the question asked for, applied to the record:

| Distinction | What the record shows |
| --- | --- |
| Artifact production | Succeeded. A substantive 15-section brief with findings the brief presents as checked |
| Artifact delivery | Failed at dispatch twice (placeholders). Incomplete at persistence once (a paraphrase on disk, later corrected). The corrected dispatches did not deliver a verified complete brief: 1284 was an abridged representation labelled verbatim, and 1375's input is not retained |
| Access to the brief | None in either failed dispatch: the receivers searched for it. In both corrected runs the brief, or an abridged form of it, was in the prompt |
| Appropriation | Present in the corrected runs, in paraphrased form for 1284. The verdict and the split used the brief's fields (`is_demonstrated_weakness`, `uncertainty.source`, `owner_intent_state.status`). The consumer's scope ambiguity is a finding about its own checks, not a new relation in the brief |
| Consequential transformation | The owner's decision, made before the downstream runs, is the transformation of the decision. The downstream runs narrowed the scope of one proposal and confirmed the split. They tested the decision; they did not change it |
| Mechanical completion versus integrated accomplishment | The validators passed and the pipelines completed. The integrated accomplishment, a decision that keeps the recommendation distinct from the authorisation, came after the owner corrected the bundling |

**Failure categories.**

- **Host execution limitation.** The Agent tool gave the receivers repository read: the consumer's first attempt ran repository-wide searches. Nothing in the record restricts it. Isolation depended on instruction, and failed in both placeholder dispatches.
- **Access and isolation.** The searches in both failed attempts reached the experiment folder. The first consumer attempt read the owner's answer, so the decision was visible to a downstream test.
- **Missing prerequisite.** The brief was absent from both failed prompts. The consumer's own access log recorded that the full brief was not durably persisted anywhere at that time.
- **Authority boundary.** The moratorium is a recommendation. Section 11 presented it as needing no owner decision, and the owner corrected that.
- **Semantic misunderstanding.** None in a receiver. The consumer's ambiguity is a wording gap in its own checks #2 and #3.
- **Failure of intellectual composition.** The bundling. It originates in brief Sections 10 and 11 and was carried forward by the in-conversation synthesis, which had the whole brief in context. The field `uncertainty.source` was present and did not prevent it. The isolated rerun did not repeat it, but it read the same brief, so it shows reproduction, not independent discovery.
- **Evidence not checked.** All nine evidence excerpts in the brief's Section 8 carry `quote: "see file/lines"`. Those are placeholders. No receiver saw the evidence it cited, and no receiver opened the failing test or ran it.

**Where the consequential failure occurred.** At dispatch composition (twice), at persistence (once), in the brief's Section 11 wording and the synthesis that followed it, and in the first consumer's read of the owner's answer. The error that mattered for the decision was a wording error in the brief, which the owner caught. The placeholder failures were delivery failures at composition, not failures of the receivers' integration or of the artifact's format.

## 3. The determinant test

**The principle under test.** From the Pinnacle design, revision 3, section 7: "Each stage changes the **determinant**: what the Guardian must understand or do to produce the line. The number is pacing." The owner's stated form, as quoted in the candidate operation, is: repeated successful actions do not necessarily develop mastery; meaningful variation can change the relationship that determines an accomplishment. The exact source and its claim ceiling are in [A-candidate-operation.md](2026-12-05-determinant-handoff-exchange-evidence/A-candidate-operation.md).

**Predictions tested against the record.**

1. *Repeating a handoff unchanged does not fix it.* The interaction dispatch (1365) repeated the manual composition after the consumer dispatch (1265) had already failed the same way, and failed again. The owner's ledger declined a second same-shape replication: "do not manufacture a second same-shape replication ... merely to move the REVISE item to KEEP — diminishing information gain," and asked for a differently shaped test. The record supports the narrow reading that repeating the composer's step did not fix the placeholder failure. The receivers were fresh each time and accumulated nothing, so this concerns the composer's reliability, not the receivers' development.
2. *Varying the receiver's question changes what is tested.* The consumer and the interaction layer asked different questions. Both converged on the owner's split, and the consumer surfaced a wording gap in its own checks #2 and #3. The variation produced a scope verdict and a confirmation, not a new decision.
3. *Presence and the check cannot yet be separated.* The sample is four subagent handoffs, all manual pastes. Two dispatches with the artifact absent failed. Two with a brief in the prompt succeeded, but one of those briefs was abridged (1284) and the other's input is not retained (1375). Neither success shows that the receiver had the complete artifact. Only the interaction run (`07`) records a presence check before sending; the consumer run (`04`) records only its access log. That interaction run also had an explicit bar on repository search, so the sample cannot separate the check from the bar or from the framing.

**What the principle explains and what it does not.**

- It does not explain the failures. A placeholder is a presence failure: the artifact was absent from the receiver's point of use. No variation of a determinant is needed to describe that.
- Repeating the composition step unchanged reproduced the failure. That is what the principle would predict for a composer whose determinant did not change. But a missing artifact is explained without it.

**Verdict: narrowed.** The principle is rejected as a developmental explanation of this record. Reviewed write-back into a persisted specification is one plausible developmental lever, but it is not the universal mechanism of intellectual development and the record shows that it has not happened. A specification can preserve an improvement. Activity can also change through interpretation, criticism, invention, practice and altered enabling conditions, and the resumed reader's changed answer is a local revision, not durable independent learning. Varying one exercise's determinant does not establish development. The four distinctions that the correction requires are set out in [the second-pass synthesis](2026-12-05-warrant-preserving-extracts.md#3-reconciling-the-determinant-principle). The retained principle is a countercase check: a success signal must first show that its determinant is present. Its remaining use is test design: perturb a single brief field, such as `is_demonstrated_weakness`, and check whether the verdict moves as the rules predict. That tests artifact dependence, not development.

## 4. Ontology exercise (Skill System ontology v2)

The relations below are those the ontology and its composition chapter name. For each, the record gives an instance and says what the instance does and does not establish.

| Relation | Instance in the record | What it establishes |
| --- | --- | --- |
| Coordination | Orchestrator to consumer: the proposal's scope | Changed the proposal's scope. Did not change the brief |
| Enabling (positive) | The brief's source-grounded finding: the test coupled to a mutable package | Made the CI red explicable, so the CI fix could be classed as evidence-resolved |
| Enabling (negative) | Repository access in both failed attempts | Contamination, not enablement |
| Corrective | The owner's correction of the bundling; the consumer's note on its checks #2 and #3 | The owner corrected the synthesis. The consumer's note is a candidate correction to its own text, not yet written back |
| Generative | The brief's `owner_intent` uncertainty about the track ranking | Generated the owner's three-way question, which the brief itself could not answer |
| Recursive | None | The owner's answer did not return to the diagnostician, and no verdict changed the brief |
| Complementary | Verdict plus question, and the owner's conditions (S3 kept, EXP-0001 time-boxed and minimal) | The owner's answer added a condition neither reader held. Emergence is not established |
| Transformative | None recorded | The owner ruled out another feature-construction round from the findings |
| Emergent joint capability | No controlled comparison of one fresh agent against the composition | Not established |

**Exchange types, checked against the record.**

- *A distinction that changes a receiver's problem representation.* The owner's distinction between recommendation and authorisation. The isolated receiver reproduced it from the brief; the in-conversation synthesis lacked it at first. This is the most consequential relation in the record.
- *A counterexample that defeats a design assumption.* The bundling defeats the assumption that `uncertainty.source` keeps a recommendation from being read as decided. The consumer's scope ambiguity defeats the assumption that checks #2 and #3 are self-sufficient.
- *A source-grounded relationship that enables a previously unavailable inquiry.* The test's coupling to the mutable EXP-0002 package, traced to its line range.
- *A prospective arrangement the receiver transforms into construction.* None. The CI fix and the moratorium were not built, and the owner ruled out another construction round.
- *Complementary contributions.* The verdict and the question, with the owner's conditions. The synthesis is stronger than either alone, but the record cannot show by how much.

**Which relations matter in this endeavour.** The distinction between recommendation and authorisation, and the source-grounded test coupling. Construction did not follow because the owner ruled it out.

**Existing guidance already carries these.** I checked the ontology's own table. SKD-09 asks what distinguishes intellectual from practical integration, and answers that transfer of a file or tool result alone may leave the receiving intellectual object unchanged. SKD-10 answers that actual contribution alters the receiving question, operands or judgment, while serial invocation and structural compatibility alone do not. SKD-05 answers that a repeated answer can be copied, while a receiver who reconstructs the relation and handles a countercase demonstrates a different level of use. SKD-18 says to preserve attributed prior meanings and decisive cases, and to revise only the distinction that fails or develops. The record is consistent with SKD-09 and SKD-10: the paraphrase file transferred a pointer, not the brief. Dispatch 1284 adds a case that SKD-09 covers only partly: it transferred an abridged brief, labelled as the full one. A file that transfers less than its label claims can still alter a receiver's question, but it cannot be relied on as the artifact. The composition chapter's *reciprocal development* row covers the write-back loop. No new ontology or Skill is warranted.

## 5. Arrangements A to E

| Arrangement | What it contributed in the record | Requirements | Limits and cost | Verdict |
| --- | --- | --- | --- | --- |
| A. Conventional artifact transfer | Verdicts, and the split | Verbatim content, durable on disk, presence checked | Two failed dispatches, one contaminated read of the owner's answer, one artifact rewrite | Works when the content is present and faithful. Not sufficient alone |
| B. Transfer of the discovery and its applicability conditions | The discovery transferred: the CI test's coupling, and the overinvestment pattern | The applicability condition stated correctly | Section 11 stated the applicability wrongly, bundling the moratorium into "no owner decision". The owner's answer supplied the correct condition | The discovery was the productive transfer. Its applicability was transferred incorrectly and corrected only by the owner |
| C. Question-centred collaboration | One neutral three-way question turned the uncertainty into the owner's decision | Neutral wording | Requires an owner | Productive. This is where the decision was made |
| D. Reciprocal composition | None between the originating analysis and the downstream runs. The owner's answer did not return to the diagnostician, and no verdict changed the brief. Within the exchange, one reader revised its own answer after a critique arrived as a file (see section 6) | A return path from receiver to originator | Not exercised in the record | Untested at the originating level. The bounded exchange shows a revision by one reader, not an independent second reader |
| E. Direct agent | The diagnostician's own investigation was direct: about 708 seconds and 57 tool calls, per the usage report in the local transcript. The composition steps added independence and checks; the split was the owner's | A clear separation rule | No controlled comparison of the composition against one agent | For this decision a capable direct agent could likely produce the same brief. The subagent steps measured independence without demonstrating added value. Not established either way |

## 6. The exchange

**Design.** Three fresh readers, and one resumed revision of the round-1 reader, worked from the same question ([Q-question.md](2026-12-05-determinant-handoff-exchange-evidence/Q-question.md)) and the same record file. The control worked from the record alone. A round-1 reader and an adversarial reader also received candidate operation A ([A-candidate-operation.md](2026-12-05-determinant-handoff-exchange-evidence/A-candidate-operation.md)). The round-1 reader was then resumed once and given the adversarial critique and the errata as files, so its revision came from the written critique, not from a pasted summary.

**Handoff record.** Each reader's access log lists only the files its prompt named: control (Q and B), round 1 (Q, A and B), adversarial (Q, A and B), round 2 (the critique and the errata). The exchange prompts themselves are not retained in the folder, so whether they contained placeholder text is not shown. That is a limit of this exchange.

**Results.**

| Reader | What it produced | How it used A, if at all |
| --- | --- | --- |
| Control (record only) | Located the chronology and the Section 10/11 contradiction. Recommended three changes: persist the artifact before dispatch, scan the prompt for placeholders before sending, and add a receiver-side rule to stop on a missing input. Flagged that the corrected runs were framed around the question they tested | Not applicable |
| Round-1 reader (record and A) | Found that the bundling originates upstream in Section 11. Found that the first consumer read the owner's answer. Recommended a literal check run before sending: paste the full text, scan for placeholder markers, confirm the artifact's first heading, log the result. Set aside a receiver-side rule for now | Adopted A's countercase test. Narrowed A's determinant to a single-field perturbation. Rejected A's learning framing, because fresh receivers accumulate nothing. Rejected A's timings as evidence, because they are an unrun prediction |
| Adversarial reader (record and A) | Offered a counterexample: repetition with review and write-back develops a receiver, and A omits that loop. Argued that A's stages escalate one parameter (timing), not variation in kind. Argued that A explains none of the record's failures. Proposed a four-arm design on held-out shapes | Tested A against the record and argued against it. Its critique is what the round-1 reader answered in round 2 |
| Round-2 revision (the round-1 reader, resumed) | Accepted that write-back, not repetition alone, changes a receiver's rules; that A escalates one parameter; that A explains none of the failures; and that the failure classification is sound. Rejected the critic's claim that the bundling appeared only in the in-conversation run, because Sections 10 and 11 of the brief carry it. Withdrew its own claim that variation "cannot develop a receiver", as too absolute | Narrowed its determinant claim to a test design. Kept only the countercase check and the single-field perturbation test |

**What the exchange produced.**

- A narrowed determinant claim. The round-1 reader had narrowed A's claim that variation develops capability to "variation changes what a test discriminates". The critique and round 2 narrowed it further, to write-back as one lever among several. The second pass (section 11) recovers the stronger, multi-channel account from the ontology.
- Two corrections to the record's framing, adopted in round 2: the chronology (the owner's answer preceded the first consumer attempt, which read it), and the origin of the bundling, which lies in brief Sections 10 and 11 as well as in the in-conversation synthesis, not in the interaction layer alone.
- A practical recommendation. The control, which lacked A, reached the same practical change: persist the artifact, scan for placeholders before sending, and add a receiver-side stop rule for a missing input. The round-1 reader reached the same change as a literal check, with the receiver-side rule set aside for now.
- A candidate receiver-side rule: "if the brief is absent, report MISSING_INPUT and stop." It is untested, and the record shows no instruction for a missing brief. It is a live candidate, not a recommendation.

**What the exchange does not show.**

- Emergent joint capability. The composed result (A plus the record) is narrower and more accurate on the determinant. It does not demonstrably outperform the control's recommendation.
- Independence. Round 1 and the round-2 revision are the same reader, so the revision is a change in one agent's object, not a second opinion.
- Generality. It is one exchange, one record, and one question, with one reader per arm.
- Robustness. The round-1 reader worked from a record file whose framing was wrong until the errata arrived in round 2.

## 7. Reconciliation

**What transferred.**

- The Pinnacle operation transferred only as a test-design check: a success signal must show its determinant is present. It does not explain delivery failure, and it does not describe development.
- Already in existing guidance: SKD-05, SKD-09, SKD-10 and SKD-18; the composition table's generative and recursive rows; the reciprocal-development row; ledger round 3b's rule against same-shape replication. These are retained. No new Skill is warranted.
- The domain adaptation. In the Pinnacle the determinant is a timing and route variable. In the handoff it is the artifact's presence at the point of use, with bounded access.
- The accomplishment: the owner's decision in the record. The CI-coupling defect is classed as evidence-resolved and is not yet implemented. The moratorium is held as an evidence-supported recommendation for owner decision, not an authorised decision. The distinction between recommendation and authorisation is the owner's. The isolated reader reproduced the split from an abridged brief, not the complete one, so the reproduction is weaker evidence than this sentence first claimed.

**Remaining counterevidence.**

- The sample is small: four subagent handoffs, all manual pastes.
- The placeholder recurred after the first failure was recorded, so a recorded lesson did not prevent a repeat.
- The host gives subagents repository read. Isolation depends on instruction, and failed in both placeholder dispatches.
- The brief's Section 11 wording bundled the moratorium. That is an error in the artifact, not only in the handoff.
- Nine placeholder quotes sit in the brief's evidence section. The CI state it reports is dated 2026-08-09.
- No run compared a receiver against a direct single-agent run under the same conditions.

## 8. Construction decision

No product construction is warranted.

- The runtime already gives its inputs durable resolved paths (`scripts/workflow-runtime.py`, `_resolve_step_inputs`, `expected_output_path`). The failure sat in an ad hoc Agent dispatch outside that runtime. Repairing the dispatch path is a host or harness matter, outside Sensemaking's responsibility.
- The smallest change is a literal check by the orchestrator, not a product mechanism: before sending, search the composed prompt for placeholder markers, confirm the artifact's opening heading, and log the result. It is recorded here and is not a harness.
- A presence checker or placeholder detector would be a new mechanism. The owner's ledger (round 3b) recorded the same failure at n=2 and instructed "record this, do not build a harness for it now" unless it keeps blocking experiments. This exchange did not produce a placeholder failure, but it was not a composition test, so it does not change that instruction.
- The vNext prototype stays paused under the owner's standing instruction. Its brief carries the Section 11 bundling and nine placeholder quotes. Before any owner decision relies on such a brief, its evidence must be checked against the source.

## 9. What becomes possible

- **The write-back loop.** The consumer's unresolved ambiguity in checks #2 and #3, and the Section 11 bundling, are reviewed gaps. Written back into the skill text, they would change future receivers' behaviour without changing the handoff. The record shows no write-back has happened, so this is one plausible lever it leaves unexercised, not the lever. It is an owner decision, not a construction now.
- **A four-arm test on held-out shapes.** Same shape or varied shape, each with or without a reviewed write-back, would separate repetition from variation and write-back from both. It is a candidate for the owner if the vNext work resumes with a differently shaped decision.
- **The receiver-side rule.** "If the brief is absent, report MISSING_INPUT and stop" can be tested cheaply by withholding the brief from a dispatch. It is not yet part of the recommended change.
- **The reciprocal arm.** Its real test needs a return path from a downstream receiver to the originating analysis. The owner's answer never returned to the diagnostician, so that path is absent from the record.
- **The runtime's path contract.** It could be exercised end to end in prompt-chain mode on a real path, to confirm the presence check. Not done here: `main` has no real executor, and Gate A governs execution.

## 10. Verification

Documentation-only change under the construction policy. No unit or pytest run was added or run locally (NOT_RUN). Source and diff inspection: each quotation was checked against the retained evidence files, the vNext branch (`git show origin/prototype/repo-sensemaker-vnext:...`), the ontology table in `docs/semantic-architecture/skill-system-ontology-v2.md`, or the Pinnacle source. The 708-second figure is from the usage report in the local transcript extract, which is not retained in this folder. The readers' outputs are retained verbatim. The control and round-1 outputs each end with a note marked as the orchestrator's annotation.

## 11. Second pass (2026-12-05)

A later pass, under the owner's continuation instruction, did four things. It corrected this record's representation claims: dispatch 1284 was an abridged brief labelled verbatim, and dispatch 1375's input is not retained ([fidelity correction](2026-12-05-determinant-handoff-exchange-evidence/dispatch-1284-fidelity-correction.md)). It added the guidance the owner authorised: a declared-inputs subsection (section 9.2) in `practical-agent-architecture-v0.md`, a split-before-action rule in `evidence-and-closure-v1.md` section 4, and a blocking-scope sentence in section 3. It ran a reciprocal exchange between two fresh subagents, one conceptual and one designing, and retained both outputs. And it wrote the synthesis in [warrant-preserving-extracts.md](2026-12-05-warrant-preserving-extracts.md). Its section 3 reconciles the determinant principle with the four distinctions the owner asked for. It does not conclude that write-back is the universal mechanism of development, and it does not rehabilitate the rejected determinant hypothesis.

The vNext pause, the no-construction decision, and the rejection of the determinant explanation all stand. The withheld-brief experiment remains deferred, and the nine placeholder quotations in source `01` remain unchecked and are not relied on.
