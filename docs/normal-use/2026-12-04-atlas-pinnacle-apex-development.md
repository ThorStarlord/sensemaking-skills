# Atlas Midgard: the Pinnacle, revised after adversarial review (2026-12-04)

**For:** the Atlas Midgard product-development agent and owner. **Not** an accepted product decision.

**Claim ceiling.** Read-only analysis of Atlas Midgard canonical `main` at `6aa20c8e` (local repository `H:/GithubRepositories/atlas-midgard`). Citations are paths at that commit. **SOURCE** = quoted or directly cited canon. **INFERRED** = my reasoning from cited canon. **PROPOSED** = my invention. Atlas Midgard was not modified. No balance, playtest, Godot runtime or player evidence was obtained. This revision applies the adversarial review; section 11 records each finding and its disposition.

## 1. The problem, and why it is this one

The mission's central question, what equipment can create beyond combat power, is already settled at principle level. The canon treats a mature build as a legitimate achievement and rejects endless vertical growth as the only form of progression (`docs/decisions/veteran-progression-and-equipment-loops.md`, section 1). Restating that would add nothing.

The open question is the **Pinnacle**, the apex of a veteran's Atlas journey. It qualifies on four counts:

1. Atlas says a Pinnacle must have "access authority, retry semantics, relationship to Corruptions, and reward authority ... chosen explicitly" (`docs/systems/endgame-atlas.md:176`). Post-Package-28 Option D says to "implement one Pinnacle encounter only after its access/reward authority is explicitly chosen" (`docs/decisions/post-package-28-endgame-atlas-depth.md`, Option D). The post-Package-24 direction asks whether Pinnacle progression is account/history, per-Saga or another layer (`docs/decisions/post-package-24-major-product-direction.md`, around line 109).
2. It answers what stays worth pursuing after a mature build, the veteran question the canon leaves open.
3. Its design decides whether aspiration becomes exclusion. The canon names this as the "potential exclusion loop" (`veteran-progression-and-equipment-loops.md`, section 5).
4. It is product design, not infrastructure or assurance.

**A gate before any design.** The canon's extension rule is "Generalize only under retained content pressure" (`endgame-atlas.md:213`). The two-Corruption decision lists "Pinnacle progression" among things two examples do not justify (`docs/decisions/endgame-atlas-two-corruption-generalization.md`, around lines 53-59). I found no retained-pressure record for a Pinnacle in the canon. So the first owner question is whether a Pinnacle is warranted now, before which design is preferable. (INFERRED)

**Beneficiary:** the Atlas product-development agent and the owner choosing the next Atlas increment.

## 2. Source-established state

**Identity.** The player is "not primarily a chosen hero destined to kill an ultimate dark lord" (`docs/vision/product-thesis.md:33`). The guiding phrase is "Hardcore depth without the hardcore stress" (`docs/vision/product-thesis.md:11`). The pillar is "Attachment without FOMO" (`docs/vision/design-pillars.md:40`).

**Endgame Atlas foundation** (`docs/systems/endgame-atlas.md`):
- Purpose: a veteran returns to a familiar place under transformed rules, and Atlas must not create "a second durable progression authority" (`:9`).
- Two Corruptions, each bound to one source Saga and scene (`:46`): Rift Echo (Ruined Causeway) and Echo Chorus (Silent Archive). Each grants one first-clear History and one build-expression entitlement (`:80-93`). Replay does not repeatedly mint them (`:99`).
- Authored modifier choice before entry. Interlocked Trial is one bounded mastery step on Rift Echo, with no health or damage multiplier (`:160-166`).
- Eligibility: a recognized Corruption, canonical source-Saga History, a Connected and unbreached source Hearth, and presence in the source scene (`:33`).
- Session authority: the session owns only "transient challenge selection" and "is not serialized into PlayerProfile" (`:37-39`). Chronos and Atlas are isolated, and "ordinary Saga travel is unavailable while Atlas is active" (`:25-29`).
- Not yet canonical: random modifier acquisition, modifier rarity or tiers, rotating schedules, multi-modifier loadouts, modifier unlock progression, reward multipliers by modifier count (`:148-156`).
- Non-goals: a "generic greater-rift structure", an "automatic third-Corruption requirement", and "final Pinnacle progression" (`:225-227`).
- Failure: no consumable entry currency, destructive reset or permanent loss on ordinary failure (`:115`). The principle is that "challenge failure can end or restart the active attempt without deleting the veteran biography that qualified the hero to enter". Open: whether failure returns to ordinary context or restarts, whether partial progress persists, and whether a Pinnacle has separate attempt rules. These "must be decided before implementing a loss economy" (`docs/systems/failure-recovery-and-difficulty.md`, lines 139-150).

