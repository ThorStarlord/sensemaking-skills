# Atlas Midgard: the Pinnacle as embodied mastery (prospective, revision 2, 2026-12-05)

> **Superseded by revision 3** (`docs/normal-use/2026-12-05-atlas-pinnacle-embodied-mastery-r3.md`). Revision 2 assumed a companion could be placed by Hold and that the farthest party member would be the Guardian. The pinned code freezes every AI companion in place, and no per-companion command exists. Keep this file as the record of how the design changed; do not implement it.

**For:** the Atlas Midgard product-development agent and owner. **Prospective design, not accepted product intent.** It replaces the revision-1 lead (holds and interrupts under a one-hold rule) with a realization the revision-1 analysis had not tested, and it records what remains unresolved.

**Claim ceiling.** Read-only analysis of Atlas Midgard at pinned revision `6aa20c8e` (`H:/GithubRepositories/atlas-midgard`). Atlas was not modified. Labels:
- **VERIFIED**: read at `6aa20c8e` by a path or search (listed in section 3 and section 13).
- **RUNTIME**: what the code does at the pin. Read, not run.
- **SOURCE**: canon text at the pin.
- **INFERRED**: reasoning from VERIFIED or RUNTIME facts. Timings are arithmetic, not measured.
- **PROPOSED**: this design. Nothing here is implemented, balanced, playtested or accessibility-tested. A paper walkthrough establishes none of these.

## 0. Summary

- **Purpose, restated.** Embodied mastery of the Archive's rule: the Archive chooses a place, waits, and speaks there. The player comes to use that rule in the fight. Holding and interrupting are candidate realizations, not the purpose.
- **Lead realization (revision 2).** *The Answered Echo* (candidate B below). A voice lands where the farthest party member stood at its decision. If it lands on an empty sounding stone, the stone sounds a line of the Archive's recitation. The player's understanding is used by standing on the stone at the decision and leaving before the strike resolves. No strike is cancelled and no world object is activated by existing code. The stone and answer rules are new.
- **What changed from revision 1, and why.** Four corrections change conclusions:
  1. *Solo does not mean companion-free.* Canon's three-seat model has one human seat and two AI companions. The pinned Silent Archive scene places Sigrid and Eira in the party, following by default (`silent_archive.tscn`, companion nodes). Revision 1's companion-free solo rows were wrong.
  2. *The Seeker is reachable with a timing margin, not an impossibility.* A Vanguard closes on a backing Seeker by about 2.65 m/s (VERIFIED speeds, section 3). That reaches Shield Bash range from 7.2 m in about 1.9 s, against a gather-plus-telegraph window of about 2.6 s (PROPOSED gather). Revision 1's "cannot reach" was overstated.
  3. *Several runtime facts the designs depend on are false at the pin:* downed party members stay targetable; Ward on self is not chosen while allies are in range; Vault and evade do not clear a strike's 1.8 m radius from its centre; an interrupt can be wasted by a blocked line of fire, and its cost is committed before the hit.
  4. *Saga travel is not gated by Atlas at the pin* (`saga_travel_area.gd`, section 3). Canon says ordinary travel is unavailable during Atlas. The gap exists regardless of the Pinnacle.

## 1. Blocking precondition and owner decisions

**Blocking precondition (Atlas-owner decision, outside this design).** The Echo Chorus first-clear path is not wired at the pin. The autoload is absent (canon names `EndgameAtlasSession`, the consumer looks up `/root/EndgameAtlas`, and neither is registered). `ProgressionService.record_atlas_corruption_completed` is called at `endgame_atlas_session.gd:192` and is not defined. Five smoke tests call that method. Repair requires three changes: the autoload, the operation and the completion wiring. See `docs/normal-use/2026-12-05-atlas-pinnacle-receiving-handoff.md`.

**Owner decisions this design needs (all PROPOSED, none ratified):**

