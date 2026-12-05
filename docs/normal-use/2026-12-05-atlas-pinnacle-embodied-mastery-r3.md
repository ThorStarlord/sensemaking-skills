# Atlas Midgard: the Pinnacle as embodied mastery (revision 3, prospective, 2026-12-05)

**For:** the Atlas Midgard product-development agent and owner. **Prospective design, not accepted product intent.** Supersedes revision 2 (`docs/normal-use/2026-12-04-atlas-pinnacle-embodied-mastery.md`). Revision 2 relied on companion placement that the pinned code does not provide; section 12 lists every change.

**Claim ceiling.** Read-only analysis of Atlas Midgard at pinned revision `6aa20c8e`. Atlas was not modified. Labels:
- **VERIFIED**: read at `6aa20c8e` by a path or search.
- **RUNTIME**: what the code does at the pin. Read, not run.
- **SOURCE**: canon text at the pin.
- **INFERRED**: arithmetic or reasoning from VERIFIED facts. Timings are not measured.
- **PROPOSED**: this design. Nothing here is implemented, balanced, playtested or accessibility-tested. A single paper walkthrough by a non-author establishes readability and predicted failures only (section 8).
- **UNVERIFIED**: a question the code read did not settle.

## 0. Summary

- **Purpose (unchanged).** The Guardian learns the Archive's rule and uses it to accomplish something. The Archive chooses a place, waits and speaks there.
- **The rule to learn.** *The voice lands where the Guardian stood when the Archive chose.* A voice that lands on a sounding stone's centre sounds one line of the recitation, provided no Guardian body is still within reach of the landing. The Guardian answers by standing on the stone at the choice and leaving before the voice lands.
- **Lead realization.** *The Answered Echo, Chosen form* (this revision). The voice targets a designated human seat, the **Chosen**, not the farthest party member. Companions are never targets, never block a sounding, and no companion command is part of the design.
- **Developing recitation.** Three stages change what the Guardian must understand or do: **Discovery** (where the voice lands), **Adaptation** (route and cadence), **Synthesis** (compressed cadence under Hushed). Counts are pacing, not the design.
- **Companions.** Ordinary Follow, challenge and support behaviour is unchanged. It contributes protection and pressure relief (section 9). It never decides an answer.

## 1. Blocking conditions and decisions

**Blocking for any runtime probe (not for paper design).** The Echo Chorus first-clear path is not wired at the pin (`docs/normal-use/2026-12-05-atlas-pinnacle-receiving-handoff.md`, section 1). The owner has directed that its restoration proceed as a separate authorized Atlas responsibility. The paper design does not depend on it.

**Taken in this revision (PROPOSED, reversible, decided here because the repository answers them):**

| # | Decision | Basis |
| --- | --- | --- |
| T1 | Lead realization is The Answered Echo, Chosen form. P2 Keeping the Lamps is the fallback, and it is not abandoned. | Owner selection in the mission. Alternatives A, C, D, E remain as options (section 10). |
| T2 | Pinnacle voices target the lectern's **Chosen** seat, not the farthest party member. | Companion positions cannot be set individually at the pin (section 3). Pinnacle-only, so the global `_farthest_party_actor` and downed filters need no change. |
| T3 | Companions are never Chosen, never block a sounding, and receive no Pinnacle-specific commands. No Hold is used. | Hold freezes every AI companion in place, so no companion can be positioned for an answer. Canon's companion-micromanagement failure condition (section 3). |
| T4 | One authored cadence for both lecterns. No independent lectern timers. | Removes competing windows and simultaneous decisions by construction. |
| T5 | Interrupts are optional pressure management and never an answer. | Owner direction. The Echo voice is not a cast, so cancelling it needs new code (section 5, C9). |
| T6 | Failure returns to ordinary context. Retry is fresh, with no entry fee and no Hearth damage. | Canon leaves failure return open (`docs/systems/failure-recovery-and-difficulty.md:145`). Revision 2 D7. |
| T7 | Per-voice provenance is session-only. | Avoids a durable scoreboard. Revision 2 D8. |
| T8 | Pinnacle Seekers take no damage, so defeating a Seeker cannot become a second way to answer. | A kill route would bypass the rule. Owner may reverse (O2). |
| T9 | Companion intents never cancel a Pinnacle voice. A voice must not report `is_interruptible_cast_active()` as true. | Companion tank and damage intents interrupt any hostile that reports true (VERIFIED `companion_controller.gd:298, 337, 393`). Otherwise a companion decides an answer. Found by the walkthrough (section 8.1). |
| T10 | No time limit on a phase. Missed decisions consume no line. The fail state is ordinary party defeat. | Revision 3 said nothing on either. Found by the walkthrough. A playtest question, not a settled rule. |