**Hearth and persistence.** Hearth state derives from continuity domains (Shelter, Route, Supply, Defense, Memory; `docs/systems/persistent-progression.md`). Five domains equal Connected. A breach overrides the stage until recovery (`docs/architecture/persistent-progression-stack.md:460-472`). Memory is one of those domains, and Memory is also granted as a reward: Choir gives "+2 Memory" (`:556`) and Riftbound Castellan "+3" (`:425`). `restore_hearth_domain` is a ProgressionService command (`:43`). Atlas "does not re-award ... original Hearth restoration" (`endgame-atlas.md:17`). Atlas reuses HistoryRecord, permanent unlocks, PersistentItem crafted focus and transactional ProgressionService (`endgame-atlas.md:109`).

**Focus names: unresolved in canon.** Atlas names Resonant Focus and Lucid Focus as rewards (`endgame-atlas.md:81-93`). Package 26 records "Added **Resonant Focus** for the Evergreen Core" (`docs/implementation/package-26-endgame-atlas-first-corruption.md:62`), and the Atlas overview calls Packages 26-33 "implemented" (`endgame-atlas.md:3`). Other sources disagree. The Package 25 runtime baseline names Edge, Bastion and Cadence crafted focuses (`docs/decisions/character-anchored-transformative-itemization-resolution.md`, line 17). The older Resonant and Lucid references are "not proof of present runtime support" (same document, line 23). `docs/systems/loot-crafting-and-economy.md:47` says they are "not established as working in the present catalog/service by this document." Within canon this is **unresolved**, not settled either way. It gates only a reward that names a focus.

**Saga precedent (per-Saga layer).** The Feast Without End Saga has "Herald of Never Enough — pinnacle Hunger synthesis" (`docs/implementation/package-17-feast-without-end.md:139`). The Herald is reached in the encounter flow (`:205`) and grants "milestone.hunger.herald +3 Memory" (`:223`). Its identity is "beautiful, immense insufficiency despite abundance" (`docs/world/saga-feast-without-end.md:259-263`). "a Pinnacle manifestation" is a step in the reusable Saga template (`docs/systems/seasons-and-chronos.md:118`).

**Concepts.** A manifestation is "a localized expression powerful enough to act as a Pinnacle threat" (`docs/world/cosmology.md:74`). A Concept is "never fully reduced to a normal character" (`:75`) and "should usually be encountered indirectly" (`:79`). A pinnacle manifestation "should not simply look 'more evil' than ordinary enemies" (`docs/vision/aesthetic-identity.md:304`).