| # | Decision | Why it matters |
| --- | --- | --- |
| D1 | Accept the restated purpose (section 2). | Sets what counts as the Pinnacle's accomplishment. |
| D2 | Select candidate B (The Answered Echo) as the lead for prospective development, with P2 as fallback. | Sets the realization. |
| D3 | Whether a downed party member may be a Seeker's target. Revision 2 requires it not to be. | Runtime change in ordinary Seeker targeting too (section 11). |
| D4 | Whether AI companions count as the "farthest member" for stone sounding. Revision 2 assumes yes, and relies on the Hold command to place them. | Decides whether solo is credible without a companion-free mode. |
| D5 | Whether a body standing on a stone when a voice resolves is hit (revision 2 says yes, so answering requires stepping off). | Decides whether standing is free absorption. |
| D6 | The History: `history.atlas.silent_archive.pinnacle`. Canon lists "Pinnacle progression" among things two examples do not justify (`docs/decisions/endgame-atlas-two-corruption-generalization.md`, "What is not generalized"). | A canon conflict, not a detail. |
| D7 | Failure returns to ordinary context; retry starts fresh; no entry fee; no durable Hearth damage. | Canon leaves failure return open (`docs/systems/failure-recovery-and-difficulty.md:145`). |
| D8 | Whether per-voice provenance is stored (default: session-only). | A durable scoreboard risk. |
| D9 | Whether Atlas's ordinary-travel block (section 3) is enforced during the Pinnacle, and whether it is fixed as a general Atlas gap. | Existing gap, not a Pinnacle-only one. |

## 2. Purpose, meanings and the constraint distinction

**Exact meanings (PROPOSED).**
- **Voiced**: a lectern is in its voicing state, from gather start until its strike resolves or is cancelled.
- **Held**: a party member stands on a resting lectern for the establish time. The lectern's next voice does not begin while it stands. A hold cancels nothing.
- **Interrupted**: a voiced strike is cancelled by a party action before it resolves. Only casts are cancelled today (RUNTIME `enemy_actor.gd:152-166`); a Seeker's strike is not a cast, so it needs new code.
- **Answered-now**: a lectern's answer holds only while a condition stands (for example a hold that lapses when the holder leaves).
- **Answered-for-phase**: a lectern's answer persists until the phase ends.
- **Phase-complete**: both lecterns are answered-for-phase.

**Two constraints the revision-1 rule R4 conflated (the distinction the brief asked for).**
- *One-held-at-a-time* is a concurrency rule: at most one lectern is being stood on at any instant.
- *One-hold-answer-per-phase* is a count rule: at most one lectern may be answered by a hold in the whole phase.

**Result (INFERRED from revision-1 rules R2 to R5).** Hold-based designs cannot satisfy both dominance removal and solo credibility, for either hold variant:
- *Presence-required holds (revision-1 Variant A).* Phase-complete needs both lecterns answered at once. A single body on one lectern cannot do that, so solo needs an interrupt.
- *Persistent holds (Variant B) with only the concurrency rule.* A body answers lectern A, walks to B and answers B. Two bodies can answer both lecterns in seconds without any strike. That is the dominance defect the rule was meant to remove.
- *Persistent holds with the count rule.* Holds answer at most one lectern, so the other needs an interrupt. The solo problem returns.

So no tuning of the hold constraints resolves the tension. The resolution needs a different realization of the answer. (Section 4 explores alternatives.)

## 3. Verified ground at the pin