**Owner rulings still required (not decided here):**

| # | Ruling | Why it is the owner's |
| --- | --- | --- |
| O1 | The History identifier `history.atlas.silent_archive.pinnacle`, against canon's exclusion of "Pinnacle progression" (`docs/decisions/endgame-atlas-two-corruption-generalization.md`, "What is not generalized"). | A canon conflict, not a detail. Blocks only the History record. |
| O2 | Whether Pinnacle Seekers may be damaged (reversal of T8). | Changes which actions count. |
| O3 | Whether Atlas's ordinary-travel block (section 3) is enforced during the Pinnacle or fixed generally. | An existing Atlas gap (`saga_travel_area.gd`), not a Pinnacle-only one. |
| O4 | Whether each lectern's Chosen is fixed at entry or reassigned at each cycle start (section 5, C1). | Touches encounter ownership in co-op. |

## 2. What is learned, and what is accomplished

**The rule the Guardian should be able to state after Discovery:** "The Archive speaks where I stood when it chose." Two corollaries follow from the landing outcomes (section 5, C4):
- a voice on a stone's centre speaks the line;
- a voice that lands near the stone rings dully and speaks nothing;
- a voice that finds the Guardian still in reach hits the Guardian, and speaks nothing.

**Accomplishment.** Each line of the recitation is a place the Guardian made the Archive speak. The recitation is shared: the party speaks it together. Its lines are differentiated: each lectern's line is spoken by the Chosen seat that stood there. The Pinnacle's single History records the completed recitation.

## 3. Verified ground at the pin

**Party membership and targeting.**
- The player joins `party_actor` (VERIFIED `game/scripts/player_controller.gd:28`).
- Companions join `party_actor` through their scene groups (VERIFIED `game/actors/companion_proxy.tscn:20`, `groups=["party_companion", "party_actor"]`).
- A Seeker's movement target is the nearest party actor (VERIFIED `game/scripts/runtime/enemy_actor.gd:70`).
- A Seeker's strike targets the farthest party actor from the Seeker at decision, and lands at that actor's stored position after 1.1 s (VERIFIED `enemy_actor.gd:213-216`, `_farthest_party_actor` at 498-509). **The Pinnacle does not use this rule (T2).**

**Strike resolution.** `area_strike.gd:40-51` damages every node in `party_actor` whose flat distance from the strike centre is within the radius (1.8 m), by calling `Combatant.take_damage`. It does not check for a downed combatant. Whether a defeated `Combatant` ignores that damage is UNVERIFIED; `take_damage` was not read.

**Companion commands and movement.**
- `party_controller.gd` `command_hold()` and `command_follow()` iterate every AI-controlled companion and call `set_hold()` or `set_follow()` on each (VERIFIED, loop at about lines 272-277, read in this mission). **There is no per-companion command.**
- `set_hold()` clears focus and protection targets. In the HOLD branch the companion decelerates its velocity toward zero and calls `move_and_slide()`. It has no destination and no strike avoidance (VERIFIED `companion_controller.gd`, `_update_movement`).
- In FOLLOW, the destination is `leader.global_position + formation_offset`, a world-space offset that does not rotate with the leader. Stop band 1.8 m, move speed 4.8, acceleration 22 (VERIFIED `companion_controller.gd`, `_formation_destination`, the exported fields at its head).
- Silent Archive instances Sigrid at offset (-2, 0, 1.6) and Eira at (2, 0, 1.6) (VERIFIED `game/silent_archive.tscn`). Because the offset is in world space, a companion's rest position is the Guardian's position plus that offset, give or take the 1.8 m band.