**Other constraints.**
- Solo versions "must remain fair" (`docs/systems/core-systems.md:240`).
- Authored gates receive the requested canonical pack ID, not the transformed one (`endgame-atlas-two-corruption-generalization.md`, lines 36-49).
- Access may not "depend exclusively on heroic accomplishments, exceptional gear or exhaustive companion interactions" (`docs/decisions/belonging-homecoming-and-continuity-after-absence.md:24`).
- Readiness gates are allowed: "knowledge, ordinary preparation, coherent builds, preceding accomplishments". Circular equipment dependency is not (`veteran-progression-and-equipment-loops.md`, section 5). Credibility of ordinary builds holds "where consistent with the challenge's declared purpose" (same section).
- Reward is "veteran biography + deterministic build expression, not repeat-farmed vertical power" (`endgame-atlas.md:97`). Reward authority "does not scale with the difficulty step" (`docs/systems/failure-recovery-and-difficulty.md:237`). The bounded step carries "no extra durable reward" (`docs/decisions/endgame-atlas-bounded-difficulty.md:29`).
- Generalization: "difficulty for Echo Chorus" and "Pinnacle access rules" are excluded. "A second retained escalation example would be required" (`endgame-atlas-bounded-difficulty.md:75-78`).
- "no endless tier ladder" (`endgame-atlas-bounded-difficulty.md:32`); "not a universal tier ladder" (`endgame-atlas.md:174`); "a third Corruption merely for content breadth" and "a generic difficulty tier system" are refused (`docs/decisions/endgame-atlas-authored-modifier-selection.md:19-20`).
- Difficulty "primarily gated by rare equipment or high APM" is a named failure (`veteran-progression-and-equipment-loops.md`, section 3). A rare clear that "is required to clear the content that grants the next mandatory rare equipment" is to be avoided (`docs/decisions/aspirational-itemization-and-player-time.md:77`).
- Atlas "protects familiar geography as a stable mastery surface" (`endgame-atlas.md:69`).

## 3. The decisions a Pinnacle must make

| Authority | Question the canon leaves open | Constraints already in canon |
| --- | --- | --- |
| **Access** | Which prerequisites: Histories, a Connected Hearth, a companion arc, a build, or none | No consumable fee; no circular equipment dependency; readiness gates allowed; not exclusively by exhaustive companion interaction; solo fair |
| **Attempt and retry** | Return to ordinary context or restart; partial progress within an attempt; separate Pinnacle attempt rules | Failure must not delete the qualifying biography; no loss economy before these are decided |
| **Relation to Corruptions** | Sequenced, stacked, separate, or another arrangement | Multi-modifier loadouts not canonical; "generic greater-rift structure" is a non-goal; no third Corruption for breadth |
| **Reward authority** | What is granted; whether any new durable record is needed | First clear idempotent; no repeat-farmed vertical power; reward does not scale with the difficulty step |
| *Layer placement* | Account/history, per-Saga, or another layer | Chronos is historical reactivation and stays separate; per-Saga precedent exists (Herald) |
| *Identity* | What the apex is about | Concepts indirect and never fully reduced; a manifestation is a threat but not "more evil" |

## 4. Five arrangements, corrected

Each arrangement is PROPOSED. Each states the canon it triggers. Three are set aside on named source conflicts (A, D, E); two are carried to the evaluation (B, C).

### A. Convergence: stacking the two Concepts

- **Access:** both first-clear Histories (`history.atlas.ruined_causeway.rift_echo`, `history.atlas.silent_archive.echo_chorus`).
- **Corruption relation:** stacked. Needs multi-modifier loadouts, which are not canonical (`endgame-atlas.md:153`).
- **Reward:** one new Convergence History.
- **Source conflicts:** "generic greater-rift structure" is a non-goal (`endgame-atlas.md:225`). A combined identity with its own History is close to the "third Corruption merely for content breadth" the canon refuses. A Corruption binds one source scene (`endgame-atlas.md:46`), so Echo Chorus pressure in the Causeway courtyard, the worked situation I first wrote, is cross-scene and not permitted.
- **Countercase:** a combinatorial catalogue and a location rule.
- **Status:** not recommended now.

### B. Continuity: the Settlement Trial (owner option, gated)

**Core claim.** A settlement stays continuous under two Concepts' rules across two stages.