- **Seeker movement.** Echo Seeker move speed 3.8 (VERIFIED `game/scripts/content/encounter_catalog.gd:71`). Its desired range is 8.0 m. It moves in when more than 8.6 m away, and backs off below 7.2 m at 0.75 of its speed (VERIFIED `game/scripts/runtime/enemy_actor.gd:373-387`). It holds still between 7.2 and 8.6 m.
- **Player speed.** 5.5 m/s (VERIFIED `game/scripts/player_controller.gd:4`).
- **Seeker decision and strike.** The Seeker targets the party actor farthest from its own position at decision (VERIFIED `enemy_actor.gd:213-216`; `_farthest_party_actor` at 498-509 measures from the enemy). The strike spawns at that actor's position with radius 1.8 m, delay 1.1 s and damage 15 (VERIFIED 213-216, spawn 443-450). `strike.source_actor = self` is set (VERIFIED 448).
- **Strike resolution.** Only party actors within the radius at resolution are damaged (VERIFIED `game/scripts/runtime/area_strike.gd:40-51`). A member who has stepped out of the radius is not hit.
- **Targeting filters.** Downed party members are not excluded: the group `party_actor` persists, and the farthest-member loop filters no health (VERIFIED `enemy_actor.gd:498-509`; `companion_proxy.tscn` group membership).
- **Companions.** `silent_archive.tscn` instances Sigrid (formation offset (-2, 0, 1.6)) and Eira (formation offset (2, 0, 1.6)). Companions default to FOLLOW with AI enabled (VERIFIED `companion_controller.gd:30-34`). Party commands exist: follow and hold (VERIFIED `party_controller.gd:44-47`).
- **Canon seats.** Standard expedition combat uses three active character seats. Each human controls exactly one seat, and the remaining seats are AI-controlled (SOURCE `docs/decisions/party-and-companion-model.md:7, 124-127`). Solo access "without solo-only combat design" is goal 1 (SOURCE `:42-44`). Canon lists as failure conditions for this model: companions creating excessive AI noise for solo players, companion commands needing near-constant micromanagement, and solo encounters needing fundamentally different mechanics (SOURCE `:143-152`). Revision 2's reliance on companion Hold placement is therefore a canon risk, not a neutral choice (section 11).
- **Reach.** Shield Bash 2.2 m (VERIFIED `prototype_catalog.gd:223`); Repulse 4.0 m (VERIFIED `prototype_catalog.gd:231`); Disrupting Arrow 16 m, interrupt power 60 (VERIFIED `prototype_catalog.gd:236`).
- **Interrupt mechanics.** The attack ray returns the first collider (VERIFIED `player_controller.gd:133-136`). Ability costs are committed before the hit is applied (VERIFIED `ability_executor.gd:45`, applied at 49-54). Companions do not implement `receive_ability_hit` (VERIFIED by search).
- **Evade.** Costs 25 stamina (VERIFIED `player_controller.gd:7`).
- **Ward.** Targets the lowest-health-ratio candidate in range, and self only on a tie (VERIFIED `player_controller.gd:126-158`, `_support_target`). The Ward on self is therefore not an answer route in a party.
- **Hushed.** MAJOR, cleanseable, 7.0 s, stamina regen 0.30 (VERIFIED `encounter_catalog.gd:40-48`).
- **Guard.** Damage multipliers depend on style (VERIFIED `player_controller.gd:241-246`).
- **Bastion.** A Vanguard discipline; its controller `game/scripts/runtime/vanguard_variant_controller.gd` applies a damage multiplier (verified by the critic at line 78; value not re-checked here).
- **Travel gate.** `saga_travel_area.gd:62-74` checks Chronos and Hearth service only. No Atlas check (VERIFIED by the critic; `hearth_service_area.gd` has no Atlas reference).
- **Progression.** `ProgressionService.record_encounter_completed` grants gold and materials and restores a Hearth domain (VERIFIED `progression_service.gd:63-92`).

## 4. Candidate realizations

Five architectures were developed and checked against the pinned facts. Each is materially different in its action economy; none is a relabelling of holds versus interrupts.

| Candidate | Core answer | Solo credibility, given section 3 | Blocker |
| --- | --- | --- | --- |
| **A. Keeping the Lamps (P2)** | Keep three lamps lit by tending them. | Tending keeps the solo body busy; the Bastion's own echo extinguishes its lamp unless a rule exempts it. | Needs an exemption rule; weaker understanding link. Fallback. |
| **B. The Answered Echo (P4), lead** | Make the voice land on an empty stone under the farthest member's position at decision. | Each answer is a placement and a step-off. A solo body moves between stones on the gather cycle. Needs the living-member and companion-placement rules. | New stone and answer code; a targeting filter. |
| **C. Open Hold, Priced by Drain** | Holds with a stamina drain, no lock. | Revision-1 Variant A (presence-required) makes a solo phase need an interrupt. Persistent holds (Variant B) make dominance cheap. The drain value is unset. | Drain value; still a hold-based answer. |
| **D. The Heard Voice (endurance)** | A voice is answered by surviving it braced. | Guard works for the Vanguard only; a Ward on self fails in a party; the Ranger cannot brace. | Fails the Ranger route. |
| **E. The Listening Place (presence)** | A lectern voices only while a listener is within radius L. | Solo listening is credible if the leash is tight. Depends on untuned values and the Bastion's reach. | Leash, radius and listening rule are new and untuned. |

**Why B leads.** It answers the purpose most directly: the player uses the rule (where the voice lands) instead of cancelling or surviving it. It removes the interrupt from the critical path. Every Job can answer by walking onto a stone at the decision and leaving. It keeps interrupts as an optional, reach-limited route rather than the binding one. Its blockers are concrete and checkable (section 11). A, C, D and E remain as alternatives if B fails the paper test.

## 5. Lead candidate: The Answered Echo, rules

