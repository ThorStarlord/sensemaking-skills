# Auteur | Let the writer change what the ending means

**Recommendation.** Keep the human trial on the repaired native route first. As the writer continues a compact Book, invite them to name a moment they want the reader to understand differently by the end. Help them try genuinely different versions of that experience, read the consequences in context and keep only the work they choose. Follow the choice into the next writing session, the exported Book and the opening of Book 2. The risk is that analysis will interrupt the act of writing. Start with a single invitation at a natural rereading point and let the writer pass.

**Basis.** Read-only proposal at auteur 9c09930. In docs/forward the active definition stage:cf785b01d4830eea3b9ae8c0 informs design stage:fad1131b6e63bd0127b55733 and adequacy devstate:a9efdbbd35f150ff014d846e. Architecture stage:dc011d955c32f5c24e869d7f and alignment devstate:304715e7b56966820a526f1c inform roadmap stage:08896fa82b0ba2a5155c97a8. The proposals below extend the horizon and leave these decisions intact. No product edits, new typed records, independent review, human trial or release qualification are claimed.

## 1. What the writer owns

MISSION.md gives creators the final word on feel, voice, taste and whether a story works. The product should help a beginner discover what they want through reading versions of their own material. An experienced writer should be able to begin with a difficult formal intention, inspect sources, interrupt the agent and return after extensive manual editing. Both must be able to refuse the system's preferred reading without repeatedly defending the decision.

The route has moved since STATUS.md. In experiments/t4-step1-native-route-20261220/README.md one agent played writer and operator through three Chapters and returned at Chapter 4. Some long responses went directly to the submission endpoints. Merge #869 addressed optional Scene Realization, visible defaults and Book length, project-safe opening and early validation. Recheck these on the actual candidate. The next uncertainty concerns a human using the route and the owner's reading of the three Chapters. The earlier Book 7 continuation and the decision to preserve a motif divergence supply examples of limited scope. They do not establish sustained artistic value.

## 2. What kind of partner

A continuity editor can find impossible knowledge and lost promises, yet can also flatten deliberate uncertainty. A prolific co-writer can supply striking scenes, yet each one can make the Book harder to finish. A third possibility is a partner skilled at rereading. It sees how an earlier sentence acquires a different force after a later choice and can propose a stronger future for the work. Prefer the third, using the first two as supporting capabilities. If people cannot reach a readable draft, invest first in the writing route. If writers already know the exact change, let them edit directly.

The valuable result is a writer who can attempt a more ambitious transformation without surrendering the manuscript or losing an earlier success. Measure the ambition by what changes for the reader and what the writer chooses to preserve.

## 3. A rehearsal of the experience

Consider an invented six-Chapter story. At a railway station a daughter mends her mother's coat pocket. In Chapter 3 a ticket is missing. In Chapter 6 the mother stays behind. The writer says the ending feels dutiful. The agent reads the three passages together and offers two interpretations. The mother may have chosen to stay, or the daughter may have quietly made departure impossible. The writer corrects both. The mother knew what her daughter did and protected her from having to confess.

A useful partner now changes its proposal. Show three readings in ordinary prose, beginning with the existing text.

- **Give the reader a head start.** In Chapter 1 the mother steadies the needle while the daughter stitches through the lining. Let the reader notice what the daughter thinks she has concealed. Chapter 3 becomes a scene of waiting for an accusation. The price is the lost shock of discovery.
- **Let the ending revise the beginning.** Preserve Chapter 1. In Chapter 3 the mother asks for scissors and accepts a comb instead. In the last scene she cuts the pocket open after the train leaves. The daughter never sees it. This protects surprise but risks making the gesture feel contrived.
- **Keep the uncertainty.** Cut the explanation at the end and retain a single line about the daughter's careful work. This preserves intimacy and allows competing readings. The mother's agency may remain too faint.

Recommend the second if delayed recognition matters most. Show the actual changed passages surrounded by unchanged paragraphs. Let the writer keep the scissors, reject the comb and write a quieter ending. The next reading should test whether the action remains legible without the discarded setup. It should also check a possible loss elsewhere, such as an unrelated station scene that now feels overburdened with clues. Leave unrelated material alone. A decision to restore the original ending is a successful exercise of control.

**Adequacy.** A returning writer can read uninterrupted, recover why a line was retained and change their mind. A fresh reader can describe when suspicion arose and what the final gesture changed without being told the intended answer. Disagreement may be the desired effect. Ask the writer which differences matter. An agent's interpretation is a hypothesis throughout.

## 4. How to support that experience safely

Preserve the separation between exploratory Studio work and the structured Project. Use the existing selected source manifest when carrying Studio material forward. For an established Book, start from the exact working or accepted texts the author selected. Show discrepancies before asking the writer to compare versions. Never let an abandoned experiment silently become the source of a new Chapter.

The creative agent should make a small, inspectable proposal linking quoted moments to an interpretation, a predicted later consequence and a possible loss. Keep three kinds of relationship distinct. A manuscript dependency can establish that an input changed. A reader inference can be disputed. An author commitment can be revised only by the author. Mechanical staleness must not turn every distant echo into a required rewrite.