**Companion intents (ordinary).**
- Tank: shield bash only on an interruptible cast; challenge (`apply_threat`) any hostile whose target is not the tank (cooldown 8.0, range 8.0; VERIFIED `companion_controller.gd` intent, `prototype_catalog.gd:222`). A challenge forces the Seeker's **movement** target for 4.0 s. It does not change the strike's target (VERIFIED `enemy_actor.gd:82-88`, `ability_executor.gd:190-192`).
- Support: cleanses an ally with a status, mends the lowest-health ally, wards (VERIFIED `companion_controller.gd` intent). Cleanse removes one status (VERIFIED `ability_executor.gd:139-143`).
- DPS: disrupting arrow only on an interruptible cast; otherwise quick shot (VERIFIED `companion_controller.gd` intent).
- Tank and damage intents check the hostile's `is_interruptible_cast_active()` and interrupt when it is true (VERIFIED `companion_controller.gd:298, 337, 393`). A Pinnacle voice must not report true (T9).
- Companions do not implement `receive_ability_hit` (VERIFIED by search).

**Interrupts.** Only casts are cancelled today: command roar, null chorus, excess harvest (VERIFIED `enemy_actor.gd:125-127`, `is_interruptible_cast_active`). An Echo voice is not a cast, so no companion or player interrupt cancels it. The attack ray returns the first collider (VERIFIED `player_controller.gd:133-136`). Ability cost is committed before the hit (VERIFIED `ability_executor.gd:45`, applied at 49-54).

**Movement and reach.** Player move speed 5.5 m/s (VERIFIED `player_controller.gd:4`). Evade costs 25 stamina (VERIFIED `player_controller.gd:7`). Shield Bash 2.2 m, Repulse 4.0 m, Disrupting Arrow 16 m (VERIFIED `prototype_catalog.gd:223, 231, 236`). No stamina cost for walking appears in the values read (INFERRED).

**Seeker movement band.** Move speed 3.8; moves in beyond 8.6 m, backs off below 7.2 m at 0.75 of speed (VERIFIED `encounter_catalog.gd:71`, `enemy_actor.gd:373-387`).

**Hushed.** Duration 7.0 s; stamina regeneration multiplier 0.30; cleanseable MAJOR status (VERIFIED `encounter_catalog.gd:40-48`). No movement effect appears in the values read (INFERRED from the values; not searched exhaustively).

**Body collision.** Neither `companion_proxy.tscn` nor `player_proxy.tscn` shows a collision layer or shape at its top-level node (VERIFIED by search). A companion calls `add_collision_exception_with(_leader)` (VERIFIED `companion_controller.gd:53`). The exception is set on the companion side only. Whether that lets a companion block the Guardian from standing on a stone's centre is UNVERIFIED; Godot's exception behaviour was not confirmed in the scene. This decides whether a companion can physically occupy the placement the design relies on.

**Canon.** Standard expedition combat uses three seats. Each human controls one seat and the rest are AI-controlled (SOURCE `docs/decisions/party-and-companion-model.md:7, 124-127`). Failure conditions include companion commands that need near-constant micromanagement and solo encounters that need fundamentally different mechanics (SOURCE `:143-152`).

**Travel gate.** `saga_travel_area.gd:62-74` checks Chronos and Hearth service only. No Atlas check (VERIFIED). Canon says ordinary travel is unavailable during Atlas (`docs/systems/endgame-atlas.md:27-29`). Existing gap (O3).