- **R1 (existing).** A voice targets the party member farthest from its Seeker at decision, and lands at that member's stored position after 1.1 s (VERIFIED section 3).
- **R2 (existing).** Only bodies within 1.8 m of the stored position at resolution are damaged (VERIFIED section 3).
- **R3 (new, authored).** Each lectern has one fixed sounding stone, placed so that a body standing on it is the farthest eligible party member from that lectern's Seeker at decision. Authoring constraint, checked on paper and then in the scene.
- **R4 (new).** A voice resolves at its stone. If no body is within 1.8 m of the stone centre at resolution, the stone sounds, and that lectern gains one answer. If a body is within the radius, that body is hit (R2) and nothing sounds.
- **R5 (new, PROPOSED N = 3).** A lectern needs three answers per phase. Phase-complete when both lecterns reach three. The first tone marks the end of Phase I; the second tone ends the encounter.
- **R6 (new, PROPOSED times).** After a voice resolves, a lectern rests 4.0 s, gathers light for 1.5 s, then decides. The gather light is the cue.
- **R7 (new, PROPOSED value).** Each Seeker stays within a leash of its lectern, so stone geometry is stable.
- **R8 (new, optional).** An interrupt during gather or telegraph cancels that voice. It sounds no stone and does not count as an answer. It is an alternative route for a Job with reach, not the only route. Whether interrupts should count is an owner decision (D2).
- **R9 (new, required).** The farthest-member selection excludes downed party members. Without this, a downed member is a trap that a stone cannot answer. This also changes ordinary Seeker targeting (D3).
- **R10 (new).** A body must step out of the 1.8 m radius during the telegraph to avoid being hit. Vault and evade do not reliably clear the radius from the stone centre (INFERRED: Vault about 0.94 m, evade about 1.47 m of displacement, against 1.8 m). Walking covers about 6 m in 1.1 s. The step-off is a walk, and a standing body is hit (D5).

**Why there is no dominance route under R4.** One body is the farthest member from a given Seeker at a given instant, so only one body can sound a given stone at a given decision. A body that stands still is hit and gets no answer. Standing buys damage and nothing else.

## 6. Walkthrough (paper, one veteran, one failed attempt, one successful retry)

**Premise.** The veteran has cleared Echo Chorus (blocked at the pin; section 1) and knows in ordinary play that the Archive's strikes land where the farthest member stood. The veteran has a Job at developed stage. Two AI companions are present by default (canon three-seat model). (PROPOSED)

1. **Entry and anticipation.** At the Convergence Ground, a pre-entry lectern offers the Pinnacle and states the owner's terms in plain words: no entry cost, a fresh attempt on failure, one History on success. It does not state the rule. A pale light, the Echo Chorus presentation colour (VERIFIED `endgame_atlas_catalog.gd`, `presentation_light_color`), rests on two lecterns.
2. **Initial presentation.** Phase I opens with two Echo Seekers at the far ends of the paths. Each lectern rests 3.0 s (PROPOSED opening), then gathers.
3. **Understandable, incomplete first reading.** The veteran reads the strike as chasing the party and tries to kite. The strike does track the farthest member, which is partly right. The incomplete part is that the veteran is treated as the only target. Sigrid, standing behind-left by formation, can be the farthest member from a Seeker, so the strike lands on her. Kiting then answers nothing.
4. **Legible observations.** (a) The gather light comes 1.5 s before each decision (R6). (b) The telegraph follows the decision by 1.1 s and lands at the stored point (R1). (c) A strike that lands on bare stone sounds a ring (R4). (d) A body caught on a stone is hit and nothing sounds. (e) The farthest member, not the veteran, is the target when a companion is farther away.
5. **Discovery.** The veteran notices that the strikes that sound are the ones that land on the stone, and that the stone is the spot where the farthest member stood. The discovery is the placement rule, and it can be used.
6. **Changed action.** Before a decision the veteran stands on the stone with a companion held nearer the Seeker (Hold command, VERIFIED `party_controller.gd:46`). At the decision the veteran is the farthest eligible member and sounds the stone by stepping off during the telegraph. The action changes from avoiding the strike to placing it.
7. **Build responses.** See section 8.
8. **Consequences.** Each sounded stone answers its lectern. Failing to sound leaves the strikes coming. In Phase II the Silence Husher applies Hushed (7.0 s, stamina regen 0.30) to its current target, so stamina spent on stepping and evading is harder to recover.
9. **Solo path.** One human seat plus two AI companions. The veteran holds one companion nearer each Seeker, walks to stone A for A's decision, steps off, then walks to stone B for B's decision. Whether the companions remain where held during combat is unverified (section 11).
10. **Party coordination.** Three seats cooperate: one seat stands on the stone while the others are held nearer each Seeker. Coordination is spatial, not access. Companion contributions are recognition only (section 8).
11. **Informative failure.** If a body is caught on a stone, the replay shows which lectern decided, which member was the farthest, where the strike landed, who was hit, and that nothing sounded. Recording at gather, decision, landing and sounding is new: existing telemetry covers casts only (RUNTIME `enemy_actor.gd:156-166`; Seeker strikes emit no event at `:213-217`).
12. **Retry.** A fresh attempt starts with both lecterns cold and no stones sounded. Nothing carries forward. Retry costs time, not a fee (D7).
13. **Accomplishment and biographical recognition.** When both lecterns reach three answers, the second tone sounds and the attempt ends. One History is written by a dedicated transactional ProgressionService operation, not `record_encounter_completed` (which grants gold and restores a Hearth domain, VERIFIED `progression_service.gd:84-92`). Per-voice provenance is session-only by default (D8). No Focus, Memory or Hearth change is written.
14. **Replay value.** Placement depends on the party's positions and the Seekers' leash. Different Jobs reach the same stones by different routes. A second attempt changes which companion is held where, and therefore which voice lands where.