- **Access:** a Connected, unbreached Hearth in each source Saga (`hearth.causeway_camp` and `hearth.skald_archive`, `persistent-progression-stack.md:544-545`), plus both source-Saga Histories. Eligibility today is per source Hearth and per source-Saga History (`endgame-atlas.md:33`), so a two-Saga Pinnacle needs an explicit rule.
- **Structure:** stage one Rift Echo, stage two Echo Chorus, each a separate Corruption in its own scene.
- **Stage tests:** one authored responsibility per stage. This is an overlay. The canon excludes "difficulty for Echo Chorus" from generalization (`endgame-atlas-bounded-difficulty.md:75-76`), so stage overlays are a gated generalization that needs an owner decision and a second retained escalation example. They are not "already allowed."
- **Retry:** stage restart. Between-stage state is session-only or durable. Each is a different authority change (see below).
- **Stakes:** only an in-run stake is compatible with the failure rules. A durable Hearth effect is a ProgressionService breach and must not delete qualifying biography (`failure-recovery-and-difficulty.md:141`). If the stake is in-run only, "Hearth continuity" is a frame, not a stake.
- **Reward:** one collective History (a layer decision, see section 3) plus a Memory expression. Memory is already one of the five domains Connected requires (`persistent-progression-stack.md:460-470`). A Memory expression is therefore either presentation of a restored domain, or a `restore_hearth_domain` call that re-awards restoration, which Atlas does not do (`endgame-atlas.md:17`).

**Authority changes required before it could be designed:**
1. Cross-scene eligibility: two source scenes, two Hearths, and an explicit rule.
2. Session-authority change: the session owns only "transient challenge selection" and "ordinary Saga travel is unavailable while Atlas is active" (`endgame-atlas.md:27-29, 37`). Two Saga scenes inside one Atlas session, with stage state carried between them, needs a rule the canon does not have.
3. Gated overlay generalization, with a second retained escalation example (`endgame-atlas-bounded-difficulty.md:78`).
4. Layer placement: a "collective Pinnacle History" silently chooses account/history.

**Countercase.** A sequence of two Saga scenes reads as replayed Saga progression, which Atlas exists to avoid (`endgame-atlas.md:9`). Stage overlays risk a second difficulty tier. The Memory reward risks re-awarding restoration. The Hearth framing can read as coercive maintenance, which the absence rule forbids (`belonging-homecoming-and-continuity-after-absence.md`, lines 30 and 56, per the adversarial review).

**Status:** an owner option behind four explicit authority changes. Not a default.

### C. Witness / Legibility: reading one Concept's rule in its place

**Core claim.** The apex is a committed reading of one Concept's rule in its own place. The test is the judgment, not execution speed.

- **Access:** the Echo Chorus first clear, a preceding accomplishment (`veteran-progression-and-equipment-loops.md`, section 5), plus the existing eligibility, including a Connected Silent Archive Hearth (`endgame-atlas.md:33`). No new access authority beyond that.
- **Modifier:** the Pinnacle run uses Split Resonance, because the judgment depends on the wing asymmetry (`endgame-atlas.md:90`). PROPOSED.
- **Attempt:** re-entry only, with no Hearth effect. Whether failure returns to ordinary context is an owner decision.
- **Corruption relation:** separate. One Corruption, one scene.
- **Reward:** one first-clear Pinnacle History (a new record ID), and no focus or Memory write. A new durable record needs the reward-authority decision (`endgame-atlas.md:176`).
- **Judgment (PROPOSED):** in the Silent Archive Scriptorium, two asymmetric wing signals are both visible. The player decides which marks the Concept's shift, and the run records that decision as History provenance.

**Two open points the owner must rule on:**
- Is the judgment a **responsibility** (a gated overlay, `endgame-atlas-bounded-difficulty.md:75`) or **presentation** (not gated)? If presentation, C is passive.
- "Reading the Concept whole" sits against "usually encountered indirectly" (`cosmology.md:79`) and "never fully reduced to a normal character" (`cosmology.md:75`). The defensible reading is of the rule's effect in the place, not a confrontation with the Concept. The canon does not settle this.

**Countercase.** A reading test can become a walkthrough. The canon counts meaningful difficulty as "expanded player mastery" (`aspirational-itemization-and-player-time.md:172`), so a reading counts only if it is a real judgment. Presentation for Echo Chorus is not in canon: the production slice covers Rift Echo only (`endgame-atlas.md:184-209`).

**Status:** the lowest-authority candidate. Recommended as the default for the owner decision package. Not designed.

### D. Retained-build gauntlet

