# Generative domain architecture — composing tactical encounters

**Standing:** owner-delegated continuation, 2026-12-08, from [domain-specialized resource development](2026-12-08-domain-specialized-generative-resource-development.md) and [Generative Resource Development](../generative-resource-development.md). Develop a bounded architectural composition in a real receiving endeavor. Do not treat the candidate as an adopted product thesis, a generic game engine, or a completed ecosystem.

## 1. The developmental object

**Generative domain architecture** is an organization of complementary domain resources, meaningful relations and variation conditions that makes materially different domain realizations constructible while preserving the obligations of the receiving activity. It is not simply a set of components plus a generic composition interface. The author must be able to change the organization of meaningful resources, understand what the change makes possible, and carry the necessary conditions into a particular realization.

Distinguish three loci of generativity, which need not be unified or developed in a fixed sequence:

| Locus | Productive operation | Necessary boundary |
| --- | --- | --- |
| Authoring-time | Construct alternatives that a designer can inspect, adapt, criticize or reject | Candidate possibility is not an accepted design or installed experience |
| Runtime | Realize varying situations as part of ordinary beneficiary activity | The realized situation must preserve safety, domain and experience obligations under actual state |
| Development-time | Construct different product arrangements or extend the repertoire of means | Integration, distinct product identities, maintenance, governance and value must be warranted |

The previous narrative obligation resource produces coordinate-eligible alternatives for individual narrative commitments. The new workpiece constructs alternative *relations among complementary resources* in a tactical RPG. This is a small authoring-time realization, not yet proof of generativity across whole games or cross-product transfer.

## 2. Situated selection and rivals

Atlas's [First Journey release cut](https://github.com/ThorStarlord/atlas-midgard/blob/6aa20c8ea0a5bade61e39f634573d78309898cfb/docs/implementation/first-finishable-prototype-cut.md) prioritizes a finishable existing three-Saga experience and explicitly separates expansive endgame from that target. Its [enemy ecology](https://github.com/ThorStarlord/atlas-midgard/blob/6aa20c8ea0a5bade61e39f634573d78309898cfb/docs/implementation/package-4-encounter-ecology.md) and [Causeway geography](https://github.com/ThorStarlord/atlas-midgard/blob/6aa20c8ea0a5bade61e39f634573d78309898cfb/docs/implementation/package-5-ruined-causeway.md) identify distinct tactical roles and meaningful spatial constraints. The Silent Archive has two order-independent wings before convergence, giving a contrasting relationship among the same kind of resources.