## 7. Shared accomplishment, common actions, Job advantages, tactics and intensity

| Dimension | Content |
| --- | --- |
| **Shared accomplishment** | The party speaks the recitation back to the Archive, one line per answer. Completion is the Pinnacle's accomplishment and its single History. |
| **Common action possibilities** | Every Job can: walk to a stone before a decision; step off during the telegraph; hold a companion's position with Hold; interrupt if it has an interrupt in its kit (optional, R8). |
| **Job advantages** | Ranger: Disrupting Arrow cancels from 16 m (R8), a second route rather than a required one. Vanguard: Guard reduces damage if caught on a stone (VERIFIED `player_controller.gd:241-246`). Acolyte: Repulse reaches 4.0 m, reaching a Seeker faster than Shield Bash (INFERRED from the speed arithmetic, section 3). Cleanse removes one status (VERIFIED `ability_executor.gd:139-143`). |
| **Tactical approaches** | Pre-placement (stand on the stone before the gather ends), held-companion placement, interrupt-based cancel, and stepping off without leaving the party's formation. |
| **Optional companion contributions** | Companions are AI in the default solo party. They may be held to shape the snapshot. Their contribution is recognition in the History text, not access or eligibility (SOURCE `party-and-companion-model.md`, goal 1; the three-seat model). |
| **Activity intensity** | Six answers per phase at the PROPOSED N = 3, two lecterns, one step-off each, plus placement. Roughly one placement and one step-off per 6.6 s cycle per lectern (INFERRED). The Bastion can pre-place and hold position; its activity is lower, but not zero. |

## 8. Persona examples (solo and cooperating), with dependencies

Each example states the decision, the cost, and what it depends on. "Solo" means one human seat with two AI companions, by canon.

- **Solo Vanguard (active).** *Decision:* which companion to hold nearer which Seeker, and when to walk to each stone. *Cost:* stamina for walking is free, but a missed placement is a hit. *Depends on:* companion Hold behaviour (unverified), and R9 (downed-member filter). Step-off is a walk, not evade (R10).
- **Low-activity Bastion (Vanguard discipline).** *Decision:* which two spots to hold, with companions placed so the Bastion is the farthest member from each Seeker at decision. *Cost:* fewer moves, but it must still step off six times per phase, so standing still is not enough. *Depends on:* the Bastion discipline (VERIFIED `player_controller.gd:382, 419`); Guard reduces damage from a mistimed hit (VERIFIED `player_controller.gd:241-246`); whether the Bastion can hold two positions with companions around it.
- **Solo Ranger.** *Decision:* whether to answer by stone (walk, step off) or to cancel a voice from 16 m with Disrupting Arrow (R8). *Cost:* a cancel costs stamina and cooldown, and the arrow can be blocked by a companion on the line (VERIFIED `player_controller.gd:133-136`; cost committed before the hit, `ability_executor.gd:45`). *Depends on:* the line-of-fire rule (new), a commit-after-hit fix (new), and companion placement, as for the Vanguard.
- **Solo Acolyte.** *Decision:* walk to stones, or cancel with Repulse at 4.0 m (faster to reach than Shield Bash). *Cost:* Ward on self is not a route in a party (VERIFIED `player_controller.gd:126-158`), so the Acolyte has no self-cover for a mistimed placement; a missed step-off is a plain hit. *Depends on:* the same placement and R9 as the others. Cleanse can clear Hushed from one target during Phase II.
- **Cooperating party (three seats; human seats may replace companions by canon).** *Decision:* who stands on which stone at which decision, and who holds a companion. *Cost:* coordination, and no answer if two bodies are the farthest from the same Seeker. *Depends on:* the snapshot rule per Seeker (VERIFIED `_farthest_party_actor` measures from the enemy). Companions contribute recognition text only.

