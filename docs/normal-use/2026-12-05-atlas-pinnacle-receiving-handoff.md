# Receiving handoff for the Atlas Midgard agent: Pinnacle prerequisites

**For:** the Atlas Midgard coding agent and owner. **Status:** handoff of read-only findings. It authorizes no change to Atlas. Sensemaking did not modify `atlas-midgard`, and this handoff does not ask the receiving agent to implement the Pinnacle.

**Source revision.** All citations are the pinned revision `6aa20c8e` of Atlas Midgard. Read them with `git show 6aa20c8e:<path>`. The local working checkout at `H:/GithubRepositories/atlas-midgard` is on `19a7c5ae`, and `6aa20c8e` is not an ancestor of that HEAD. Do not rely on the working tree for these claims.

**Labels.** OBSERVED means read at the pin and confirmed by a search or a view. REPORTED means taken from the earlier review and not re-run here.

## 1. Echo Chorus first-clear path (blocking for any Pinnacle probe)

| # | Defect | Evidence at `6aa20c8e` | Label |
| --- | --- | --- | --- |
| 1.1 | No `EndgameAtlas` autoload in `project.godot`. The only autoloads present include `Progression`. | `git show 6aa20c8e:project.godot`; a search for `endgame` returns no autoload. | OBSERVED |
| 1.2 | Canon names a different autoload, `EndgameAtlasSession`, while the consumer looks up `/root/EndgameAtlas`. The autoload name is therefore inconsistent between canon and code, and neither name is registered. | `docs/implementation/package-26-endgame-atlas-first-corruption.md:24` names `EndgameAtlasSession` autoload. `game/scripts/world/atlas_modifier_choice_area.gd:16, 28, 57` look up `/root/EndgameAtlas`. | OBSERVED |
| 1.3 | `ProgressionService.record_atlas_corruption_completed` is called but never defined under `game/`. Five smoke tests also call it. | `game/scripts/runtime/endgame_atlas_session.gd:192`; the only game-tree occurrence is the call. Tests: `tests/smoke_package_26_*`, `tests/smoke_package_27_*`, `tests/smoke_package_30_*`. The smoke tests were not run. | OBSERVED (call and definition); tests not run |
| 1.4 | `EndgameAtlasSession.record_encounter_completed` (line 176) has no game caller. Encounter completions go to `ProgressionService.record_encounter_completed` through `encounter_director.gd:84`, which has no Atlas branch. | `game/scripts/runtime/endgame_atlas_session.gd:176`; `game/scripts/runtime/encounter_director.gd:84`. | OBSERVED |
| 1.5 | Completion pack and split-resonance pack resolve only through `resolve_pack`, which no game code calls. `encounter_catalog.gd` has no `pack.atlas.*` case. | `game/scripts/runtime/endgame_atlas_session.gd:124` (the definition is the only game-tree occurrence); no `pack.atlas` case in `game/scripts/content/encounter_catalog.gd`. | OBSERVED |
| 1.6 | The modifier choice areas do nothing without the autoload, and no `.tscn` places them. | `atlas_modifier_choice_area.gd` lookups; no `.tscn` references the script. | OBSERVED |
| 1.7 | The grounding review traced the removal of the autoload to merge `b0ba9f9` relative to `81573c8`, which is titled "Merge historical Endgame/identity stack with current main winning overlapping paths". Whether the removal was intentional is not established. | Commit subject only. | REPORTED |

**What repair requires (decision for the Atlas owner).** Restoring the autoload, defining the missing `ProgressionService` operation, and wiring the completion are three separate changes. Canon also requires a connected, unbreached source Hearth and presence in the source scene (`docs/systems/endgame-atlas.md:33`).

## 2. Contracts the Pinnacle must not touch by accident

