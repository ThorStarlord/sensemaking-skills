# Receiving handoff for the Atlas Midgard agent: Pinnacle realization in three levels

**For:** the Atlas Midgard coding agent and owner. **Status:** handoff of read-only findings and of the realization work that Sensemaking is transferring. It authorizes no change to Atlas. Sensemaking did not modify `atlas-midgard`. Each level below needs its own owner authorization.

**Source revision.** All citations are the pinned revision `6aa20c8e` of Atlas Midgard. Read them with `git show 6aa20c8e:<path>`. The local working checkout at `H:/GithubRepositories/atlas-midgard` is on `19a7c5ae`, and `6aa20c8e` is not an ancestor of that HEAD. Do not rely on the working tree for these claims.

**Labels.** VERIFIED means read at the pin by a path or search. REPORTED means taken from an earlier review and not re-run. UNVERIFIED means not settled by the code read.

**Design under transfer.** `docs/normal-use/2026-12-05-atlas-pinnacle-embodied-mastery-r3.md` (revision 3, prospective, not ratified). Revision 2 is superseded and must not be implemented.

## 0. What is transferred, and in what order

- **Level A. Restore the intended existing Endgame Atlas behaviour** (the Echo Chorus first-clear path). This is a repair of existing behaviour. It is not Pinnacle work.
- **Level B. An isolated mechanic realization of The Answered Echo, Chosen form.** A test scene, not wired to progression.
- **Level C. An integrated Pinnacle encounter** with access, progression and recognition.

B may begin once the owner authorizes it, without waiting for A, because B is isolated. C depends on A.

**Do not assume that restoring the autoload, the completion operation and the routing exhausts Level A.** Section 1 lists what must also be checked.

## 1. Level A: investigate before restoring

### 1.1 Why the integration disappeared

Before any historical code is restored, establish why it was removed.
- The grounding review traced the removal to merge `b0ba9f9` relative to `81573c8`, titled "Merge historical Endgame/identity stack with current main winning overlapping paths" (REPORTED, commit subject only).
- Read the commit bodies, the merge diff and the docs and tests that changed with it, to decide whether the removal was intentional. Whether it was is not established.

### 1.2 Observed defects (VERIFIED at the pin)

| # | Defect | Evidence at `6aa20c8e` |
| --- | --- | --- |
| 1.2.1 | No `EndgameAtlas` autoload in `project.godot`. The only autoloads present include `Progression`. | `git show 6aa20c8e:project.godot`; a search for `endgame` returns no autoload. |
| 1.2.2 | Canon names `EndgameAtlasSession` as the autoload. The consumer looks up `/root/EndgameAtlas`. Neither is registered. | `docs/implementation/package-26-endgame-atlas-first-corruption.md:24`; `game/scripts/world/atlas_modifier_choice_area.gd:16, 28, 57`. |
| 1.2.3 | `ProgressionService.record_atlas_corruption_completed` is called but not defined under `game/`. Five smoke tests also call it. | `game/scripts/runtime/endgame_atlas_session.gd:192`. Tests `tests/smoke_package_26_*`, `smoke_package_27_*`, `smoke_package_30_*` were not run. |
| 1.2.4 | `EndgameAtlasSession.record_encounter_completed` (line 176) has no game caller. Encounter completions go to `ProgressionService.record_encounter_completed` through `encounter_director.gd:84`, which has no Atlas branch. | `endgame_atlas_session.gd:176`; `encounter_director.gd:84`. |
| 1.2.5 | Completion and split-resonance packs resolve only through `resolve_pack`, which no game code calls. `encounter_catalog.gd` has no `pack.atlas.*` case. | `endgame_atlas_session.gd:124`. |
| 1.2.6 | The modifier choice areas do nothing without the autoload, and no `.tscn` places them. | `atlas_modifier_choice_area.gd` lookups; no `.tscn` references the script. |

### 1.3 Further checks that restoration alone does not cover