**Limit of these examples.** None is played. Each depends on companion Hold behaviour in combat, which is unverified, and on the stone authoring. Solo credibility is therefore conditional on those, and is not established.

## 9. Nine-question assessment of the lead candidate (INFERRED; not player evidence)

1. *Deepens mastery of a familiar place?* Yes, if the placement rule is discovered in play.
2. *Preserves the long-lived hero?* Yes. Failure costs time, not progress or biography.
3. *Avoids replaying ordinary Saga progression?* Yes. The Convergence and existing units are reused.
4. *Creates a meaningful responsibility rather than generic inflation?* Yes, conditional on R9 and on companion Hold behaviour.
5. *Needs shared authority or can it remain authored?* Partly. A canonical pack, the History (a canon conflict), the stone authoring and R9 are needed.
6. *Avoids a second gear treadmill?* Yes. No equipment is required or rewarded.
7. *Failure remains informative?* Only if the new recording and replay are built.
8. *Presentation preserves readable beautiful transformation?* Unverified.
9. *Belongs in Atlas rather than ordinary play?* Yes, if the Atlas travel block is enforced (D9).

## 10. Alternatives, kept as options

- **P2 (Keeping the Lamps).** The fallback if B fails the paper test. It keeps the stewardship purpose and is friendlier to low activity, but its mastery is closer to defence.
- **C (Open Hold, Priced by Drain).** Keeps revision-1's identity. It needs a drain value and still has the dominance and solo tensions of section 2.
- **D (The Heard Voice).** Strong for the Vanguard. Fails the Ranger, and a Ward on self is not a route in a party.
- **E (The Listening Place).** Closest to "the Archive waits". Depends on untuned leash and radius values.
- **Cross-Saga answer** (lecterns in the Causeway and the Archive together). Strategically valuable and not authorized. Canon does not name it as a generalization.

## 11. Runtime change list and unverified list

**New runtime, bounded to the Pinnacle unless marked:**
1. Sounding-stone state, with the absorb branch at resolution (R4).
2. Lectern voice state and cycle (R6), and the per-phase answer count (R5).
3. Leash for each Seeker (R7).
4. Dedicated, transactional ProgressionService operation for the History. Not `record_encounter_completed`.
5. Failure recording at gather, decision, landing and sounding, and the replay (section 6, step 11).
6. **Ordinary-game change:** exclude downed party members from `_farthest_party_actor` (R9). This affects ordinary Seeker targeting and needs owner ruling (D3).
7. **Interrupt fix:** a line-of-fire check and commit-after-hit for interrupt abilities (R8). Ordinary-game effect unassessed.
8. **Atlas gap:** enforce Atlas's ordinary-travel block during the Pinnacle (or fix it generally, D9).
9. The Echo Chorus repair (section 1), as a blocking precondition.

**Unverified (must be checked before any implementation):**
- Whether a held AI companion stays where held during combat, and whether it steps out of strikes.
- Whether the stone geometry can satisfy "farthest eligible member from each Seeker" in the scene, with companions present.
- Whether Atlas players can walk between the two stones within a gather window.
- The stone and leash values, N, the rest, gather and establish times (all PROPOSED).
- Companion combat tactics, including whether an AI companion interrupts a voice on its own (which would answer a lectern without the player).
- Health totals for the player and Seekers, so survival is not established.
- Frame coupling between decision (`_physics_process`) and strike resolution (`_process`). Not checked.
- Whether the Bastion's damage value (0.72) at `vanguard_variant_controller.gd:78` is current (verified by the critic, not re-checked here).
- Whether repeated Hold-command placement during a Pinnacle is a micromanagement burden (canon failure condition, `party-and-companion-model.md:143-152`). Not measured; a playtest question, not a runtime one.