**Progression.** `ProgressionService.record_encounter_completed` grants gold and materials and restores a Hearth domain (VERIFIED `progression_service.gd:63-92`). The Pinnacle must not use it.

## 4. Why the Chosen form replaces the farthest-member form

Revision 2 placed a companion on the far side of a stone with the Hold command, so that the Guardian would be the farthest member. The pinned code does not support that. Hold freezes **every** AI companion in place, and Follow keeps companions at world offsets from the Guardian. A farthest-member answer therefore depends on where the companions happen to be, and no command can set that reliably. It is a hidden dependence on ordinary companion behaviour, which canon warns against (section 3).

The Chosen form moves the determinant to the Guardian's own position, which the Guardian controls directly. Companions still act, and their ordinary behaviour still matters (section 9), but no answer depends on them.

## 5. Rules: The Answered Echo, Chosen form

- **C1 Chosen (new, Pinnacle-only).** Each lectern has one Chosen: a living human-controlled seat, meaning a seat whose AI is disabled. This covers the local player and an external human assigned by `assign_external_human` (VERIFIED `party_controller.gd:117-138`). At encounter start each lectern is assigned the nearest living human seat. Solo: the one human seat serves both lecterns. Co-op: each human is paired with one lectern. A downed Chosen is reassigned at the next cycle start to the nearest living human seat. If no living human seat remains, the ordinary defeat rule applies (UNVERIFIED). Whether assignment is fixed or reassigned is owner ruling O4.
- **C2 Stored point (existing mechanism, Chosen target).** At decision the voice records the Chosen's position and lands there after 1.1 s. This reuses the stored-point behaviour of the existing Seeker strike, with C1 in place of the farthest-member choice.
- **C3 Sounding stone (new, authored).** Each lectern has one stone. The stone has a centre, a centre disc of radius **0.5 m** (PROPOSED), and a sounding radius of **1.8 m**, the strike radius.
- **C4 Landing outcomes (new), evaluated at resolution.**
  1. *Centre.* Landing within 0.5 m of a stone's centre, and no Chosen body within 1.8 m of the landing. The stone sounds its line and its lectern gains one line.
  2. *Near.* Landing 0.5 m to 1.8 m from a stone's centre, and no Chosen body in radius. The stone rings dully. No line.
  3. *Bare ground.* No stone within 1.8 m of the landing. A ring of the ground. No line.
  4. *Any party body within 1.8 m of the landing* takes the strike's damage (ordinary, VERIFIED `area_strike.gd`). **If the Chosen is one of them, nothing sounds, whatever the stone's distance.** Companions and other human seats in radius are hit but do not block a sounding.
- **C5 Single authored cadence (new).** One cycle of length C is shared by both lecterns. Lectern A gathers, decides and resolves; lectern B runs the same sequence offset by a fixed interval. The offset is authored so that no telegraph of one lectern overlaps the gather of the other. Phase I and Phase II use different cycles (PROPOSED):
  - *Phase I:* C = 8.0 s. A gathers 0.0 to 1.5 s, decides at 1.5 s, resolves at 2.6 s. B is offset by +4.0 s (decides at 5.5 s, resolves at 6.6 s). The walk from A's exit to B's decision is 2.9 s (about 16 m at 5.5 m/s).
  - *Phase II:* C = 6.0 s. A decides at 1.5 s and resolves at 2.6 s. B is offset by +3.0 s (decides at 4.5 s, resolves at 5.6 s). Each walk between stones has 1.9 s.