Older Endgame Atlas resources expose another plausible composition, but the inspected [project configuration](https://github.com/ThorStarlord/atlas-midgard/blob/6aa20c8ea0a5bade61e39f634573d78309898cfb/project.godot), [encounter catalog](https://github.com/ThorStarlord/atlas-midgard/blob/6aa20c8ea0a5bade61e39f634573d78309898cfb/game/scripts/content/encounter_catalog.gd) and [director](https://github.com/ThorStarlord/atlas-midgard/blob/6aa20c8ea0a5bade61e39f634573d78309898cfb/game/scripts/runtime/encounter_director.gd) do not wire that corruption layer into the ordinary current journey. The old smoke tests do not establish current runtime integration. Several concurrent Atlas PRs develop First Journey combat, investments and homecoming. Do not modify those gameplay paths or silently restore old endgame behavior. Metamorfose's existing family-specific evidence and scope guards also argue against a universal game engine.

Three materially different responses: (a) directly author each alternative, which is adequate for a known one-off; (b) supply a bounded authoring composition that can enumerate arrangements under varied explicit contracts; (c) build an automatic playable variant system, which would require new actual runtime/experience and authority conditions. Select (b) to make a useful construction resource available without changing the release target. The authoring recipient, not the player, receives the current capability.

## 3. Actual composition and generated designs

[Atlas PR #105](https://github.com/ThorStarlord/atlas-midgard/pull/105), candidate head `fa817013a9150bb375172a27d4eac7ca9075f9d5`, base `6aa20c8ea0a5bade61e39f634573d78309898cfb`, adds [encounter composition](https://github.com/ThorStarlord/atlas-midgard/blob/fa817013a9150bb375172a27d4eac7ca9075f9d5/tools/encounter_composition.py), focused tests and [authoring workpiece](https://github.com/ThorStarlord/atlas-midgard/blob/fa817013a9150bb375172a27d4eac7ca9075f9d5/docs/implementation/encounter-composition-authoring.md).

The resource reads actual declared enemy roles and pack identities from the existing static catalog, accepts two selected slot contracts (required and forbidden role tags), enumerates alternative unordered allocations of the exact original combined enemy multiset, and retains explicit intent and review questions. Baseline and candidates are source-identified. Protect existing slot cardinalities and boss/elite anchors; leave all unrelated packs and route topology unchanged. An incompatible contract or a baseline-only result yields no alternatives. The adapter intentionally supports a narrow declaration grammar; it is not a GDScript interpreter.

| Design | First slot | Second slot | Intended new relation |
| --- | --- | --- | --- |
| Causeway baseline | Bridge: 2 Reavers, Hexer | Courtyard: Bulwark, Bombardier, Reaver | Formation/status pressure before wider artillery and stability |
| Anchor and sweep | Bridge: Bulwark, Hexer, Reaver | Courtyard: Bombardier, 2 Reavers | High-Stability anchor and cleansing at the choke; mobile/artillery sweep later |
| Line and crossfire | Bridge: Bulwark, 2 Reavers | Courtyard: Bombardier, Hexer, Reaver | Break defended line first; later combine status and spatial movement pressure |
| Archive baseline | Choir: 2 Hushers, Echo Seeker | Scriptorium: Veil Guard, 2 Echo Seekers | Asymmetric resource and line pressure in independent wings |
| Distributed pressure | Choir: Echo Seeker, Husher, Veil Guard | Scriptorium: 2 Echo Seekers, Husher | Shift anchor to Choir; pressure stamina in both wing orders |

These three actual generated alternatives are new allocations, not new engine modes or automatically synthesized artistic intentions: the author supplied three distinct tactical contracts. The generator realizes their roster constraints. Enemy-role metadata and aggregate counts do not establish equivalent difficulty, fair simultaneous pressure, companion navigation, healing windows, spawn order or actual player experience. A valid design can fail on a six-meter bridge; a fork composition can be adequate in one route order but fail in the other. Those countercases identify the next receiver conditions, not facts about an unexecuted game.

The constructive relationship is **domain resources + authored experience contract + preservation/variation boundary + generative operation + criticizable candidate + actual receiving realization**. Each is independently variable. The same resource pool produces different intended arrangements; the actual topology and player responsibility determine their meaning. The example is deliberately bounded to two packs and ten actors, with the rest of the existing journey left untouched. A generic solver without the domain contracts would produce combinatorial novelty but not this discriminating architectural possibility.

## 4. Evidence, review and boundaries

The actual Python module and tests ran locally against the complete, byte-verified owning catalog reconstructed via connector. Catalog Git blob `2d0451eefd10fab6954b4d5680f68cc88f367156`, SHA-256 `1428560c0b3ff04160d59e6fea606e152f246b82f6938f54b496dfa123f66f35`; tool blob `aa16370d35d21df77054f062057b1524c2695518`; test blob `8c54d91c34cdafaf6606ee1a96bd3458568252e9`. Python 3.13.5, seven focused tests PASS; three CLI invocations produced the alternatives above. Verified exact remote tool/test/catalog identities and four document links. The tests bind current reference compositions; an intentional future catalog change may require reconciling the examples. GitHub direct clone was unavailable (DNS), Godot unavailable. No complete checkout, engine execution, runtime scene change, full product test, actual party benefit, release or independent review claimed. No manual CI. No runtime or protected file changes. Atlas target policy authorizes branches and draft PRs, not automatic merge; keep #105 draft.

Same-context Development Strategy Review v6: retain the actual authoring resource and its bounded use. The key success-without-outcome risk is equating valid alternative allocations with better gameplay or claiming whole-product generativity. Direct authored alternatives remain sufficient where known; author-controlled composition is a useful intermediate object when contracts vary. The prior Auteur #704 provenance dependency and #705 target-verification dependency remain open (checked #699/#700/#702 and both receiving PRs). Do not pretend an independent architectural candidate closes those obligations.

## 5. Intellectual development

A transferable discriminator emerges: **architectural generativity requires varying meaningful relations under a preserved accomplishment contract, not just varying components.** Separate authoring-time candidate production from runtime and development-time generation. For each recipient, identify the actual realization boundary and the discriminator that can expose a superficially valid but unproductive whole. The bounded Atlas generator produces useful design objects; more ambitious architecture is warranted only when actual domain work requires changing scene topology, progression, character capacities or other productive relations, not when merely more combinations are possible. Apply this principle through the existing [GRI resource](../../skills/using-sensemaking/references/generative-resource-intelligence-v1.md).

Disposition: REAFFIRM the prospective GRD/GSE conception, retain the new executable authoring candidate, no mandatory package-platform construction, Level-4 revision or R8. The next Atlas integration responsibility requires target authority and actual Godot verification for any playable change. No new semantic knowledge admission, Skill identity, universal architecture or release authority.