- **Hearth and presence.** Canon requires a connected, unbreached source Hearth and presence in the source scene (`docs/systems/endgame-atlas.md:33`). `game/silent_archive.tscn` contains `HearthService`, `SagaTravel` and `LarkspurTravel` `Area3D` nodes. Whether the Atlas session disables them during an attempt is UNVERIFIED.
- **Travel gate.** `game/scripts/world/saga_travel_area.gd:62-74` checks Chronos and Hearth service only. Canon says ordinary travel is unavailable during Atlas (`docs/systems/endgame-atlas.md:27-29`). This is an existing gap (VERIFIED). It is an owner decision whether it is fixed generally or only during Atlas.
- **Naming.** Decide the canonical autoload name (`EndgameAtlas` or `EndgameAtlasSession`) as an owner ruling. Canon and code disagree (1.2.2).
- **Smoke tests.** Tests 26, 27 and 30 call the missing operation. They were not run by Sensemaking. Run them in the Atlas repository's own test process.
- **Progression authority.** Preserve the current progression and identity authorities. `ProgressionService.record_encounter_completed` (`game/scripts/progression/progression_service.gd:63-92`) grants gold and crafting materials and restores a Hearth domain. Do not change those semantics, and do not route Atlas completion through it.

## 2. Level B: isolated mechanic realization

**Scope.** A test scene that is not wired to progression, History, Hearth or travel. No canon edit. No change to any global rule.

**Build (from revision 3, section 11).**
1. A Pinnacle voice node per lectern, with the single authored cadence (C5), the gather cue (C6), Chosen targeting (C1) and the stored point (C2).
2. Stone state and landing evaluation (C3, C4). Only the Chosen's body blocks a sounding.
3. Pinnacle-only damage filter for downed bodies (C11) and Seeker invulnerability (C10).
4. Failure recording and replay (gather, decision, landing, occupants in reach, outcome).
5. Phase completion and fail state (C12). A missed decision consumes no line.
6. Companion intents must never cancel a Pinnacle voice. The voice must not report `is_interruptible_cast_active()` as true (T9). Companion tank and damage intents would otherwise interrupt it (`companion_controller.gd:298, 337, 393`).

**Stone spacing (PROPOSED).** Phase I stones 9 to 12 m apart. Phase II stones no more than 6 m apart. Phase II's walk window is 1.9 s; at 8 m the slack is too small.

**Do not change.**
- `_farthest_party_actor` or any other global targeting rule.
- `area_strike.gd` behaviour for ordinary encounters. Use a Pinnacle-only filter.
- Any companion command. No individually targeted companion command is part of the design. Do not use `command_hold()` to place companions.
- Global interrupt cost or cast rules. Interrupts are optional (C9) and not required for any stage.