- **C6 Gather cue (new).** The lectern's stone is lit at gather start, and the lectern's light gathers for 1.5 s before the decision. The lit stone must read as an invitation to stand, not as a threat zone. The cue is a Pinnacle-specific visual, distinct from ordinary strike telegraphs (PROPOSED; art is not specified here). The 0.5 m centre disc is marked on the stone. At decision a telegraph circle appears at the stored point. It is drawn at the strike's full 1.8 m radius (the existing area-strike cylinder, VERIFIED `area_strike.gd:17-18`), so the 0.5 m disc is not shown by the telegraph and must be marked separately.
- **C7 Placement at decision (PROPOSED).** The check is an instant. The Chosen must be within the 0.5 m centre disc at the decision moment. The Chosen may arrive at any time during the gather, and must not leave the disc before the decision. The walkthrough found that the earlier name, "stop precision", implied a timing skill the rule does not check (section 8.1).
- **C8 Missed decision.** A Chosen off the stone produces a near or bare-ground landing: a ring, no line. The cycle continues. A Chosen within 1.8 m of the landing is hit.
- **C9 Optional player interrupt (T5, T9).** A deliberate ability use by a human-controlled seat during gather or telegraph cancels that voice. Companion intents never do (T9): a Pinnacle voice must not report `is_interruptible_cast_active()` as true. The lectern rests 4.0 s. The cancelled voice sounds no line and no ring. It is not an answer. Requires a new voice-cancel path, because Echo voices are not casts. No stage requires it.
- **C10 Seekers take no damage (T8, PROPOSED).** Companions' attacks and the Guardian's attacks do not defeat a Seeker. The lectern continues regardless of the Seeker's state.
- **C11 Downed bodies (Pinnacle-only filter, new).** A downed body does not sound a stone and is not hit by a voice. This is a filter inside the Pinnacle's voice resolution. It does not change `area_strike.gd` globally, and it does not change `_farthest_party_actor`.
- **C12 Phase completion and fail state (new, PROPOSED, T10).** A phase completes when each lectern has its two lines for that phase. A missed or cancelled decision consumes no line, and the cycle continues. There is no time limit. Phase I's first tone sounds when Phase I completes. The second tone ends the encounter when Phase II completes. The fail state is ordinary party defeat (the rule for a fully downed party is UNVERIFIED).

## 6. Mechanical ambiguities and their resolution

| Question | Resolution |
| --- | --- |
| A strike near a stone versus at its centre | Centre disc (0.5 m) sounds the line. 0.5 m to 1.8 m rings dully and counts for nothing. Beyond 1.8 m is bare ground. Rule C4. |
| Competing windows | One authored cadence (C5). Windows are authored so no telegraph overlaps the other lectern's gather. |
| Simultaneous decisions | Impossible by construction: decisions are offset by a fixed interval. |
| Ordinary companion formation | Companions are never Chosen, never block a sounding (C4.4) and receive no commands. They may be hit, which is a cost, not a veto. |
| Companions parked near a stone | A companion within 1.8 m is hit. The stone still sounds if the Chosen is clear. This is a countercase the walkthrough must test. |
| Downed actors | A downed Chosen is reassigned (C1). A downed body is not hit (C11). The damage path for downed bodies is UNVERIFIED for ordinary combat, which is why C11 is Pinnacle-only. |
| Missed opportunity | A ring, a fading lectern light and an advancing cycle (C8). No damage unless the Chosen is within reach. |
| Interrupts | Optional pressure (C9), never an answer. No global interrupt change is required. |
| Occupancy | Only the Chosen's body blocks a sounding. Any party body in reach takes damage. |
| Readable feedback | Stone lit in gather (C6). Telegraph circle on the stone at decision (C6). Line, ring or nothing at landing (C4). Failure replay (section 11). |

## 7. Developing recitation

The recitation is two lines per lectern per phase (PROPOSED). Each stage changes the **determinant**: what the Guardian must understand or do to produce the line. The number is pacing.

**Discovery (Phase I, first cycle).** *Determinant: where the voice lands.* The gather before A's first decision is 3.0 s instead of 1.5 s (PROPOSED), so the Guardian can reach stone A's centre from open ground. The first decision is A's. The stone lights as an invitation during the gather (C6). The Guardian stands on the marked centre, the telegraph circle settles over the stone, and the Guardian leaves the circle before the landing. The first line sounds.
- *Accomplishment:* the first line, made deliberately.
- *Likely first failure (walkthrough prediction, ASSUMED):* the lit stone reads as a place to avoid, so the Guardian stays off it, dodges the circle and hears only a ring. This is a readability requirement for C6, to be tested in play before any stage is accepted.
- *Countercase:* a Guardian who stands at the stone's edge produces a near landing, which rings and speaks nothing. The difference is readable from the sound and the circle.
- *Countercase:* a Guardian who stays on the stone is hit and gets no line.