## 12. Trajectory

This is not an implementation authorization.
1. **Atlas-owner decision:** repair the Echo Chorus first-clear path (section 1). Blocking for any runtime probe.
2. **Owner rulings** D1 to D9, starting with D2 (lead candidate) and D4 (whether companions count as the farthest member), since they decide the solo standard.
3. **Paper playtest** by a reader who is not the author, given the Silent Archive canon and this walkthrough. Ask them to predict the first failure, the sounding rule, and the Hold use. A failed prediction is a readability failure, to be revised before any prototype.
4. **Only if the owner authorizes a bounded probe:** implement R3 to R5 and R9 for one lectern pair in a branch, then test in Godot whether a sounding stone is visible, fair and reachable with companions present.
5. **If the paper test or probe fails:** switch to P2 and keep the stewardship purpose.

## 13. Limits and corrections

**Limits.** Read-only against Atlas at `6aa20c8e`; Atlas was not modified. No Godot run. No balance, playtest, accessibility or player evidence. The paper walkthrough establishes none of these.

**Revision 2 corrections (what changed and why).**
- *Solo premise.* Revision 1 treated solo as companion-free. Canon's three-seat model and the Silent Archive scene (companions instanced and following by default) show that solo means one human seat with AI companions. Every solo row now depends on companion behaviour, which is unverified.
- *Reach.* Revision 1 said Shield Bash and Repulse "cannot reach" a backing Seeker. Pursuit arithmetic (player 5.5 m/s minus backing Seeker 2.85 m/s gives 2.65 m/s closing) shows a timing margin of about 0.4 s against a 2.6 s window, not an impossibility. The critic verified the arithmetic; collision and acceleration are not modelled.
- *Acolyte versus Vanguard.* Revision 1 called the Acolyte "tighter". The Acolyte's Repulse (4.0 m) reaches a backing Seeker faster (about 1.2 s against about 1.9 s for Shield Bash), so the Acolyte is the faster of the two.
- *Ward.* Revision 1 gave a Ward-on-self route. It is not chosen in a party (VERIFIED `player_controller.gd:126-158`).
- *Vault and evade.* Revision 1 used them as step-offs. They do not reliably clear the 1.8 m radius from the stone centre (R10).
- *Downed members.* Revision 1 listed this as unverified. Verified: downed members are not excluded (section 3).
- *Interrupts.* Revision 1 treated interrupts as reliable. A blocked line of fire wastes the cost, and the cost is committed before the hit (VERIFIED `player_controller.gd:133-136`, `ability_executor.gd:45`).
- *Saga travel.* Revision 1 treated the Atlas travel block as unverified. Verified: `saga_travel_area.gd:62-74` checks Chronos and Hearth only.
- *Canon citations.* `party-and-companion-model.md:44` is one of five goals the model is intended to test (SOURCE `:42-44`), not a general solo rule. `dual-speed-and-playtest.md:44` is an expected result of its Bastion section (`:28-44`), not a general low-activity rule. Revision 1 overgeneralised both.
- *Path and citation errors in revision 1.* `game/scripts/runtime/vanguard_variant_controller.gd` exists (the directory is `game/scripts/runtime/`). Guard style multipliers are at `game/scripts/player_controller.gd:241-246`, not `:240-246`. Revision 1 said the Guard multiplier is applied "not `combatant.gd:47-53`"; the critic verified it is applied at `combatant.gd:52`, so that statement was wrong. The Acolyte Ward values in an earlier draft ("barrier 28 for 6 s") were not confirmed and are removed.
- *Evidence status.* Revision 1 said a runtime fact was "observed in play". It was read from code, not run.
- *Reframing attribution.* Revision 1 described the one-held-at-a-time versus one-hold-per-phase distinction as the owner's. It is the distinction the mission brief requested. Section 2 states the analysis without attributing it to an owner ruling.
- *The reframing's conclusion.* Revision 1's claim that the design's hold rules were the only option was incomplete. Section 4 tests alternatives, and section 2 states why hold-only designs do not resolve the tension.

**Operations that changed the design** (for the owner and the Atlas agent): reading the runtime before designing changed the lead realization. Checking canon for the solo premise changed what "solo" means. A critic pass against the pinned sources found the errors listed above.

No canon, ADR, skill or ontology was edited.