**Owner rulings needed before B.** O2 (whether Pinnacle Seekers may be damaged; revision 3 assumes not, T8) and O4 (whether each lectern's Chosen is fixed at entry or reassigned at each cycle start).

**Acceptance for B.** These are scene checks, not balance claims:
- The stone is visible in the gather cue (C6).
- Landing outcomes C4.1 to C4.3 are distinguishable by sound and by the telegraph circle.
- Stop precision (C7) and the walk windows are measured in the scene. Phase I windows are 2.9 s; Phase II windows are 1.9 s.
- Whether party bodies collide is observed, because it decides whether a companion can physically occupy a stone's centre.
- Whether a companion in FOLLOW settles within 1.8 m of a stone's centre often enough to matter is observed.
- Whether a companion can block the Guardian from standing on a stone's centre. The collision exception is set on the companion side only (`companion_controller.gd:53`), and the outcome is UNVERIFIED.
- Whether a Pinnacle voice, once built, reports `is_interruptible_cast_active()` as false, so that no companion intent can cancel it (T9).
- Whether the Guardian can reach the 0.5 m centre disc and leave it in time at Phase II spacing (6 m in 1.9 s). This is the riskiest timing check.
- A failed attempt's replay lists the stone, the stored point, the landing distance, the occupants in reach and the outcome.

## 3. Level C: integrated encounter

Requires Level A to be restored first.
- **Access.** From the Convergence pre-entry lectern. It states the terms in plain words (no entry cost, a fresh attempt on failure, one History on success). It does not state the rule.
- **Progression.** One History, through a dedicated transactional ProgressionService operation, not `record_encounter_completed`. No Focus, Memory or Hearth change. The identifier `history.atlas.silent_archive.pinnacle` is a proposal, and canon lists "Pinnacle progression" among things the two existing examples do not justify (`docs/decisions/endgame-atlas-two-corruption-generalization.md`, "What is not generalized"). Owner ruling O1 is required before the History is written.
- **Presence.** Atlas travel block during the Pinnacle (O3).
- **Failure.** Ordinary context. A fresh retry. No entry fee. No durable Hearth damage (T6, canon open at `docs/systems/failure-recovery-and-difficulty.md:145`).
- **Recognition.** Per-voice provenance is session-only (T7, D8).
- **Presentation.** The return presentation does not appear outside the Atlas flow by default (`docs/decisions/endgame-atlas-presentation-grammar.md:20`).

## 4. Facts the Atlas agent should use (VERIFIED at the pin)

**Companions (new in revision 3).**
- `party_controller.gd` `command_hold()` and `command_follow()` apply to every AI-controlled companion. There is no per-companion command (loop at about lines 272-277).
- Tank and damage intents interrupt any hostile whose `is_interruptible_cast_active()` returns true (`companion_controller.gd:298, 337, 393`). Any Pinnacle voice must return false (T9).
- Companions add the leader to a collision exception on the companion side only (`companion_controller.gd:53`). Whether this stops a companion from blocking the Guardian is UNVERIFIED.
- Scene Follow offsets: Sigrid `(-2, 0, 1.6)` and Eira `(2, 0, 1.6)` (VERIFIED `game/silent_archive.tscn:222, 230`). These override the script default.
- `Focus` is an ordinary party command. Whether companions default to chasing a hostile (including a Seeker) is UNVERIFIED. The Pinnacle does not use Focus.
- Hold decelerates the companion to zero velocity. It has no destination and no strike avoidance (`companion_controller.gd`, `_update_movement`).
- Follow destination is `leader.global_position + formation_offset`, a world-space offset. Stop band 1.8 m (`companion_controller.gd`, `_formation_destination`).
- Companions join `party_actor` through `game/actors/companion_proxy.tscn:20`.
- AI companions default to Follow with AI enabled (`companion_controller.gd:30-34`).
- Companions do not implement `receive_ability_hit` (search at the pin).

**Strikes and targeting.**
- Area strikes call `take_damage` on every node in `party_actor` within radius, with no downed check (`game/scripts/runtime/area_strike.gd:40-51`). Whether a defeated `Combatant` ignores that damage is UNVERIFIED.
- The Seeker strike targets the farthest party actor at decision (`enemy_actor.gd:213-216`, `_farthest_party_actor` at 498-509). Downed members are not filtered out (VERIFIED). Ordinary play is affected, not only the Pinnacle.
- Whether a defeated party member leaves `party_actor` is UNVERIFIED. No `remove_from_group` call exists under `game/scripts` (VERIFIED).
- A Seeker's movement target is the nearest party actor (`enemy_actor.gd:70`).
- A challenge (`apply_threat`) forces the Seeker's movement target for 4.0 s and does not change its strike target (`enemy_actor.gd:82-88`).

**Collision.** Neither `companion_proxy.tscn` nor `player_proxy.tscn` shows a collision layer or shape at its top-level node (VERIFIED by search). Whether a child scene defines collision between party bodies is UNVERIFIED.

**Interrupts and casts.**
- Only casts are cancelled today: command roar, null chorus, excess harvest (`enemy_actor.gd:125-127`, `is_interruptible_cast_active`). Herald's stillness is in `silence_herald.gd`.
- An Echo voice is not a cast and cannot be cancelled by any current intent.
- The attack ray returns the first collider (`player_controller.gd:133-136`).
- Ability cost is committed before the hit is applied (`ability_executor.gd:45`, applied at 49-54). A blocked interrupt therefore spends its cost.

**Other.**
- Ward targets the lowest-health ally in range, with self only on a tie (`player_controller.gd:126-158`).
- Cleanse removes one status (`ability_executor.gd:139-143`).
- Hushed: 7.0 s, stamina regeneration multiplier 0.30 (`encounter_catalog.gd:40-48`).

## 5. Owner decisions the Atlas side must make

| # | Ruling | Needed for |
| --- | --- | --- |
| O1 | The History identifier, and the canon exclusion of "Pinnacle progression". | Level C (the History). |
| O2 | Whether Pinnacle Seekers may be damaged. | Level B. |
| O3 | Whether the ordinary-travel block is enforced during the Pinnacle, or fixed generally. | Level C. |
| O4 | Whether each lectern's Chosen is fixed at entry or reassigned at each cycle start. | Level B. |
| N1 | The canonical autoload name (`EndgameAtlas` or `EndgameAtlasSession`). | Level A. |
| N2 | Whether the removal in `b0ba9f9` was intentional, from the Level A investigation. | Level A. |

## 6. What this handoff does not establish

No balance, no playtest, no Godot run, no accessibility qualification and no player evidence. The Pinnacle design is prospective and not ratified. The smoke tests were not run, so the completion-path failures are reported from source reading. A non-author paper walkthrough of revision 3 predicts readability and failures only (revision 3, section 8).