**Adaptation (Phase I, remaining cycles).** *Determinant: route and timing.* Each lectern's Chosen has to stand on its stone at its decision, and then clear the walk to the other stone within the 2.9 s window (C5). Stones are authored 9 to 12 m apart (PROPOSED), so the walk is planned rather than a step.
- *Accomplishment:* two lines in the Phase I cycle, placed by route.
- *Countercase:* a companion parked on stone B's centre takes the strike, and the line still sounds. The Guardian learns that companions do not decide the answer.

**Synthesis (Phase II).** *Determinant: compressed timing, and pressure.* The cycle drops to 6.0 s and each walk has 1.9 s. Stones are authored no more than 6 m apart (PROPOSED). At 5.5 m/s the walk takes about 1.1 s of the 1.9 s window, leaving about 0.8 s for the step-off, the placement at decision (C7) and any route correction. The walkthrough judged an 8 m spacing too tight: it leaves about 0.45 s. Hushed is applied by the Silence Husher to its current target; the target rule is UNVERIFIED. Hushed multiplies stamina regeneration by 0.30 (VERIFIED). Walking costs no stamina (INFERRED), so Hushed bites only when the Guardian uses evade or abilities.
- *Accomplishment:* the final tone, after both lecterns' Phase II lines.
- *Pressure source (honest limit):* the design's main pressure is timing, and Hushed is a weak secondary pressure. The walkthrough tests whether Synthesis stays interesting on timing alone (section 8).
- *Companion contribution:* an Acolyte's ordinary cleanse removes Hushed from an ally; mend restores health. These reduce the cost of a mistake. They do not place or answer a line.

**Shared versus differentiated.** The recitation is shared. Each line is differentiated by the stone and the Chosen who stood there.

## 8. Paper walkthrough

**Status.** Dispatched once to a fresh, non-author reader with the rules in section 5 and the verified facts in section 3 only, and with read-only access to the two companion files at the pin. Results and changes are recorded in section 8.1 below. No balance, playtest, accessibility or runtime evidence is claimed.

### 8.1 Result and revisions

One fresh reader received the rules in section 5 and the verified facts in section 3, plus read-only access to the two companion files at the pin. The reader produced predictions and ambiguities. They are not balance, accessibility or enjoyment evidence. Dispositions:

| # | Finding | Disposition |
| --- | --- | --- |
| 1 | The lit stone may read as a threat, so the first failure is avoidance (ASSUMED). | Revised: C6 cue must read as invitation, distinct from telegraphs, with the centre disc marked. Open until tested in play. |
| 2 | Companion tank and damage intents would interrupt a voice that reports `is_interruptible_cast_active()` as true (VERIFIED `companion_controller.gd:298, 337, 393`). | Revised: T9 and C9. Companions never cancel a voice. |
| 3 | C7 was named "stop precision" but checks one instant. | Revised: C7 renamed and clarified. |
| 4 | "Human-controlled seat" and "interrupt" were undefined. | Revised: C1 (AI disabled, including external humans) and C9 (deliberate player ability use). |
| 5 | No success condition, no handling of missed decisions and no time limit. | Revised: C12 and T10. The time limit is a playtest question. |
| 6 | Phase II spacing of 8 m leaves about 0.45 s after walking. | Revised: 6 m, leaving about 0.8 s. |
| 7 | With fixed pairs (C1), co-op removes the walk between stones and the Adaptation route stage. | Open: O4 decides between fixed pairs and reassignment at each cycle start. |
| 8 | Hushed is nearly inert in Synthesis, because walking costs no stamina. | Open: a playtest question. Giving Hushed a movement effect would be a new mechanic, which this design does not add. |
| 9 | The reader used the default Follow offset (2, 0, 1.5). | Corrected to the scene values (-2, 0, 1.6) and (2, 0, 1.6) (VERIFIED `silent_archive.tscn`). |
| 10 | Companion collision exception is on the companion side only (VERIFIED `companion_controller.gd:53`). | Open: UNVERIFIED in section 11. A scene test. |
| 11 | Focus sends companions to the nearest hostile, which could make them chase a Seeker. | The Pinnacle does not use Focus. Whether companions default to a Focus that chases Seekers is UNVERIFIED (section 11). |