**Core claim.** A mature build's identity meets a rule that anticipates its specialization, without raising numbers.

- **Access:** any legal developed build (a knowledge gate).
- **Corruption relation:** a second Interlocked-style overlay on one Corruption.
- **Reward:** a mastery History and an authored build expression.

**Source conflicts:**
- The reward is a durable reward for a difficulty step. This violates "reward authority does not scale with the difficulty step" (`failure-recovery-and-difficulty.md:237`) and the bounded step's "no extra durable reward" (`endgame-atlas-bounded-difficulty.md:29`). D is Interlocked Trial plus a History. Unless the owner waives both rules, D is out.
- A second overlay on the same Corruption is a generalization the canon has not authorised (B above).
- "No endless tier ladder" (`endgame-atlas-bounded-difficulty.md:32`).
- Ambiguity: "Warden" is a Core family (`character-anchored-transformative-itemization-resolution.md`, line 17). "Warden of Grace" is a proposed Guardian Vanguard exemplar (`docs/systems/transformative-buildcraft.md:45`). A worked example must name which.

**Worked situation (revised):** a Guardian Vanguard build, for example the proposed Warden of Grace, meets a Bombardier-heavy Rift Barrage pack (`endgame-atlas.md:79`). Its existing Job grammar must answer the pressure. PROPOSED.

**Status:** rejected unless the owner waives the reward rule and accepts a second overlay. Kept as a countercase for the difficulty decision.

### E. Companion culmination

**Core claim.** The apex is the moment a companion's arc and the Guardian's history meet in the Atlas place.

- **Access (as first drafted):** includes "the companion's relationship milestone". This conflicts with the belonging decision (`belonging-homecoming-and-continuity-after-absence.md:24`), and with the draft's own countercase.
- **Corrected form:** the companion milestone gates **recognition** (attribution, a memory), not access. An attributed participant is named only if present in the party.
- **Solo fairness:** a companion-gated access rule would also be unfair solo (`docs/systems/core-systems.md:240`). Recognition-only keeps it solo-fair.

**Status:** the access version is rejected. The recognition-only version is a later option.

## 5. Shared countercases

- **Villain climax:** the product thesis rejects a dark-lord fight (`product-thesis.md:33`). The cosmology calls a pinnacle manifestation "a Pinnacle threat" (`cosmology.md:74`). So "not a villain" is a thesis and aesthetic constraint, not a settled rule (INFERRED).
- **Gear-gated apex:** circular equipment dependency is forbidden (`endgame-atlas.md:103`). Difficulty "primarily gated by rare equipment" is a named failure (`veteran-progression-and-equipment-loops.md`, section 3).
- **Tier ladder:** "not a universal tier ladder" (`endgame-atlas.md:174`).
- **Time-limited apex:** "Attachment without FOMO" (`docs/vision/design-pillars.md:40`).

## 6. Evaluation

**Method.** The earlier draft claimed all five arrangements were tested against the nine-question design test and the four principles. No per-question results were recorded, so that claim is withdrawn. This revision sets A, D and E aside on named source conflicts (section 4), and applies the nine-question test to **B and C** only. The results are INFERRED from cited sources.

### 6.1 Nine-question design test (`endgame-atlas.md`, "Design test")

| # | Question | C Witness | B Settlement |
| --- | --- | --- | --- |
| 1 | Deepens mastery of a familiar place? | **Doubtful.** Only if the reading is a real judgment. | **Conditional.** Yes if stage tests are real responsibilities, but they are gated overlays. |
| 2 | Preserves the long-lived hero? | Yes. No durable loss. | Yes, if the stake is in-run only. |
| 3 | Avoids replaying ordinary Saga progression? | Yes. One revisit under transformed rules (`:9`, `:17`). | **Doubtful.** Two Saga scenes sequenced like a campaign. |
| 4 | Meaningful responsibility rather than generic inflation? | Conditional on row 1. | **At risk.** Stage tests are a second overlay on Echo Chorus, which the canon excludes for now. |
| 5 | Needs shared authority, or can stay authored content? | Authored content plus one new Pinnacle History. | **Fails.** Needs cross-scene eligibility, a session-authority change and generalized overlays. |
| 6 | Avoids a second gear treadmill? | Yes. | Yes. |
| 7 | Failure remains informative rather than punitive? | **Unclear.** A failed reading gives little feedback unless the design supplies it. | Conditional. A stage restart is informative only if the stage rule is legible. |
| 8 | Presentation preserves readable transformation? | **Unverified.** No Echo Chorus presentation slice in canon. Single scene is easier to read. | **Unverified and harder.** The same gap across two scenes. |
| 9 | Belongs in Atlas, not Chronos or ordinary Saga play? | Yes. | **Doubtful.** The two-Saga sequence reads as Saga progression. |

