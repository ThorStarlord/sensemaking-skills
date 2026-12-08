# Generative Product Families — distinct RPG activity architectures

**Standing:** owner-delegated continuation, 2026-12-08, from [generative domain architecture](2026-12-08-generative-domain-architecture.md) and [Generative Resource Development](../generative-resource-development.md). A bounded developmental construction outside the cognitive core, not an adopted product-family strategy, shared engine, release, or Level-4 change.

**Subsequent evolution:** the first two prototypes and evidence below are historical at Atlas #106's initial candidate. The [four-product evolution workpiece](2026-12-08-generative-product-family-evolution.md) records the subsequent realization of Oathforged and The Far Lantern, common-resource evolution, 19 focused tests and four browser journeys. The standing of the original results is preserved.

## 1. The intellectual object

A **Generative Product Family** is a collection of independently valuable product conceptions whose development may be enabled by a common, evolving repertoire of intellectual and executable domain resources, without collapsing their distinctive governing experiences into one product. A family is constituted by a productive developmental relationship, not merely shared branding, source dependencies, configurable modes or a common feature list.

Architectural generativity can vary the organization of a product's activity: what a beneficiary pursues, what acts transform the object of activity, how those transformations create new possibilities, what constitutes progress or failure, and what remains a matter of the beneficiary's judgment. Preserve a transferable mechanism where its meaning survives; vary or replace the local organization when the receiving purpose differs. A component may be common while its relations to reward, progression, time, authority and outcome differ. The result need not be generated automatically from a product specification.

Compare an ordinary alternative (build each product bespoke), a shared engine with modes, and a repertoire of narrow independently useful resources with distinct activity architectures. Bespoke development can be superior when semantics or maintenance costs diverge. A configurable engine is appropriate when products genuinely share governing invariants; not otherwise. Select the latter repertoire for a bounded contrasting realization rather than imposing a platform.

## 2. Constructed conceptions and selection