**Countercases the rules answer (no revision needed).** Killing a Seeker has no effect (C10). A companion standing on a stone is hit, and the line still sounds if the Chosen is clear (C4.4). A stone-edge placement gives a near ring, and staying in radius adds damage and no line (C4.2, C4.4). Leaving the disc before the decision gives a ring and no line (C7, C8). A downed Chosen is not hit and does not sound, and is reassigned (C1, C11). An interrupt by the player cancels the voice, with a 4 s rest and no line (C9).

**Walkthrough solo timeline (Phase I, cycle 1; checked against C5).** Be on A's centre disc by 1.5 s, leave toward B at the decision, and be outside 1.8 m of the stored point by 2.6 s. Line 1 for A at 2.6 s. Reach B's disc by 5.5 s; line 1 for B at 6.6 s. The reader's sequence matches the cadence. Its speed assumption (the Guardian at 5.5 m/s) is the verified player speed.

## 9. Companions, cooperation and low activity (INFERRED; not player evidence)

- **Companions, ordinary.** Follow keeps them near the Guardian, so they often share the Guardian's area. They are hit when a voice lands within 1.8 m of them (cost). They cleanse, mend and ward as ordinary AI (protection and pressure relief). The challenge changes Seeker movement, not answers. None of this decides a sounding.
- **Cooperation.** As written (C1 fixed pairs), two human seats each answer one lectern on the same cadence. Each Chosen still has to stand precisely at each decision, but the walk between stones disappears. Co-op therefore removes the Adaptation route stage. That is a trivialisation risk, not a neutral speed-up. O4 decides between fixed pairs and reassignment at each cycle start. Reassignment restores the walk at the cost of coordination. A third human seat has no lectern and adds no decision: a non-Chosen human can be hit but cannot sound or block a stone (C4.4).
- **Low activity.** The Bastion-discipline Guardian (VERIFIED `player_controller.gd:382, 419`) must still walk between stones every cycle, so activity is not zero. Low activity is possible only if stones are placed close together. That is a trade-off to test, and it reduces the walk's challenge.
- **Interest after discovery.** Stage 2 varies route. Stage 3 varies timing. Whether either stays interesting for a second attempt is a playtest question. The walkthrough records the reader's prediction of routine.

## 10. Alternatives, kept as options

- **P2 (Keeping the Lamps).** Fallback. It keeps the stewardship purpose and is friendlier to low activity, but its mastery is closer to defence.
- **A, C, D, E.** Not re-analysed here. Holds (C) still depend on whole-party commands. D (the Heard Voice) fails the Ranger. E (the Listening Place) depends on untuned radius and leash values.
- **Cross-Saga answer.** Strategically valuable and not authorized. Canon does not name it as a generalization.

## 11. Runtime change list, unverified list and failure replay

**New Pinnacle-only runtime (not global):**
1. Voice node per lectern: cycle (C5), cue (C6), Chosen targeting (C1), stored point (C2).
2. Stone state and landing evaluation (C3, C4), including the Chosen-only blocking rule.
3. Pinnacle-only damage filter for downed bodies (C11) and Seeker invulnerability (C10).
4. Dedicated, transactional ProgressionService operation for the History (not `record_encounter_completed`). Blocked by O1.
5. Failure recording and replay: stone lit (gather), Chosen position and stored point (decision), landing distance to the stone's centre (resolution), party bodies within reach and their damage (resolution), and the outcome (line, ring or nothing). Existing telemetry records casts only (VERIFIED `enemy_actor.gd:156-166`), so Seeker strikes need new recording.