- **Completion route.** `ProgressionService.record_encounter_completed` (`game/scripts/progression/progression_service.gd:63`) grants gold and crafting materials on a first clear and restores a Hearth domain (lines 84-92). The Pinnacle must not use it. Its completion must use a dedicated, transactional operation, which canon requires (`docs/systems/endgame-atlas.md:109`).
- **History identifier pattern.** `history.atlas.<saga>.<corruption>` (`game/scripts/content/endgame_atlas_catalog.gd:14-15`). The Pinnacle identifier `history.atlas.silent_archive.pinnacle` is a proposal. Canon lists "Pinnacle progression" among things the two existing examples do not justify (`docs/decisions/endgame-atlas-two-corruption-generalization.md`, "What is not generalized"). This is an owner ruling.
- **Hearth and travel areas in the source scene.** `game/silent_archive.tscn` contains `HearthService`, `SagaTravel` and `LarkspurTravel` `Area3D` nodes. Whether the existing Atlas session disables them during an attempt is not verified.
- **Party group membership.** No `remove_from_group` call exists under `game/scripts` (OBSERVED). Whether a defeated party member leaves `party_actor` is therefore unverified, which matters because `_farthest_party_actor()` selects from that group (`enemy_actor.gd`, around 498-509).
- **Companions in the Archive party.** `game/silent_archive.tscn` instances Sigrid and Eira as party members following the player (formation offsets (-2, 0, 1.6) and (2, 0, 1.6)). Companions default to FOLLOW with AI enabled (`game/scripts/runtime/companion_controller.gd:30-34`). Canon's three-seat model: each human controls one seat and the remaining seats are AI-controlled (`docs/decisions/party-and-companion-model.md:7, 124-127`). "Solo" therefore means one human seat with AI companions, not companion-free. Any Pinnacle rule that depends on who is farthest must account for companions.
- **Downed party members remain targetable.** The `party_actor` group persists and `_farthest_party_actor` (`game/scripts/runtime/enemy_actor.gd:498-509`) filters no health. A downed member can be chosen as a Seeker's target. This affects ordinary play, not only the Pinnacle.
- **Ward targets the lowest-health ally.** `game/scripts/player_controller.gd:126-158` (`_support_target`) selects the lowest health ratio in range; self is chosen only on a tie. Ward on self is not a route while allies are in range.
- **Saga travel is not gated by Atlas.** `game/scripts/world/saga_travel_area.gd:62-74` checks Chronos and Hearth service only. Canon says ordinary travel is unavailable during Atlas (`docs/systems/endgame-atlas.md:27-29`). This is an existing gap.
- **Interrupt line of fire and cost.** The attack ray returns the first collider (`player_controller.gd:133-136`). Ability costs are committed before the hit is applied (`ability_executor.gd:45`, applied at 49-54). A blocked interrupt therefore spends its cost. Companions do not implement `receive_ability_hit` (search at the pin).
- **Strike and cast cancellation.** Only casts are cancelled today (`enemy_actor.gd:152-166`, Herald's stillness in `silence_herald.gd`). An Echo Seeker strike is not a cast and cannot be cancelled. Area strikes damage only the `party_actor` group (`game/scripts/runtime/area_strike.gd:40-51`), so an area placed on an enemy damages no enemy.

## 3. Unresolved questions the receiving agent must not decide alone

1. Whether the autoload removal was intentional, and which name is canonical (`EndgameAtlas` or `EndgameAtlasSession`).
2. Whether a Pinnacle History is authorized, given the canon exclusion of "Pinnacle progression".
3. Whether a Pinnacle requires a new canonical pack and gate, distinct from the Herald pack.
4. Whether hold-style answers, if they exist, persist for a phase or lapse when the holder leaves. This is a design ruling and changes solo feasibility.
5. Whether a failed attempt returns to ordinary context (canon open at `docs/systems/failure-recovery-and-difficulty.md:145`).
6. Whether per-voice provenance is stored (default: session-only).
7. Whether the return presentation may appear outside the Atlas flow (default: no; `docs/decisions/endgame-atlas-presentation-grammar.md:20`).

## 4. What this handoff does not establish

No balance, no playtest, no Godot run, no accessibility qualification and no player evidence. The Pinnacle design is prospective and not ratified. The smoke tests were not run, so the completion-path failures are reported from source reading.
