# Atlas Midgard: the Pinnacle as embodied mastery (prospective, revised 2026-12-04)

**For:** the Atlas Midgard product-development agent and owner. **Prospective design, not accepted product intent.** It develops the Witness/Legibility candidate from `docs/normal-use/2026-12-04-atlas-pinnacle-apex-development.md` (merged in PR #1264) into a bespoke encounter, and tests that candidate against alternatives.

**Revision note.** Three adversarial reviews have now run: an experience critic and a grounding critic on the first draft, and a design critic on the first revision. Their findings were checked against `6aa20c8e`. Where a finding corrected my earlier claim, it is listed in section 13.

**Claim ceiling.** Read-only analysis of Atlas Midgard canonical `main` at `6aa20c8e` (`H:/GithubRepositories/atlas-midgard`). Labels:
- **SOURCE**: quoted or cited canon (a path at `6aa20c8e`).
- **RUNTIME**: what the Godot code at `6aa20c8e` does today (a path under `game/`). Read from code, not run.
- **INFERRED**: my reasoning from SOURCE or RUNTIME.
- **PROPOSED**: my design. Nothing here is implemented, balanced or playtested. A paper walkthrough establishes none of balance, accessibility, satisfaction or runtime feasibility.

Atlas Midgard was not modified.

## 0. Blocking premise and provisional owner decisions

### 0.1 The Echo Chorus first clear cannot be recorded at `6aa20c8e` (RUNTIME, blocking)

The Pinnacle's access rule depends on the Echo Chorus first clear (`history.atlas.silent_archive.echo_chorus`). At `6aa20c8e` that clear cannot be recorded in play:

- `project.godot` has no `EndgameAtlas` autoload. Canon says one exists (`docs/implementation/package-26-endgame-atlas-first-corruption.md:24`). The grounding review traced the removal to merge `b0ba9f9`, relative to its parent `81573c8`. Whether the removal was intentional is not established.
- `game/scripts/runtime/endgame_atlas_session.gd:192` calls `progression.record_atlas_corruption_completed(...)`. No file in the repository defines that method on `ProgressionService`. The session's own `record_encounter_completed` (`:176`) has no game caller. Encounter completions go to `ProgressionService` (`game/scripts/runtime/encounter_director.gd:84`), which has no Atlas branch.
- The Echo Chorus completion pack (`PACK_ARCHIVE_HERALD`) and the Split Resonance pack map resolve only through `resolve_pack` (`endgame_atlas_session.gd:124`), which game code does not call. `encounter_catalog.gd` has no `pack.atlas.*` case.
- `game/scripts/world/atlas_modifier_choice_area.gd:16, 28` finds `/root/EndgameAtlas`. Without the autoload the choice areas do nothing, and they are not placed in any `.tscn`.
- Five Atlas smoke tests call the missing method. I did not run them (read-only; no Godot).

**Consequence.** Repair needs three changes, not one: restore the autoload, define the missing `ProgressionService` method, and wire the completion. Canon source eligibility also needs a Connected, unbreached source Hearth and presence in the source scene (`docs/systems/endgame-atlas.md:33`). Repair belongs to the Atlas owner and is outside this mission, which keeps Atlas read-only.

### 0.2 Provisional owner decisions, honored and challenged

| Provisional owner decision | How this design honors it | Challenge and canon status |
| --- | --- | --- |
| Access: source eligibility plus Echo Chorus first clear | Honored as stated | **Blocked at `6aa20c8e` (0.1).** The Echo Chorus clear is a Herald-transformed encounter (`endgame_atlas_catalog.gd:119`), so the Pinnacle must not be a harder Herald. Eligibility also needs the Hearth and scene conditions above. |
| No exceptional-equipment prerequisite | Honored. Answers use base kit, except the design-only ones in section 2.1 | Base interrupt powers are present and not focus-gated. But R4 (section 3) makes an interrupt necessary once per phase, so interrupt reach becomes the binding constraint. |
| No compulsory completion of both Corruptions | Honored | None |
| No exhaustive companion prerequisite | Honored | Durable per-voice attribution would become a scoreboard. Default: not stored (section 11). |
| One source Saga and one scene | Honored: `game/silent_archive.tscn` | Atlas isolates from Chronos and ordinary Saga travel (`endgame-atlas.md:25-29`). The scene has Saga, Larkspur travel and Hearth service areas (`silent_archive.tscn:114, 123, 132`). The Pinnacle must disable them during an attempt. Whether the existing Atlas session already does so is unverified. |
| Prefer per-Saga History | Honored as a proposed ID, `history.atlas.silent_archive.pinnacle`, following the catalog's `history.atlas.<saga>.<corruption>` pattern (`endgame_atlas_catalog.gd:14-15`) | **Canon conflict.** "What is not generalized" in `docs/decisions/endgame-atlas-two-corruption-generalization.md` lists "Pinnacle progression" among things two examples do not justify. The owner's provisional History is therefore a generalization canon has not yet permitted. It needs an owner ruling. The earlier precedent (`package-17-feast-without-end.md:223`) is a milestone row, not a History, and is withdrawn. |
| Failure returns to ordinary context; retry begins fresh | Honored | Canon lists failure return as open (`failure-recovery-and-difficulty.md:145`). This needs the owner's ruling. |
| No consumable entry fee; no durable Hearth damage; no loss of qualifying biography | Honored | Routing completion through `ProgressionService.record_encounter_completed` would grant gold and materials and restore a Hearth domain (`progression_service.gd:84-92`). The Pinnacle needs a dedicated operation inside `ProgressionService` that is transactional, as canon requires (`endgame-atlas.md:109`). |
| No persistent in-run progression | Read as: phase progress lives inside one attempt and resets on failure or retry | Canon treats in-run encounter state as session state (`endgame-atlas-reward-authority.md:67`, `endgame-atlas.md:37-39`), and transient state returns to its authored start (`failure-recovery-and-difficulty.md:81`). The owner should confirm. A phase-long hold (Variant B, section 3) is in-run persistence within one attempt, so it needs the same confirmation. |
| One deterministic, idempotent Pinnacle History; no Focus or Memory reward | Honored in form | Canon leaves "new reward or recognition mechanisms" unselected (`endgame-atlas.md:105`). The History is a new durable record and needs canonical ratification. See the "Prefer per-Saga History" row. |
| Companion participation affects recognition, not access | Honored. Default: recognition comes from the History text and the pre-entry lectern, not a stored per-voice record | Durable provenance would be a new record. |
| No generalized difficulty ladder or new durable authority | Honored as intent: a bespoke pack and a bespoke rule | The rule (R2 to R7) and the History are new authority. The owner must rule on them (section 11). They must not become a generic overlay. |

## 1. The working ambition, and what a Pinnacle is not

Working ambition: **a Pinnacle is a culminating expression of developed capability, accumulated understanding and meaningful character history.** It is not measured by how hard the content is. It is the moment a veteran's build and what the veteran has learned about a Concept meet in one act that could not be performed earlier. (PROPOSED)

The ordinary Archive already teaches a rule (section 2). The Pinnacle asks whether the veteran can turn that rule from something to survive into something to accomplish.

| The Pinnacle is not | Why, in this design |
| --- | --- |
| A stronger version of an existing boss | No new body. The adversaries are existing Echo Seekers and one Silence Husher (`encounter_catalog.gd:11-15`). The Herald's HP sponge is absent: a defeated voice returns (R3). |
| Another equipment-power threshold | The reward is a History. No power, Focus or damage gate (`endgame-atlas.md:97`). |
| Another difficulty tier | One authored encounter with its own rule. Not a modifier, not stacked on Echo Chorus's Hushed Pulse or Split Resonance (`endgame-atlas.md:174`, "one retained example, not a universal tier ladder"). |
| A mandatory progression gate | Optional. Nothing downstream requires it. |
| A conventional final-villain encounter | No villain is seen. The Concept is encountered indirectly, as its cosmology requires (`docs/world/cosmology.md:79`). The adversary is the Archive's own recitation. |
| A passive achievement ceremony | The answer must be performed by the player, through an interrupt or a hold. The ceremony follows the act and does not replace it. |

Veteran respect: a veteran with a mature build meets the Pinnacle with the kit they own. Section 2.1 states which answers exist at the pinned commit and which are design text only.

## 2. Ground truth the design stands on

**SOURCE: the Silent Archive.** The player loop is Threshold, then one of two independent wings (Choir or Scriptorium), then a Convergence gate that opens only after both, then the Silence Cantor elite, then the Herald of Stillness boss (`docs/implementation/package-12-silent-archive-saga.md`, "Player loop"). Before the Incursion the Archive "is not normally silent. It is an active institution of memory" (`docs/world/known-region-lantern-vale.md`, "The Archive before Silence").

**RUNTIME: the scene.** `game/silent_archive.tscn` has `ChoirGround`, `ScriptoriumGround`, `ConvergenceGround`, `CantorGround` and `BossGround`, with area triggers for each pack (`pack.silence.threshold`, `.choir`, `.scriptorium`, `.cantor`, `.herald`). `ConvergenceGate` requires both wing packs.

**RUNTIME: wing composition.** `game/scripts/content/encounter_catalog.gd:97-100`: `pack.silence.choir` is Husher, Husher, Echo Seeker. `pack.silence.scriptorium` is Veil Guard, Echo Seeker, Echo Seeker. Canonical wings hold three enemies.

**RUNTIME: the Echo Seeker moves and strikes separately.**
- Its movement target is the nearest party actor (`game/scripts/runtime/enemy_actor.gd:70`). Its desired range is 8.0 m (`:373-374`). It moves in when more than 8.6 m away and backs off when less than 7.2 m away, at 0.75 speed (`:384-387`). **A Seeker keeps its distance and is not bound to any place.**
- Its ranged attack targets the farthest party actor (`_farthest_party_actor()`, `:498-509`) and spawns an area strike at that actor's global position at decision time, with radius 1.8, delay 1.1 s and damage 15 (`:213-216`; spawn at `:443-450`).
- The strike resolves at the stored position. A party member who moves during the delay is not hit.
- The Herald's Echo Barrage uses the same farthest-actor rule (`game/scripts/runtime/silence_herald.gd:67-68`).

**RUNTIME: the strike already records its source, but has no reverse handle.** `_spawn_area_strike` sets `strike.source_actor = self` (`enemy_actor.gd:448`). That is a link from strike to enemy. Missing: a handle from a lectern's voice to its pending strike, a cancellation, and a binding of each Seeker to a lectern. Strikes damage only the `party_actor` group (`game/scripts/runtime/area_strike.gd:40-51`).

**RUNTIME: interrupts today.**
- Only casts are cancelled: Command Roar, Null Chorus and Excess Harvest (`enemy_actor.gd:152-166`), and the Herald's 1.9-second Absolute Stillness (`silence_herald.gd:53-58, 78`).
- A non-cast interrupt only sets a cooldown floor of 0.6 s (`enemy_actor.gd:167-168`).
- An Echo Seeker's strike is not a cast. Interrupting a Seeker today cancels nothing.

**RUNTIME: decisions.** A Seeker decides only when it has a target and its cooldown has reached zero (`enemy_actor.gd:171-179`, `:213-217`). No external gate exists, so there is no hook for a lectern's answer state yet. Decisions run in `_physics_process` (`enemy_actor.gd:57-70`), while strike resolution accumulates `_process` delta (`area_strike.gd:30-37`). The two timers are frame-coupled differently.

**RUNTIME: Hushed.** Hushed is a MAJOR, cleanseable status lasting 7.0 seconds that multiplies stamina regeneration by 0.30 (`encounter_catalog.gd:40-48`). The Silence Husher applies it to its current target (`enemy_actor.gd:209-212`).

**RUNTIME: Acolyte Cleanse** targets one combatant and removes at most one status: the highest-severity cleanseable status at or above MAJOR (`game/scripts/runtime/ability_executor.gd:139-143`; `combatant.gd:158-172`). It does not cleanse the party.

**SOURCE: Echo Chorus.** Echo Chorus transforms all five Archive packs and keeps the fork-and-rejoin geography. Hushed Pulse is the default. Split Resonance removes the opening Hushed and makes the wings asymmetric (`docs/implementation/package-31-endgame-atlas-echo-choice.md:19-27`). Authored gates receive the requested pack, not the transformed one (`docs/implementation/package-27-endgame-atlas-second-corruption.md`, "Canonical encounter identity preservation").

**SOURCE: Concept identity.** The Eternal Silence is a Concept, never fully reduced to a character. A manifestation is "a localized expression powerful enough to act as a Pinnacle threat" (`docs/world/cosmology.md:60, 74-79`). Familiar species under its pressure show "beautiful-but-uncanny" transformations, including behavior that "react[s] to unheard signals" (`docs/world/lantern-vale-creature-ecology.md:107-118`). A pinnacle manifestation should not "simply look 'more evil'" (`docs/vision/aesthetic-identity.md:304`).

**SOURCE: solo and dual-speed.** Solo access must not depend on solo-only combat design (`docs/decisions/party-and-companion-model.md:44`). The low-activity path must still be "able to complete the same prototype encounters" (`docs/vertical-slice/dual-speed-and-playtest.md:44`).

### 2.1 Which answers exist at `6aa20c8e`

| Answer | Status | Evidence |
| --- | --- | --- |
| Ranger interrupt, Disrupting Arrow | **Runtime, base kit.** Range 16 m, interrupt 60, cooldown 6.0, stamina 5.0. Not focus-gated. Cancels nothing until R2 exists. | `prototype_catalog.gd:236`; base Job lists `:34-41, :68-75` |
| Vanguard interrupt, Shield Bash | **Runtime, base kit.** Range 2.2 m, interrupt 40. A Seeker backs off below about 7.2 m, so this reaches only a Seeker that cannot back off. Whether one can be cornered is unverified. | `prototype_catalog.gd:223`; `enemy_actor.gd:384-387` |
| Acolyte interrupt, Repulse | **Runtime, base kit.** Range 4.0 m. Same reach limit. | `prototype_catalog.gd:231` |
| Acolyte Ward | Ability exists. Its effect on a lectern is new: it is a hold source under R4. | `prototype_catalog.gd` |
| Acolyte Cleanse | Runtime. One target, one status. Not party-wide. | `ability_executor.gd:139-143` |
| Eira's Forecast | **Design only.** "Selected production design, not implemented runtime." | `docs/characters/eira.md:27` |
| Sigrid's Intervention Window | **Design only.** Same status. | `docs/characters/sigrid.md:27` |
| Guard place-anchor (holding a lectern) | **Design only.** The heading reads "design, not runtime." | `docs/characters/guardian.md:55` |
| Bastion (low-activity Vanguard) | Runtime as a Vanguard variant (`vanguard_variant_controller.gd:6, 32`). Holding a lectern does not exist. | |
| Guard absorbing an area strike | **Unverified.** | Not traced |

## 3. The rules the player must come to understand

The Concept's rule for this encounter is the Archive's recitation: **the Archive chooses a place, waits, and then speaks there.** It is not a dark-lord mechanic. It is the echo the Archive already makes, read as a rule. (PROPOSED, grounded in section 2)

| Rule | What the player observes | Status |
| --- | --- | --- |
| **R1, snapshot.** A voice strikes where the farthest party member stood when the voice chose. | Strikes land behind a player who moves during the telegraph. | **Existing** (`enemy_actor.gd:213-216`) |
| **R2, voiced and answerable.** A lectern is *voiced* from the start of its gather until its strike resolves. Interrupting a voiced lectern cancels its pending strike and leaves that lectern answered for the phase. | The gather and telegraph are the answer window (about 2.6 s with R6). A cancelled strike does nothing. | **New.** Needs a reverse handle from the lectern's voice to its pending strike, a cancellation, and a scope limited to Pinnacle voices. A global change to `PrototypeAreaStrike` would also change the Bombardier, other packs' Echo Seekers and the Herald's Echo Barrage (`silence_herald.gd:67-73`). |
| **R3, return.** A defeated voice does not answer its lectern. The lectern rests for the return time, then gathers and voices again from a new Seeker. | Killing a voice buys time. The Recitation keeps producing voices. | **New** (respawn at the lectern). Return time PROPOSED at 4.0 s. |
| **R4, hold.** A lectern is *held* when a party member has stood on it for the establish time (2.0 s, PROPOSED) during its rest window. A held lectern begins no voice. A voiced lectern is not affected by a hold. **At most one lectern may be held at a time (PROPOSED constraint).** **Variant A (recommended):** the hold lapses when the holder leaves. **Variant B:** the hold persists for the phase once established. | A party member who stands on a resting lectern stops its next voice. One held lectern at a time means a phase cannot be answered by holds alone. | **New** object rule. The Guard place-anchor (`guardian.md:55`) is design only. |
| **R5, answer.** A phase is answered when both lecterns are answered, by interrupt or hold, in any order. An interrupt answer persists for the phase. A hold answers while it stands (Variant A) or for the phase (Variant B). The Archive speaks one tone at the end of Phase I, and the second tone ends the encounter. | The first tone marks a phase. The second is the completion. | **New** (encounter script). |
| **R6, rest and gather.** After a voice resolves, or after a killed voice's lectern is freed, a lectern rests for 4.0 s (PROPOSED), then gathers light for 1.5 s, then its voice chooses. Holds can begin only while a lectern rests. | The rest is the window in which a hold is possible. The gather is the reading window, which Eira's Forecast would read if built. | **New cycle and decision gate** (PROPOSED times). Section 2 says the gate is missing. |
| **R7, binding.** Each Seeker is bound to one lectern and moves only within a leash of it. Its leash radius is a value still to be set. | A Seeker stays at its lectern. Its strike is then clearly the lectern's voice. | **New** AI rule. Without it, the Seeker drifts toward the nearest party member and can move between lecterns (`enemy_actor.gd:70`). |

**Why R4's one-hold constraint is there.** Without it, two party members standing on both lecterns during their rest windows answer the whole phase with no strike and no interrupt. That is a dominance defect, found in the design review, and the constraint removes it. Its cost is that every phase needs at least one interrupt. Interrupt reach then decides who can finish. A Ranger's Disrupting Arrow reaches 16 m. A Vanguard's Shield Bash (2.2 m) and an Acolyte's Repulse (4.0 m) do not reach a Seeker that backs off, so a solo Vanguard or Acolyte cannot finish a phase on the current kit. The options are:
- (a) Allow hold-only answers and accept the two-body dominance unless holds carry a cost, such as a holder stamina drain. No cost value is set.
- (b) Keep the one-hold constraint. A solo Vanguard or Acolyte then needs a companion Ranger, or a rule that corners a Seeker. This conflicts with the solo canon (`party-and-companion-model.md:44`) unless the owner rules otherwise.
- (c) Make holds delay voices rather than prevent them. That removes holds as answers.

The recommended direction is (b). It keeps the interrupt central, so understanding is needed for the answer, and it makes the solo question explicit. The owner decides (section 11, item 13).

**Encounter structure (PROPOSED).** The encounter uses **two lecterns throughout**. Each lectern cycles rest, gather and voice, and holds at most one voice at a time. Both phases are new compositions built from canonical units. Neither reproduces a canonical wing. Both respect the three-enemy size.
- **Phase I:** two Echo Seekers, one per lectern. No Husher, so no Hushed. This phase teaches R1 to R7.
- **Phase II:** two Echo Seekers and one Silence Husher, which applies Hushed to its current target. The Husher is not a voice and has no lectern.

Phase II's pressure is one non-voice unit plus Hushed. **Whether that is enough pressure is untested.** It is a tuning question, not a balance claim.

The second answer ends the encounter. Killing a Seeker answers nothing. Surviving answers nothing. The answer is interruption or holding.

## 4. The walkthrough (paper, one veteran, one failed attempt, one successful retry)

**Premise.** The veteran has cleared Echo Chorus and has learned in ordinary play that the Herald's stillness is an interruptible cast and that the Herald's Echo Barrage lands behind them. This premise depends on the repaired path in section 0.1. The veteran has a Job and Core at developed stage. Companions may or may not be present. (PROPOSED)

**1. Entry and anticipation.** At the Silent Archive's Convergence Ground, a pre-entry lectern uses the contextual interaction of the Atlas modifier selection (`atlas_modifier_choice_area.gd`, `world_interact`). It offers the Pinnacle and states the owner-stated terms in plain words: no entry cost, a fresh attempt on failure, one History on success. It does not state the rule. The wings are quiet. A pale blue light, the Echo Chorus presentation colour (`endgame_atlas_catalog.gd`, `presentation_light_color`), rests on the two lecterns.

**2. Initial presentation.** The first phase opens. Two Echo Seekers stand at the far ends of the paths, about 8 m from the nearest party member. Both lecterns rest for an opening interval (3.0 s, PROPOSED) with a pale, still light, and then gather. The recitation starts with no sound. Motes move from one lectern to the other.

**3. An understandable but incomplete first interpretation.** The veteran reads the Seekers as trackers. The strike seems to chase the party, so the veteran keeps moving. This is partly right: the strike does track the farthest member, and it lands where that member stood at the decision. The veteran concludes that movement is the answer and tries to kite the Seekers. The incomplete reading is that the Seekers are the problem, not the lecterns.

**4. Meaningful observations.** Over the first cycle, an observant veteran notices:
- (a) A lectern's gather light comes before its voice, about 1.5 s before the decision (R6). This is a new cue and the reading window.
- (b) The strike telegraph follows the decision, about 1.1 s, and lands at the decided position (R1).
- (c) Killing a Seeker does not stop its lectern. The lectern rests and voices again (R3).
- (d) A Seeker backs off when approached closer than about 7 m, so a close-range attack does not reach it (runtime fact, observed in play).
- (e) Kiting ends no phase. The phase ends only when both lecterns are answered (R5).

**5. The consequential decision.** The phase does not end until both lecterns are answered. At any moment the veteran has several legitimate options, each with a cost:
- **Dodge** the strike by moving: cheap, keeps the veteran alive, and never ends the phase.
- **Interrupt** a gathering or telegraphing voice: cancels the strike and leaves the lectern answered for the phase (R2). This needs R2 and R7 to exist (section 11). Each phase needs at least one interrupt under R4's one-hold constraint.
- **Hold** a lectern: stand on it for the establish time (2.0 s) while it rests, and only one lectern may be held at a time (R4). Under Variant A the hold lasts while the holder stays. Under Variant B one establishment answers the lectern for the phase.
- **Kill** a voice: buys time only (R3).

The earlier "lure" option is dropped as an answer. Area strikes damage only party actors (`area_strike.gd:40-51`), so an echo placed on an enemy line hurts no enemy. Whether a Guard absorbs a strike aimed at an ally is unverified (section 11).

The decision is which lectern to answer first, whether to hold or interrupt, and when to spend the interrupt window, under Phase II's Hushed pressure.

**6. Build-specific responses.** Each build answers the same rule differently. Each answer is labelled by its status from section 2.1. "Solo" means no companions.

| Build | Answer | Status | Cost and risk |
| --- | --- | --- | --- |
| Ranger, Disrupting Arrow | Interrupts a gathering or telegraphing voice at 16 m. Answers one lectern, and a phase needs a hold or a second interrupt for the other. | Runtime base kit; needs R2 and R7 | Stamina 5, under Hushed in Phase II. Solo Ranger completion is plausible but unverified. |
| Ranger with Eira's Forecast | Reads the gather light before the decision and pre-commits an interrupt | **Design only** | A missed reading costs opportunity, not viability. |
| Ranger with Sigrid's Intervention Window | Interrupts at commitment | **Design only**. Disrupting Arrow is the runtime analogue. | As above. |
| Vanguard, active (Shield Bash) | Interrupts only a Seeker that cannot back off, since Shield Bash reaches 2.2 m | Runtime base kit; reach is the limit | A Seeker backs off below about 7.2 m. A solo Vanguard cannot finish a phase on the current kit under R4. A companion interrupt or a cornering rule is needed (owner ruling). |
| Vanguard, low activity (Bastion) | Holds one lectern by standing on it during its rest (R4) | Hold needs R4 | Under R4 the Bastion needs an interrupt for the phase. The solo path is therefore the same owner question. |
| Acolyte | Wards a lectern (a hold source under R4). Repulse reaches 4.0 m, the same limit as Shield Bash. Cleanse does not answer voices. | Ward needs R4; Repulse and Cleanse are runtime | Same as the Bastion: an interrupt is needed for the phase. |

**7. Gameplay consequences.** Answering a lectern removes its strike, so the phase's pressure falls. Failing to answer leaves the strikes coming. In Phase II the Husher adds Hushed, so stamina spent on holds and interrupts is harder to recover. A party can answer one lectern but not both before the next voice comes, and must choose which to answer. The second phase is harder because the answers must be made under the first phase's consequences, not because the enemies are much stronger.

**8. Informative failure.** If the party is struck and fails, the failure screen replays the last few decisions as an echo trail: which lectern chose, where the farthest member stood at the decision, where the strike landed, and whether the voice was interrupted, held, killed or left alone. It also shows lecterns that re-voiced after a kill (R3). **The replay is not presentation over existing data.** Runtime records `enemy_cast_*` events only for casts (`enemy_actor.gd:156-166`). Echo Seeker strikes and Echo Barrage emit none (`enemy_actor.gd:213-217`, `silence_herald.gd:67-73`). Combatant records hold only amount, absorbed amount or status (`combatant.gd:69, 142`). The replay therefore needs new recording at gather start, decision, landing and cancellation. It is a runtime change, and it is mandatory for the informative-failure test (section 9, question 7). Failure returns to ordinary context after the replay, subject to owner ruling (section 0.2).

**9. Retry.** A fresh attempt starts with both lecterns cold and every voice unvoiced. Nothing from the failed attempt carries forward. Retry costs time, not a fee.

**10. Successful completion.** When the second phase is answered, the Archive speaks its second and final tone. The first tone was at the end of Phase I. Both are presentation only. The attempt ends with the Pinnacle History. The History is written by a dedicated, transactional `ProgressionService` operation, not by `record_encounter_completed`. The latter would grant gold and materials and restore a Hearth domain (`progression_service.gd:84-92`).

**11. History and recognition.** The History is `history.atlas.silent_archive.pinnacle` (PROPOSED ID; title "The Archive Answered"). It records the fact of the answer. It is deterministic and idempotent: repeat attempts can be played, but the History is recorded once. **Per-voice provenance is session-only by default.** It shows in the attempt's own replay and is not stored. The owner may rule it durable, which would make it a second durable record and a scoreboard risk. No Focus, Memory or Hearth change is written.

**12. The return.** Later, the veteran returns to the Archive. The pre-entry lectern now shows "The Archive Answered" and offers the Pinnacle again, with the same rule and no added reward. This is an Atlas-flow surface, like the modifier choice. It does not change ordinary Echo Chorus scene presentation, because canon leaves ordinary presentation unchanged when Atlas is inactive (`docs/decisions/endgame-atlas-presentation-grammar.md:20`). A light in ordinary runs would need owner ruling.

## 5. From Witness to embodied mastery

| Stage | What the player does | How it is shown in play |
| --- | --- | --- |
| **Recognition** | Notices that the strike lands where they were | Telegraph and the first failure replay |
| **Understanding** | Learns that a voice comes from a lectern, that defeat does not answer it (R3), that the gather is the reading window (R6), and that a Seeker backs off | The replay shows the lectern re-voicing after a kill |
| **Judgment** | Chooses which lectern to answer first, whether to hold or interrupt, and whether a hold is worth its cost | Competing demands under Phase II's Hushed pressure |
| **Effective intervention** | Interrupts a voice (R2) or holds a lectern (R4) | Cancelled strikes and answered lecterns, visible to the party |
| **Tactical mastery** | Answers both phases in the build's own way, with a plan that survives a missed reading | Phase completion across Job grammars, with no single optimal build |
| **Biographical accomplishment** | Records the answer in History | The History and the return presentation |

Recognition alone is not enough. The rule can be seen and still not change what the player can accomplish. Understanding becomes material for action only when interrupt and hold both depend on it. That is why the Pinnacle is not a signal puzzle and not a knowledge quiz. The knowledge is what the player uses in the fight.

## 6. Distinguishing the bespoke Pinnacle from a reward-bearing overlay

| Dimension | Reward-bearing overlay (Standard or Interlocked Trial, Package 32) | Bespoke Pinnacle (this design) |
| --- | --- | --- |
| Rule | Adds one specialist responsibility per encounter | Adds one encounter-level rule (R2 to R7) with its own phase structure |
| Reward | The bounded-difficulty decision forbids extra durable reward (`endgame-atlas-bounded-difficulty.md:29`, a Package 32 constraint). Canon permits one durable first-clear History (`endgame-atlas.md:99`). | One History, deterministic and idempotent. Canon lists "Pinnacle progression" as not yet justified. |
| Composition | Overlays existing canonical packs | Recombines existing units into a new authored pack |
| Modifier choice | Selects among authored modifiers before entry | None. The Pinnacle fixes its rule |
| Generalization | Gated: "difficulty for Echo Chorus" and "Pinnacle access rules" are excluded (`endgame-atlas-bounded-difficulty.md:75-78`) | Bespoke to this encounter. It must not become a generic overlay |

The Pinnacle is therefore not "the overlay plus a reward". It is a different kind of authored encounter. That distinction is the main authority question (section 11).

## 7. Alternative realizations of the purposes

Four rejected or partly developed possibilities had valuable purposes. The table recovers each purpose and records how it is realized here. Implementation arrangements are not preserved.

| Earlier arrangement | Valuable purpose | Realization here | What was dropped |
| --- | --- | --- | --- |
| **Settlement** (cross-scene stages) | Continuity of a place under Concept rules | **Localized stewardship in one scene.** The two lecterns are the Archive's voices, and answering them is stewardship. No cross-Saga session and no Hearth stake. P2 below develops this purpose directly. | Two Saga scenes, durable Hearth stakes, the Memory expression |
| **Quieting** (apex releases a place) | A changed relationship to the place, without removing the Corruption | **The place remembers the answer, within the Atlas flow.** The pre-entry lectern shows the History (walkthrough step 12). | Durable world-state release. The Atlas canon read found no canonical authority for it (INFERRED). |
| **Companion Culmination** (access through a companion arc) | Companions as part of the apex's meaning | **Recognition, not access.** Companions may hold or interrupt. Solo completion is unverified (section 3, R4). P3 develops a companion-led variant. | Companion-gated access. Access that depends exclusively on exhaustive companion interactions is forbidden (`belonging-homecoming-and-continuity-after-absence.md:24`). |
| **Retained-Build Gauntlet** (mature-build expression) | A mature build's identity meeting a rule that anticipates specialization | **Expression as session provenance, not reward.** Each answer is a Job-specific response, shown in the attempt's replay. | A reward-bearing second overlay. Canon fixes reward authority independently of the difficulty step (`failure-recovery-and-difficulty.md:237`), so a second reward-bearing overlay needs its own owner ruling. |

Other realizations, for comparison:

- **P2, Keeping the Lamps (stewardship).** Three lamps sit at the lecterns. The party keeps all three lit through a fixed duration while the recitation runs, and Hushed pressure falls on the lamp-keepers. The purpose (continuity in one place) is realized directly, and it is friendlier to low activity. Its weakness: understanding is less central. The fight becomes defence, closer to a tower-defence identity than to a veteran's reading of a rule. It is the fallback if the rule in section 3 proves untunable.
- **P3, Voices in Chorus (companion-led).** Each lectern is assigned to a party seat. The answer requires each Job to cover its lectern, and companions cover their own. It makes companion roles meaningful. Its weakness: it depends on party composition, so a solo veteran has fewer ways to answer, which conflicts with solo access without solo-only design (`party-and-companion-model.md:44`). It is a later layer, not the first realization.

Higher-ambition directions are retained, not built. A cross-Saga answer, in which lecterns in the Causeway and the Archive answer together, has real strategic value and is a natural extension of the Keeping identity. It needs cross-scene and cross-Saga authority the owner has not granted, and the canon does not currently name it as a generalization.

## 8. Strategic attractiveness and implementation priority, assessed separately

The axes are assessed qualitatively. No scoring is applied.

| Axis | P1 The Answer (lead) | P2 Keeping the Lamps | P3 Voices in Chorus |
| --- | --- | --- | --- |
| Player experience | High if the rule is discovered in play. Risk: an incomplete first reading may feel like unfair damage until the replay. | Moderate. Clear, but a defence grammar players already know. | Moderate to high in a full party, weak solo. |
| Atlas identity | Strong. Familiar place, transformed rule, understanding as action, no villain. | Moderate. Stewardship is canonical, but the Concept is less present. | Moderate. Companions are canonical, but roster dependence is a risk. |
| Developmental possibilities | High. The rule (voicing, binding, hold, interrupt) can reappear in later Concept encounters and in the cross-Saga direction. | Moderate. Lamp-keeping is reusable but narrow. | Moderate. Seat assignment is useful but tied to party design. |
| Architectural compatibility | **Low to medium.** The strike already records its source (`enemy_actor.gd:448`). Still needed: a reverse handle, cancellation, a binding, a lectern cycle, a hold and a decision gate. | High. Anchors, timers and Hushed exist. | Low to medium. Depends on companion assignment logic. |
| Construction complexity | **High:** voice state and cycle, cancellation, binding, hold, respawn, phase script, a transactional completion operation, failure recording and replay, and the Echo Chorus repair. | Medium: timers, anchors, objective state. | High: companion-seat assignment, coordination and tuning across party sizes. |
| Evidence and authority | Needs the Echo Chorus repair, a canonical pack, a History (a canon conflict), a hold rule and a runtime probe the owner has not authorized. | Needs an objective rule and the same History. | Needs party-seat authority the canon has not decided. |

**Assessment.** P1 has the highest player-experience and identity value and the most developmental reach. It is the most expensive to build, and the first draft understated that. P2 is the cheapest and the fallback. P3 is a later layer. The attractiveness of P1 does not by itself make its implementation warranted. That decision belongs to the owner (section 11).

## 9. Nine-question assessment of the developed encounter (P1)

Applied to the revised walkthrough in section 4. Results are INFERRED. They are not player evidence.

| # | Question | Result |
| --- | --- | --- |
| 1 | Deepens mastery of a familiar place? | **Yes, if the rule is discovered in play.** The place is the Archive's Convergence, and the mastery is of its recitation. |
| 2 | Preserves the long-lived hero? | **Yes.** Failure costs time, not progress or biography. |
| 3 | Avoids replaying ordinary Saga progression? | **Yes.** The Threshold and wings are not replayed. The encounter uses the Convergence and units already present. |
| 4 | Creates a meaningful responsibility rather than generic inflation? | **Yes, conditional.** Each choice has a cost. But Phase II's pressure is untested, and the one-hold constraint makes a solo Vanguard or Acolyte unable to finish a phase on the current kit (section 3). |
| 5 | Needs shared system authority, or can it remain authored content? | **Partly.** A canonical pack, a History (which canon does not yet permit), a hold rule and the Echo Chorus repair are needed. The owner must keep the rule bespoke. |
| 6 | Avoids a second gear treadmill? | **Yes.** No equipment is required or rewarded. |
| 7 | Failure remains informative rather than punitive? | **Only if the replay and its new recording are built.** Without them the first failure reads as unfair damage. |
| 8 | Presentation preserves readable beautiful transformation? | **Unverified.** The Echo Chorus light is canonical (`endgame_atlas_catalog.gd`). No Echo Chorus presentation slice is in canon (`endgame-atlas.md:184-209` covers Rift Echo only). |
| 9 | Belongs in Atlas rather than Chronos or ordinary Saga play? | **Yes.** It is a present-tense transformed challenge in a familiar place, and it isolates from Chronos as the Atlas canon requires. |

**Verdict (INFERRED).** On paper the design passes questions 1, 2, 3, 6 and 9. Question 4 is conditional on untested pressure and on the solo constraint. Question 5 is partly yes. Question 7 holds only with new recording and replay. Question 8 is unverified. The first draft's count of seven passes is withdrawn.

**Developed-encounter challenges, answered by the design.**
- *Creates a worthwhile experience?* Yes, if the first failure teaches the rule and the answer is earned. The risk is an incomplete first reading that feels unfair, which the replay mitigates only once it is built.
- *Expresses Atlas's identity?* Yes. The familiar place, the Concept's indirect presence and the absence of a villain are canonical.
- *Produces mastery rather than simulated depth?* It requires judgment about which lectern to answer and whether a hold or interrupt is worth its cost. A player who never understands the rule can survive but cannot answer. That is the mastery test.
- *Respects ordinary developed builds?* Only some answers exist at the pinned commit (section 2.1). Under the one-hold constraint, a solo Vanguard or Acolyte cannot finish a phase on the current kit. That is the central unresolved question.
- *Avoids compulsory vertical progression?* Yes. Nothing gates on power.
- *Gives significance to accumulated History?* The return presentation does so, without power.
- *Remains interesting after the rule is understood?* Yes. Understanding opens interrupt and hold, and creates choices under Hushed pressure.
- *Creates subsequent development possibilities?* Yes: the voicing-and-binding rule can recur in later Concept encounters.

## 10. Alternative P2 and P3 against the same challenges

P2 (Keeping the Lamps) is the cleaner fallback. It keeps the stewardship purpose, is friendlier to low activity, and avoids the voiced-state rule. It would not produce the understanding-as-action result, so its Pinnacle would be a stronger defence. The owner should reject P2 unless P1's rule proves untunable.

P3 (Voices in Chorus) respects the companion model but fails the solo test, so it can only be a layer over P1, not a replacement.

## 11. Authority requirements and runtime change list

**Blocking precondition (outside this mission):**
1. Repair the Echo Chorus first-clear path. That means restoring the `EndgameAtlas` autoload, defining `ProgressionService.record_atlas_corruption_completed` (missing, called at `endgame_atlas_session.gd:192`), and wiring the completion. Section 0.1 lists the evidence. **Atlas-owner decision.**

**New runtime (bounded to Pinnacle voices):**
2. A voice state covering rest, gather, voiced and return (R2, R3, R6).
3. A reverse handle from a lectern's voice to its pending strike, and a cancellation scoped so it does not change `PrototypeAreaStrike` in other encounters (R2).
4. A binding and leash for each Seeker (R7).
5. A respawn at the lectern after the return time (R3).
6. An object hold rule with an establish time, a one-held-lectern limit, and the rule that a held lectern begins no voice (R4).
7. A phase script: two phases, two lecterns, the answer condition and the two tones (R5).
8. A dedicated, transactional `ProgressionService` operation for the Pinnacle History. It must not use `record_encounter_completed` (section 4, step 10).
9. Failure recording at gather start, decision, landing and cancellation, plus the replay (section 4, step 8).
10. Disabling Saga, Larkspur and Hearth service areas during an attempt, if the existing Atlas session does not already do so (section 0.2).

**Owner authority:**
11. A canonical Pinnacle pack and encounter identity, with its own gate, distinct from the Herald pack. Authored gates receive the requested pack (`endgame-atlas-two-corruption-generalization.md`, "Canonical encounter identity rule").
12. The History ID `history.atlas.silent_archive.pinnacle`, and the canon conflict over "Pinnacle progression" (`endgame-atlas-two-corruption-generalization.md`, "What is not generalized"). Canon leaves recognition mechanisms unselected (`endgame-atlas.md:105`).
13. **The one-hold constraint and the solo standard it sets.** Options (a), (b) and (c) in section 3. Recommended: (b). It leaves a solo Vanguard or Acolyte unable to finish a phase on the current kit without a companion or a cornering rule.
14. Hold presence or persistence (Variant A recommended; Variant B makes a hold answer the lectern for the phase).
15. Whether per-voice provenance is durable. The default is session-only.
16. Failure returns to ordinary context (canon open, `failure-recovery-and-difficulty.md:145`).
17. The reading of "no persistent in-run progression" (section 0.2).
18. Whether the return presentation may appear outside the Atlas flow. The default is no (`endgame-atlas-presentation-grammar.md:20`).

**Verified present (no longer open):** base interrupt powers for Ranger, Vanguard and Acolyte exist in the base catalog and are not focus-gated (section 2.1). The regional modifier `MOD_INTERRUPT_BONUS` is not required. Reach is a separate and binding limit.

**Unverified (must be checked before any implementation):**
- Whether a Guard absorbs an area strike aimed at an ally. The lure option depends on it.
- Whether defeated party members leave the `party_actor` group. No `remove_from_group` call exists in `game/scripts`. If they stay in the group, `_farthest_party_actor()` may choose a dead member. Its tie-breaking follows group order (`enemy_actor.gd:498-509`).
- Whether a Seeker can be cornered so that Shield Bash or Repulse reaches it. The Seeker backs off below about 7.2 m (`enemy_actor.gd:384-387`).
- Frame coupling. Strike resolution follows `_process` delta (`area_strike.gd:30-37`), while decisions run in `_physics_process` (`enemy_actor.gd:57-70`). The gather, telegraph and interrupt windows must be measured together.
- Whether the existing Atlas session disables Saga, Larkspur and Hearth service areas during an attempt.
- The exact transformed composition of the Echo Chorus wing packs, which I did not trace.
- Whether any solo path completes under the one-hold constraint while surviving strikes (section 4, step 6).

## 12. Recommended trajectory

This is not an implementation authorization.

1. **Repair decision for the Echo Chorus first-clear path** (section 0.1). Blocking for any runtime probe of this design. Atlas-owner.
2. **Owner rulings** on section 11, items 11 to 18, with the one-hold constraint (item 13) first, since it sets the solo standard.
3. **Paper playtest by a reader who is not the author.** Give the reader the Silent Archive canon and the revised walkthrough, and ask them to predict the first-failure replay and the legitimate answers. A reader who cannot predict the rule from the replay has found a readability failure. Revise before any prototype.
4. **Only if the owner authorizes a bounded probe:** implement R2, R6, R7 and the one-hold constraint alone in a branch, then test in Godot whether interrupting a voiced lectern is visible and fair against a Seeker that backs off to about 8 m. The probe also measures the frame coupling. It decides whether the lead design is viable.
5. **If the probe fails or the owner rules against the solo standard:** switch to P2 (Keeping the Lamps) and keep the lamp purpose.
6. **P3 and the cross-Saga answer** remain later directions. Neither is needed for the first realization.

## 13. Limits and corrections

**Limits**
- Read-only against Atlas Midgard at `6aa20c8e`. No Atlas file was changed. The local feature-branch checkout was not used.
- Not accepted product intent. No balance, playtest, Godot runtime, accessibility or player evidence. The paper walkthrough establishes none of these.
- Runtime claims come from reading code, not from running it. Smoke tests were not run.
- The Echo Chorus transformed pack compositions are not fully traced.

**Corrections from the first draft**
- The Echo Chorus first clear cannot be recorded at `6aa20c8e` (section 0.1). The first draft treated it as a working precondition. Repair needs three changes, not one.
- The Veil Guard lure was false: area strikes damage only party actors. The lure is dropped as an answer.
- The first draft's phase compositions were wrong: they were labelled as Choir and Scriptorium wings but matched neither, and Phase II exceeded wing size. Both phases are now new compositions with two lecterns and at most three enemies.
- The Echo Seeker was described as holding about 8 m and closing to 2.2 m. It backs off below about 7.2 m. Shield Bash and Repulse do not reach a Seeker that keeps its distance.
- The strike does record its source (`enemy_actor.gd:448`). The first draft said no link existed. What is missing is the reverse handle and cancellation.
- Seekers were treated as bound to places. They chase the nearest party member and need a binding rule (R7).
- Two party members holding both lecterns answered the whole phase with no strike. The one-hold constraint removes that, at the cost of a solo-standard question.
- The first draft let both lecterns gather at phase start, leaving no window for holds. A rest interval is added.
- The first draft's "every answer uses existing Job grammar" was wrong. Eira's Forecast, Sigrid's Intervention Window and the Guard place-anchor are design text.
- The failure replay needs new recording. It is not presentation over existing telemetry.
- The per-Saga History precedent was a milestone row, not a History. It is withdrawn. Canon lists "Pinnacle progression" as not yet justified, which is a canon conflict the owner must rule on.
- The completion route must be a dedicated transactional `ProgressionService` operation, not `record_encounter_completed`, and not an out-of-band record.
- Canon's presentation rule forbids an ordinary-run light. The return is now an Atlas-flow surface.
- The Acolyte Cleanse targets one combatant, not the party.
- Several citations were misread. `failure-recovery-and-difficulty.md:237` says reward authority does not scale with the difficulty step; the first draft inverted it. `endgame-atlas-bounded-difficulty.md:29` is a Package 32 constraint. `endgame-atlas.md:69` concerns stable geography. The cross-Saga claim had cited "What is not generalized", which names no cross-Saga item.
- The tones contradicted each other. The first tone is at the end of Phase I, and the second ends the encounter.

**Operations that changed the design** (for the owner and the Atlas agent)
- Reading the runtime before designing a mechanic changed the lead design. The strike already records its source, so the design builds on that link. Seekers move and back off, so the design needs a binding.
- A design review found a dominance defect: two-body holds answer a phase with no strike. The fix creates a solo-standard question. The owner decides it, not the design.
- Checking the canon for each owner decision found three places where the provisional decision was honored in form but not in canon: the History (a canon-excluded "Pinnacle progression"), the failure return and the reading of in-run progression.

No canon, ADR, skill or ontology was edited.