**Ordinary-game changes.** None are required by the Chosen form. Revision 2's global downed filter in `_farthest_party_actor` is no longer needed (narrows revision-2 D3). Optional interrupt (C9) is Pinnacle-only.

**Atlas repairs outside this design (required before a probe):** the Echo Chorus first-clear path (handoff, section 1) and the ordinary-travel gate (O3).

**Unverified (must be checked before any implementation):**
- Whether party bodies collide with each other, which decides whether a companion can physically occupy a stone centre.
- Whether a defeated `Combatant` ignores `take_damage` from a strike (affects C11's necessity).
- Whether a companion can block the Guardian from standing on a stone's centre, given the companion-side collision exception (`companion_controller.gd:53`).
- Whether companions default to a Focus that sends them to the nearest hostile, including a Seeker (the walkthrough read `Focus` as sending companions to the nearest hostile; not re-verified here).
- Whether the fully downed party ends the encounter by the ordinary defeat rule (C12; not read).
- Whether the Silence Husher targets the Chosen or a companion (affects Synthesis).
- Whether the Guardian can settle within the 0.5 m centre disc at decision, and whether walking covers 9 to 12 m in the 2.9 s Phase I window and 6 m in the 1.9 s Phase II window at the pinned speed (scene test). Phase II carries the most risk.
- Whether a companion in FOLLOW settles within 1.8 m of a stone centre often enough to matter (scene test).
- Frame coupling between decision and resolution (`_physics_process` against `_process`). Not checked.
- Health totals for the Guardian and the Seekers, so survival is not established.
- Whether AI companions interrupt voices on their own. Echo voices are not casts, so no current intent should, but this is not verified against every intent.

## 12. What changed from revision 2

- **Targeting.** Farthest party member → Chosen seat (T2). Reason: companion positions cannot be set individually; Hold freezes all AI companions in place (VERIFIED).
- **Companions.** Revision 2 used Hold to place a companion nearer a Seeker. That is removed. Companions never block or are targeted, and no companion command is part of the design (T3).
- **Cadence.** Independent lectern timers → one authored cadence (C5, T4).
- **Count and stages.** Three answers per lectern per phase → two per lectern per phase, with three stages whose determinants differ (section 7).
- **Interrupts.** Revision 2 R8 offered interrupts as a Ranger route. Now optional pressure, never an answer (T5, C9).
- **Downed members.** Revision 2 required a global filter on `_farthest_party_actor` (D3). Now a Pinnacle-only damage filter (C11). The Chosen seat is reassigned when downed (C1).
- **Seekers.** Damage now has no Pinnacle effect (T8, C10). This is new and needs the owner's ruling (O2).
- **Verified facts corrected.** Companion Hold is a whole-party freeze, not a positioning command (section 3). Companions default to Follow with world-space offsets (section 3).
- **From the walkthrough (section 8.1).** Companion interrupt intents must not cancel a voice (T9). Seats are defined (C1). The placement check is named accurately (C7). Success and fail states are stated (C12, T10). Phase II stones are at most 6 m apart. The lit cue must read as an invitation.
- **Owner rulings.** Revision 2's D2 (lead) is resolved by the owner's selection (T1). D4 (companions as farthest member) is obsolete (T3). D6, D9 are now O1 and O3. D7 and D8 are taken (T6, T7). D5 (a body on the stone is hit) is kept and extended by C4.4.

**Limits.** Read-only against Atlas at `6aa20c8e`. No Godot run. No balance, playtest, accessibility or player evidence. The paper walkthrough establishes none of these. No canon, ADR, skill or ontology was edited.