The [Atlas First Journey release cut](https://github.com/ThorStarlord/atlas-midgard/blob/6aa20c8ea0a5bade61e39f634573d78309898cfb/docs/implementation/first-finishable-prototype-cut.md) and concurrent development are preserved. The [four product conceptions](https://github.com/ThorStarlord/atlas-midgard/blob/5048acac8b6100326993ab37e9953428db8237d0/labs/generative-rpg-family/README.md) develop different governing experiences:

| Conception | Productive activity | Necessary distinctive mechanism | Standing |
| --- | --- | --- | --- |
| Guardians of the Crossing | Fight tactically, coordinate companions and hold a road | Enemy role/retaliation, protection, exposure, battle-gated onward travel | Finite playable loop |
| Lantern Roads | Restore a living network, help communities and return home | Changed road relations, aid-dependent services, connectivity and return | Finite playable loop |
| Oathforged | Develop a hero through responsibilities and relationships | Earned qualitative ability transformation and enduring identity/bond history | Concept only |
| The Far Lantern | Prepare, discover and choose when to return | Partial knowledge, expedition planning, meaningful discoveries and return obligations | Concept only |

Select the first two because the contrast changes the object of accomplishment, not merely the content. Both are standalone turn-based browser prototypes, independently started and reset. No Godot behavior or production save is changed. The last two need further genuinely domain-specific mechanisms; do not implement them as switches on a prematurely universal progression model.

## 3. Actual transfer and generative arrangement

[Atlas #106](https://github.com/ThorStarlord/atlas-midgard/pull/106), head `5048acac8b6100326993ab37e9953428db8237d0`, adds [isolated workpieces](https://github.com/ThorStarlord/atlas-midgard/tree/5048acac8b6100326993ab37e9953428db8237d0/labs/generative-rpg-family). The newly implemented [shared resource](https://github.com/ThorStarlord/atlas-midgard/blob/5048acac8b6100326993ab37e9953428db8237d0/labs/generative-rpg-family/core.js) provides graph, party, provisions, ward absorption, travel and connected-path operations plus a small DOM adapter. It is an adapted JavaScript realization informed by actual Atlas `EncounterCatalog`, `Combatant` and `ProgressionCatalog` mechanisms, not extracted original GDScript, shared production runtime, or proof of Atlas compatibility. The tactical roster carries forward the previous actual Anchor and Sweep authoring candidate ([#105](https://github.com/ThorStarlord/atlas-midgard/pull/105)); the authored numbers and role rules are new and simplified.

In Guardians, travel produces a battle situation. Focus trades damage against retaliation; protection preserves party reserves; disruption changes the target's next reaction and future vulnerability. Clearing the actual roster enables travel to the second encounter. Its completion criterion is clearing both rosters. In Lantern Roads, travel exposes the value of changing the network itself: repairing a road changes subsequent crossing danger; supplying the Orchard opens material/provision services; supplying the Archive opens provisioning/recovery. The completion criterion is connected, supported communities and actual homecoming. Defeating an enemy cannot satisfy this criterion; aid and connectivity without returning do not suffice. The restoration prototype does not contain foes or a combat requirement.

Both products invoke the same route and pressure operations, but their product-specific state and action/ending rules remain independent. Repaired-path reachability serves restoration; the tactical loop does not inherit a repair, aid or connectivity victory requirement. Within-run persistence differs from durable save persistence, which is not implemented. This is a concrete architectural realization of distinct progress relations over common resources. It is not a product compiler, automatically generated product identity, independent cross-repository package publication or proof of reuse savings.

## 4. Returned evidence and review

Exact locally exercised source/test Git blobs match all eight remote files (identities retained in the Atlas lab README). Node v22.16.0: nine focused tests PASS, including immutable step inputs, shared pressure/travel, materially different companion consequences, no skipping active battles, last travel-supply reservation, connectivity and return obligations, repeated-action refusal, alternative Archive-first restoration route, and explicit stranding. Corrected tactical rest spending the last crossing supply and silent restoration stranding before final checks.

Two actual Chromium/Playwright walkthroughs of the source assets assembled into in-memory documents succeeded:

| Product | Click actions | Ending | Final party |
| --- | ---: | --- | --- |
| Guardians | 14 | Victory — the road is held | 10/20 vitality; 2 supplies; 1 ward |
| Lantern Roads | 16 | Homecoming — both communities are connected and supported | 12/12 vitality; 3 supplies; 0 ward |

Both reset and had no page errors. Direct GitHub clone failed DNS; file and loopback navigation were blocked by browser policy, so ordinary page loading/deployment is not verified. No human play, real-time/spatial combat reproduction, production game quality, durable save, full repository suite, Godot or release verification. The restoration services are intentionally renewable and deterministic; deeper time economy and community simulation would need distinct design. No manual CI. Nine new files are isolated in the Atlas lab; target authority permits draft PR work but not automatic merge. #106 remains draft; #105 and Auteur #704/#705 are not superseded or closed.

Same-context Development Strategy Review v6: retain. The work advances beyond availability of resources and authoring alternatives to actual separate finite beneficiary loops that use common mechanisms. It does not establish that an independent developer can construct substantially different commercial products more effectively, that a common engine would be better, or that the agent has independently acquired transferable competence. Four conceptions, two realized loops; do not confuse completeness of the finite loop with completeness of the product conception.

## 5. Developmental contribution

**Preserve common means; vary the organization of valuable activity.** In a family, test which decisions and consequences are constitutive of each product, not just whether the same component can be called. Distinct progression, failure and completion conditions expose false generalizations. A common source dependency can reduce implementation duplication while undermining individuality if it forces shared product semantics. Conversely, preserving entirely separate mechanisms may be appropriate if a supposedly shared domain notion is differently constituted.

This adds a discrimination to [Generative Resource Intelligence](../../skills/using-sensemaking/references/generative-resource-intelligence-v1.md): inspect a new recipient through its complete bounded activity and a counterexample in which shared mechanical success fails that product's goal. Select a richer receiving experience or a new genuinely distinct domain relationship for future construction when warranted. Do not create a mandatory product-family development pipeline, further prototype count target or package registry. The practical ecosystem thesis remains prospective; no change to ADRs 0029/0037/0038, R1–R7, PATH-1 or release authority.