Use src/auteur/expression/book_reconciliation.py for existing manuscript inspection, routing and Book-owned proposals where supported. Route Chapter text and upstream Structure or Identity changes to their existing owners. Keep comparison persistence in book_recomposition_artifacts.py and acceptance storage in book_acceptance.py. Preserve the facade's freshness and eligibility responsibilities. The existing storage split does not establish an atomic multi-Chapter editing operation.

For the first rehearsal, use a disposable working copy and compare the recomposed reading before any canonical action. For a durable implementation, bind each choice to source versions, recheck after manual edits, identify conflicts individually and recompute dependent previews. If one Chapter was accepted before interruption, show that precise state on return. Never advertise an all-or-nothing choice across owners without demonstrated recovery. Preserve earlier accepted revisions. A change to StoryIdentity always requires a separate explicit preview, rationale and atomic action. Keep the active host agent usable without a second provider.

## 5. Development sequence

### Horizon 1 | Make the return worth taking

**First observation.** Ask the owner to read the trial Chapters and identify where they wanted to continue or leave. Separately observe a human writer using their own material on the fixed native route. Include real response entry, a skipped optional step, correction of a rejected response, a restart and resumption. Record assistance and any off-route workaround. Stop the observation before suggesting the pocket example or any preferred diagnosis.

**First construction.** If the writer loses the thread at Chapter entry, bring the relevant earlier passage and the unresolved decision into the existing Chapter-N route. If review is missed, trial an optional host-agent critic immediately before keeping a draft. Ask it for the strongest passage worth protecting and one consequential concern grounded in the manuscript. Compare with the writer reading unaided. Remove a prompt that interrupts writing without changing a useful decision. If the prose itself fails to invite continuation, return to the story engine or chosen voice before expanding revision machinery.

**Exit.** A writer can resume the intended Project, identify what they kept and continue in their own words. Distinguish successful navigation from the owner wanting the Book to continue. Keep the previously deferred direction C deferred until the evidence warrants reopening it.

### Horizon 2 | Complete one consequential revision in a compact Book

Converge Chapter entry on the existing Chapter-N owner as the writer builds six to eight Chapters. At a natural rereading point start with a writer-selected difficulty. Include an early setup, an intervening scene and a late consequence. Compare direct editing plus a strong editorial note against a rehearsal with alternative readings under equivalent source access and time. Use comparable problems or different readers to limit contamination from already knowing the ending.

Have the writer reject one intervention, combine others if useful and return after an unrelated manual edit. Recompose from current sources, read the entire work and export the chosen version. Check the actual export for retained wording, omitted experiments and correct order. Ask what the writer would now attempt that previously seemed too expensive. If the only benefit was assembling passages, keep that light reading aid. If alternatives mattered but were hard to integrate, improve selective application before adding more generation.

### Horizon 3 | Learn to work at different artistic scales

Try a second Book with a different formal problem. Shift viewpoint so the reader knows less than the protagonist, compress a slow middle without losing a friendship, or move a revelation early enough to transform mystery into suspense. Include a work where apparent contradictions are intentional. Have the agent predict the cost to rhythm, character or reader trust before proposing changes. Collect unprompted readings before sharing predictions. Let the writer distinguish productive uncertainty from accidental confusion.

Develop a reciprocal practice. A surprising sentence in a draft may justify revisiting the Outline. An ending may demand that the opening promise less. An accepted plan can guide work without suppressing a discovery. Support looking backward from an ending and forward from an opening. When the two readings conflict, show the smallest pair of passages where the choice becomes visible. Advance only if writers retain a meaningful change after a later reread without losing valued voice or needing extensive recovery.

### Horizon 4 | Carry artistic decisions across a series

Start Book 2 from the finished compact Book. Separate a fact already established, a promise still open, a motif the author may reuse and a discarded possibility. Offer one continuation that honors the expected payoff and another that changes how Book 1 is remembered while respecting its text. Test a deliberate refusal to repeat a successful device. If a new idea requires revising Book 1, surface that as a distinct author decision with consequences for existing exports. Leave published material untouched.

Extend to longer manuscripts only after observing where readers and writers actually lose context. Use selected passages for focused work and a complete reading for claims about the whole. Show gaps in coverage. Protect rare counterexamples against overconfident summaries. Support new agents and interrupted sessions without reducing an author's style to a permanent rule.

### Completion | A sustainable artistic practice

Seek repeated writer-led Books, including one abandoned proposal, one successful structural transformation, one author correction of an agent's interpretation and one later return that changes earlier plans. Compare with ordinary manuscript editing and a capable host agent. Record time away from writing, recovery effort, retained revisions, independent reader responses and writer judgments separately. Successful export and deterministic tests establish technical behavior. Human readings establish only the effects observed for those works. Qualify a frozen release candidate independently, including failure recovery, compatibility and backend neutrality.

**Decision to revisit.** If writers consistently value uninterrupted reading over alternative drafts, make the reading experience primary. If they want the agent to surprise them but repeatedly reject its diagnosis, start from a bold passage and infer its implications together. If a writer keeps a change because it makes an entirely different ending possible, follow that ending through the Book. That is the strongest reason to invest further.
