# Generative intellectual composition — from scene observations to shared-resource inquiry

**Standing:** December 4, 2026. Sensemaking BASE `main@a8d746febe4791f2983852e5196d6daa5ac5ad80` (#1251); owner authorizes continued development of intellectual complementarity, emergence, transformation, specialization, transfer and self-development. [ADR 0038](../adr/0038-long-horizon-adaptive-strategic-development.md), PATH-1 and existing agent authority remain governing. Atlas Midgard read-only at the exact previously used [6aa20c8ea0a5bade61e39f634573d78309898cfb](https://github.com/ThorStarlord/atlas-midgard/tree/6aa20c8ea0a5bade61e39f634573d78309898cfb). Source inquiry through the GitHub connector, then source-level construction in Sensemaking; not Atlas implementation, engine execution, independent cognitive trial or proof of later agent improvement.

## 1. From an existing result to a materially different intellectual activity

The [December 2 Godot composition workpiece](2026-12-02-integrated-intellectual-practice-godot-scene-composition.md) successfully distinguished declared resource, scene-local binding and nominated authored destination property; it reported actual pure scanner use on Player Proxy and Chronos Archive. The [BASE evidence composition workpiece](2026-12-04-generative-intelligence-baseline-composition.md) distinguished shared identity from the evidence actually consumed in two operations. These are complementary operations, not two interchangeable tools or an instruction sequence.

New consequential receiving question: when an agent wants to evolve player composition, shared travel behavior or a single travel destination, **which authored resource relationships are shared across the relevant selected scenes, and which are local to a node/configuration?** The existing single-scene result is enough for a known local question; answering the cross-scene question requires examining and comparing the actual source roles. A Python import-route projection would not answer it. A universal graph that calls every relation a dependency would obscure it.

The useful transformation is from independent scene descriptions to a focused, role-preserving comparison and same-node context. A candidate travel intervention can be framed as (A) change the common script's implementation while preserving selected configured destinations, (B) change one node's authored destination while preserving its shared script, or (C) change a component of the embedded player scene while preserving the enclosing scenes' independent configurations. These are materially different design questions, not implemented Atlas changes or claims of behavioral equivalence.

## 2. Actual receiving source inspection

Selected five literal scene files and seven focus paths at the pinned Atlas revision. GitHub tree-entry inspection returned all selected scenes, the project marker and focus paths as regular mode 100644 blobs. Inspect the actual reported source lines, not inferred runtime relationships. An auxiliary narrow source-line inspection in the connector identified straightforward external declarations, node instance/script bindings and target_scene properties. It is not the production scanner or execution of the new CLI; the source display and original file/tree identities are the basis, not a new local byte-hash verification.

| Selected scene | Git blob | Direct Player instance line | Selected travel-property witnesses |
| --- | --- | --- | --- |
| [Chronos Archive](https://github.com/ThorStarlord/atlas-midgard/blob/6aa20c8ea0a5bade61e39f634573d78309898cfb/game/chronos_archive.tscn) | cf14d50fe136c5728056dda333b3db29b075cefd | 59 | CausewayRift 66 -> Ruined Causeway; SilentArchiveRift 79 -> Silent Archive; HungerRift 92 -> Mossbell Hunger |
| [Ruined Causeway](https://github.com/ThorStarlord/atlas-midgard/blob/6aa20c8ea0a5bade61e39f634573d78309898cfb/game/ruined_causeway.tscn) | 30e5eb5538ee9481970b7b5bb61f0ed547c60188 | 257 | SagaTravel 150 -> Silent Archive; LarkspurTravel 160 -> Larkspur Commons (outside focus) |
| [Silent Archive](https://github.com/ThorStarlord/atlas-midgard/blob/6aa20c8ea0a5bade61e39f634573d78309898cfb/game/silent_archive.tscn) | a5637f2a27ec2ed63fcdc0f265c7eeac9f76613f | 212 | SagaTravel 126 -> Ruined Causeway; LarkspurTravel 135 -> Larkspur Commons (outside focus) |
| [Mossbell Hunger](https://github.com/ThorStarlord/atlas-midgard/blob/6aa20c8ea0a5bade61e39f634573d78309898cfb/game/mossbell_hunger.tscn) | 324f31647315e34a8ec1a2181dae0c9edad62545 | 95 | ReturnTravel 90 -> Mossbell Day (outside focus) |
| [Player Proxy](https://github.com/ThorStarlord/atlas-midgard/blob/6aa20c8ea0a5bade61e39f634573d78309898cfb/game/actors/player_proxy.tscn) | 58e54272045624286ea745a3fddec5c10530e654 | not an enclosing scene in this observation | Combatant node script assignment line 33, declaration line 4 |

All four enclosing scenes above explicitly declare the same Player Proxy path on line 3 and instantiate it at the named Player node. They do not thereby contain identical other nodes, inherited properties or actual player state. Combatant script blob is `3b314b9252a3c9a8a57b88b609a9649e742dd9fc`; its direct observed binding is in Player Proxy, not a direct binding asserted for each enclosing scene. A transitive composition question is a different inquiry.

Chronos portal script `59f490cf9f4792359891e39b74ea50c80cf25701` is declared at line 5 and assigned on lines 64, 77 and 90 to the three distinct portal node headers (62, 75, 88). Their respective target_scene properties occur on the same headers' node sections at 66, 79 and 92. Saga travel script `3a95f9a72c9d20a49177429fbaac14c3e82b548d` is declared at line 16 in the three destination scenes, with assignments at 149/159 (Causeway), 125/134 (Silent) and 89 (Hunger). Five witnessed script/property pairs have distinct scene and node contexts. Together these observations suggest three independently useful inquiries: shared player composition, shared script assignment, and authored destination configuration. The directed Causeway/Silent property pair is not proof of a playable cycle; no script body, eligibility state or engine was assessed.

Seven focus paths are the Player Proxy scene; Ruined Causeway, Silent Archive, Mossbell Hunger scenes; chronos_portal_area.gd, saga_travel_area.gd, and combatant.gd at their exact repository-relative paths. The Larkspur and Mossbell Day property rows are outside those seven focuses, yet are relevant same-node context for the nominated saga travel script. This is the concrete refinement: selection by one operand should not erase the other operand of an explicitly nominated same-node relationship. It does not authorize following unselected destinations or reading script bodies.

## 3. Composition changes the design

| Candidate | Intellectual value | Decision |
| --- | --- | --- |
| Read the original scenes manually or repeat the existing scene-composition command | Strong direct alternative; sufficient for a small known task, no new product mechanism | Preserve |
| Merge all references into a universal dependency graph | Broad navigation but conflates declaration, local binding, configuration, inherited composition and runtime meaning; implies unearned coverage | Reject |
| Focused source-qualified multi-scene use inquiry | New reusable question about the same literal target's roles, actual consumer context and same-node configurations in explicitly selected sources | Select |
| Engine-driven scene expansion and actual playthrough | Stronger evidence of runtime composition, behavior and reachability | Different authorized target activity; not performed |

Implemented `semantic scene-resource-uses` in the existing semantic CLI. The [Godot source owner](../../src/sensemaking_skills/semantic_architecture/godot_scene.py) independently invokes the existing literal scene producer for each explicitly selected source (1..8), groups declarations, bindings and nominated properties by 1..8 selected resource paths, and returns exact tree membership, source identities and scanner issues. A source observation retains its own witness; resource ID equality across different scenes is not a join key. Same-node contexts group recognized bindings and nominated properties by the actual physical node-header line *within one scene*, when at least one matches a focus path. This preserves a useful unselected counterpart without expanding the scope of acquired resources. No observed edge is reclassified as a dependency or runtime transition. Missing focus observations are NO_RECOGNIZED_MATCH within the scanner's limited grammar, never proved absence. Selected-source failure refuses the query rather than silently dropping one scene.

The prior one-scene result remains unchanged. No new index, graph service, knowledge schema, automatic selector, generalized runtime analyzer or new Skill. Use exact committed object reads; per-scene bounds remain enforced. See [CLI reference](../cli-reference.md#focused-godot-scene-resource-uses). The workpiece's source observations precede this construction; the new command has not been executed on Atlas in this episode.

## 4. Development of the six intellectual directions

| Direction | Actual intellectual contribution and changed product |
| --- | --- |
| Complementarity | Source-local scene composition supplies precise observations; cross-scene relational inquiry supplies the receiving question. Neither substitutes for the other. |
| Emergence | The combination supports a higher-order authored-use question: compare several selected scenes by a shared target and recover node-local counterparts. The new command realizes the source projection, not runtime intelligence. |
| Transformation | A classification of references changes to an inquiry into intervention scope. The actual travel-property countercase changes the design from focus-only filtering to retention of paired node context. |
| Specialization | Use Godot scene-local IDs, literal project-relative paths, header identity and explicitly nominated properties; do not generalize Python import semantics to Godot. |
| Transfer | Adapt the prior evidence-composition operation (preserve roles and actual operands across composition) to selected scene evidence. Do not transfer digest-equality semantics, Git provenance findings or ecological mechanisms into Godot behavior. |
| Self-development | Refine the prior method: a focused projection must preserve a consequential counterpart when the receiving relationship requires both operands, even when one is not a nominated focus. This is an authored conditional method revision motivated by real source evidence, not proven later agent learning. |

The strongest direct competitor is careful manual reading of the same selected scenes. It can discover all these observations and may be faster for one case. The increment offers a repeatable bounded source representation and reduces the need to reconstruct role distinctions manually; no measured time saving is claimed.

## 5. Conditional learning and limits

Retain the transferable distinction in [Generative Method Design](../../skills/using-sensemaking/references/generative-method-design-v1.md): identify the new receiving question, preserve domain-specific roles, and retain a counterpart only when it enables a materially different question or judgment. Challenge an apparent relation with a case where both rows co-occur but the mechanism is absent; same-node configuration does not establish script consumption. Do not broaden a local source projection into an automatic graph, universal method, evidence rule or persistent schema. Later actual use can refine or retire the operation when direct reading suffices or source coverage proves misleading.

Source/diff review for the construction. Unit and synthetic evidence tests NOT_RUN under CLAUDE.md. No new CLI replay, raw-data or engine execution, cross-repository write, independent cognitive comparison, new performance evidence or later-agent use. The earlier source workpiece's pure-scanner execution remains its own evidence, not a new result. All six directions receive initial substantive integrated development; deeper capability growth requires consequential future work, not six more mandatory packages. PATH-1 reaffirmed; no Level-3 reopening.

**Subsequent substantive use (2026-12-06):** the [authored resource role
workpiece](2026-12-06-integrated-intellectual-practice-authored-resource-roles.md)
takes this actual prior operation into a materially different question:
shared presentation assets versus node-local configuration and gameplay
geometry. The original exact Causeway scene exposes a previously
unsupported nominated ExtResource-valued property. The resulting
implementation recognizes that role separately from direct instances
and quoted destination paths. The pure scanner and focused composition
were executed on the original scene bytes; the original December 4
observations and their claim ceilings remain unchanged.