**Verdict (INFERRED).** C passes more rows and needs the fewest new authorities, but rows 1, 7 and 8 are unresolved. B fails row 5 and is doubtful on rows 3, 4 and 9.

### 6.2 Four itemization principles (`veteran-progression-and-equipment-loops.md`, section 4)

- **C:** no rare-equipment gate. Accessible sufficiency holds if the Echo Chorus first clear is an ordinary route. Meaningful mastery depends on row 1. Durable investment: one History, no power.
- **B:** sufficiency depends on overlay gating. Durable investment in the Hearth is unclear because the stake is in-run only. Mastery depends on row 1.

### 6.3 Independent identities (fresh-context generator)

A fresh subagent, given the same source constraints but not this draft's arrangements, produced five identities. Its report is at `scratchpad/atlas/pinnacle-independent-identities.md`. This is one sample, not a survey.

| Independent identity | Closest arrangement | What it adds or changes |
| --- | --- | --- |
| Legibility: a committed reading of a Concept's rule | C | Commitment through the existing contextual interact, with no new input |
| Keeping: a region sustained by many Hearths | B | Civic consequence record; needs a cross-scene predicate and a durable record |
| Standard: a finished build's voluntary limit | Not new | Standard vs Interlocked is already the bounded choice (`endgame-atlas.md:162-163`) |
| Quieting: the apex releases a place from its transformed rule | None | A permanent place-released state. Conflicts with the "stable mastery surface" (`endgame-atlas.md:69`) and the refusal of a second durable authority (`:9`). Fallback only |
| Convergence: one Identity under two Attunements | A | Crosses Corruptions; same authority cost as A |

Companion culmination (E) appears only in this draft.

## 7. Recommended path

0. **Owner ruling on warrant.** Decide whether a Pinnacle is warranted now. The extension rule (`endgame-atlas.md:213`) requires retained pressure, and I found no such record. If it is not warranted, the correct outcome is to defer and record that. No design proceeds.
1. **Owner decision package,** with C as the default candidate:
   - access: Echo Chorus first clear plus a Connected Silent Archive Hearth;
   - retry: re-entry, with no Hearth effect;
   - Corruption relation: separate, one Corruption;
   - reward: one first-clear Pinnacle History, with no focus and no Memory write;
   - layer: account/history, or per-Saga following the Herald precedent. Both have support; the owner chooses;
   - the judgment: a gated responsibility, or presentation.
2. **Focus drift gates only focus-naming rewards.** C grants a History, so the drift does not gate C. The earlier draft gated the Settlement default on it, though that default grants no focus.
3. **Paper walkthrough** of the chosen option against the nine-question test, with the owner's rulings substituted for the open points.
4. **Only after the decision:** one bounded implementation responsibility for one Pinnacle encounter. Executable checks can cover access gating, History idempotence, no Hearth or progression writes, and attribution. Attachment, fairness and perceived reward need player or field evidence, which the canon does not have.

**Fallback.** If the owner refuses a new Pinnacle History, C has no durable reward and is weak against the canon's reward philosophy (`endgame-atlas.md:97`). Defer in that case.

**Settlement (B)** is held for a later pass, after the four authority changes it needs.

## 8. What this changes

- The Pinnacle moves from an undefined future to a warrant question, four authorities plus a layer decision, and one default candidate (C).
- The Settlement Trial is an owner option behind named authority changes, not a default.
- The focus drift gates only focus-naming rewards.
- The largest gates are the extension rule (pressure) and the session-authority rule (for B).

## 9. Labels

| Claim | Label |
| --- | --- |
| Pinnacle gates and open questions | SOURCE (`endgame-atlas.md:176`; Option D; post-Package-24) |
| Extension rule; "Pinnacle progression" not generalized | SOURCE (`endgame-atlas.md:213`; two-Corruption decision) |
| Herald as per-Saga precedent | SOURCE (`package-17` lines 139, 205, 223; `saga-feast-without-end.md:259-263`) |
| Focus drift | SOURCE on both sides; **unresolved** |
| "Not a villain" as a rule | INFERRED from a threat-language source and an aesthetic source |
| Arrangements A-E and worked situations | PROPOSED |
| Nine-question and principle results | INFERRED |
| Default candidate C; trajectory | PROPOSED, for owner decision |

## 10. Limits

- Read-only against Atlas Midgard (`H:/GithubRepositories/atlas-midgard` at `6aa20c8e`). No file changed. The local feature-branch checkout was not used.
- Not accepted intent. No balance, playtest, Godot runtime or player evidence.
- I re-read most quoted canon directly. Line numbers marked "per the adversarial review" were not re-read by me.
- Echo Chorus presentation, readability and the feel of a reading judgment are not established.
- The independent identities come from one fresh subagent.

## 11. Adversarial review: disposition

| Finding | Disposition |
| --- | --- |
| B1 overlay "already allowed" | Corrected. Stage overlays are a gated generalization (`endgame-atlas-bounded-difficulty.md:75-78`). B is an owner option. |
| B2 two Saga scenes in one session | Corrected. Needs a session-authority change; owner decision. |
| B3 Hearth stakes contradictory | Corrected. Stake is in-run only; no durable Hearth stake proposed. |
| S1 misread of two examples | Corrected (two-Corruption decision, around lines 53-59). |
| S2 layer silently chosen | Corrected. Listed as an owner decision; Herald precedent weighed. |
| S3 "not villains" overclaimed | Relabelled INFERRED; threat language quoted (`cosmology.md:74`). |
| S4 Memory reward | Corrected. Memory is already restored at Connected; no Memory write proposed. |
| S5 per-Hearth eligibility | Corrected. Two Hearths and two source-Saga Histories, or an explicit rule. |
| S6 Arrangement D reward | Named as a rule violation; D rejected unless waived. |
| S7 Arrangement A non-goal | Named; A not recommended. |
| S8 Arrangement E access | Corrected to recognition-only; access version rejected. |
| S9 untracked method | Withdrawn. Results given for B and C only. |
| M1 attributions | Corrected: thesis at `product-thesis.md:11`; "Attachment without FOMO" at `design-pillars.md:40`. |
| M2 "third tier" | Corrected to canon wording (`endgame-atlas.md:174`; `bounded-difficulty:32`). |
| M3 absence rule | Cited to belonging decision (lines 30, 56, per the adversarial review). |
| M4 "owner choice" | Corrected to "must be chosen explicitly" (`endgame-atlas.md:176`). |
| M5 qualifier; not-yet-canonical list | Restored "where consistent with the challenge's declared purpose"; added random acquisition and rotating schedules. |
| M6 rare-equipment gating | Added (veteran section 3; `aspirational-itemization-and-player-time.md:77`). |
| M7 Concept tension | Stated for C; unresolved; owner ruling. |
| M8 solo fairness; canonical pack ID; Warden | Added (`core-systems.md:240`; two-Corruption `:36-49`; Warden named as Core family vs proposed exemplar). |
| M9 focus drift | Claim holds. Contrary receipts added (`package-26:62`; `endgame-atlas.md:3`). Gate narrowed to focus-naming rewards. |
| M10 "folded in below" | Removed. Identities are in section 6.3. |
| Chronos isolation not applied | Applied: section 2 and row 9 of section 6.1. |
| "Nine-question test applied" | Replaced by the table for B and C only. |
