# Integrated intellectual practice — authored game composition

**Standing:** December 2, 2026. Sensemaking source before construction
`9ef8ed467f89f6e38b08098173c77dd9f2c1e8f2` (#1223; Product Validation and
Distribution passed). Atlas Midgard read-only source
[6aa20c8ea0a5bade61e39f634573d78309898cfb](https://github.com/ThorStarlord/atlas-midgard/tree/6aa20c8ea0a5bade61e39f634573d78309898cfb).
PATH-1 and ADR 0038 remain governing. No new Skill, product thesis,
target-repository write, game implementation, or independent cognitive
qualification.

## The actual product problem

A substantial agent activity is to understand how a real non-Python
software product is assembled before developing it. Prior source-route
construction operates on Python import candidates; treating those
relationships as universal would miss a Godot scene's authored
composition. The earlier
[Next-Outing Board](2026-12-02-generative-conceptual-composition.md)
motivates the receiving domain, but that candidate remains unexecuted.
The present responsibility is Sensemaking's product capability, not
adopting that candidate or qualifying it.

Alternatives: direct inspection is sufficient for a familiar small
scene; a full Godot parser or engine-driven object graph would support
stronger questions but adds acquisition and runtime obligations; a
whole-repository language-neutral dependency model would erase the
distinction between an external declaration, its actual scene binding
and a configured destination. Select a bounded literal scene view:
use the existing committed blob and tree-entry primitives, recognize
the authored scene relations and preserve exact provenance. Do not
derive a runtime or semantic dependency from a file reference.

## Retained product

`semantic scene-composition --scene-path FILE.tscn --ref REF --json`
selects one format-3 scene. `--project-root SUBDIRECTORY` selects a
nested Godot project explicitly. The exact regular project.godot
marker and scene are established at the requested commit, verified
literal scene bytes are read, and target path membership is checked
against that same tree. No checkout, index, target code execution or
engine is needed. The view keeps external declaration identity,
owning node, script or packed-scene instance binding and line
evidence distinct. Unsupported recognized forms, duplicate IDs
and unresolved bindings are disclosed. Neither the existence of a
file nor its authored reference establishes that Godot can load it.

The first actual inspection showed a material remaining question:
all three Chronos portal nodes have one script declaration, but
different destination paths. These paths are not external resource
bindings. Extend the same command with explicit nominations such as
`--resource-property target_scene`. It now returns independently
attributed literal res:// property rows for recognized nodes,
without guessing the meaning of arbitrary properties. Nonliteral
and unsupported nominated values are not assessed. Keep the
declarations and bindings unchanged by optional property nomination.
Limits: 512 KiB of scene bytes, 200 declarations, 200 bindings,
200 nominated property rows, at most five property names and 250
distinct target paths. Issue detail is bounded at 20. This is not a
full grammar, UID resolver, inherited-scene expander, dynamic-load
analysis, scene-transition simulator or complete dependency graph.

## Actual source use and returned evidence

Implementation inspected and exercised:
`src/sensemaking_skills/semantic_architecture/godot_scene.py`
at `8e062b1e0056bc0703eaaede81cf7b5ea839385b`,
Git blob `ee7ae69a79b86b0a7394fb5f1a8680f3771fb4dd` (12,987 bytes).
The initial and extended pure scanner ran on the original Atlas
scene bytes acquired through the GitHub connector; local module and
scene byte copies matched the Git blob identities. The committed
tree membership below was read separately from Atlas tree
`a907322eed946d73533cfb1cb66bbfe2715b8b14`.
This is actual source use of the pure analysis component, not a full
checkout/CLI wrapper run, fixture test, game execution or independent
agent trial.

| Scene | Git blob | Declarations | Node bindings | Nominated target_scene rows | Recognized issues |
| --- | --- | ---: | ---: | ---: | ---: |
| game/actors/player_proxy.tscn | 58e54272045624286ea745a3fddec5c10530e654 | 7 | 7 | 0 | 0 |
| game/chronos_archive.tscn | cf14d50fe136c5728056dda333b3db29b075cefd | 4 | 6 | 3 | 0 |

The Player Proxy root, Combatant, JobRuntime, LoadoutController,
AbilityExecutor, VanguardVariant and Visual own seven distinct
recognized script bindings. The Chronos Archive has a Player node
instantiating that scene, InputBootstrap and Camera3D scripts,
and three separately configured portal nodes binding the same
`game/scripts/runtime/chronos_portal_area.gd` (blob
`59f490cf9f4792359891e39b74ea50c80cf25701`).

| Chronos node | Source property line | Authored destination | Committed target blob |
| --- | ---: | --- | --- |
| CausewayRift | 66 | game/ruined_causeway.tscn | 30e5eb5538ee9481970b7b5bb61f0ed547c60188 |
| SilentArchiveRift | 79 | game/silent_archive.tscn | a5637f2a27ec2ed63fcdc0f265c7eeac9f76613f |
| HungerRift | 92 | game/mossbell_hunger.tscn | 324f31647315e34a8ec1a2181dae0c9edad62545 |

All 16 selected Atlas tree paths were inspected as regular mode
100644 entries. The precise union is **16 distinct paths**: the project marker,
two scene inputs, ten referenced script files, and three destination
scenes. The Player Proxy scene is both an input and a referenced
target. Thus the referenced target union has 14 paths. The source
observations show the composition, not successful resource loading,
the player's reachable context, portal eligibility or scene execution.
The CLI wrapper reuses the literal committed source helpers, but its
end-to-end operation against an Atlas checkout is not established
in this workspace.

The receiving architectural judgment is concrete: for a shared
Chronos portal behavior change, inspect the common script first
and preserve the three independent authored destinations; for a
specific destination change, inspect the corresponding node property
and its target. A player-behavior change may affect the same embedded
Player Proxy in multiple scenes; the observation does not enumerate
all consumers. Before changing the Next-Outing Board or current
travel behavior, inspect the applicable source and actual eligibility
authority rather than infer permission or readiness from a scene
reference. The stronger runtime question remains available to an
authorized Atlas context.

## Intellectual integration and reconciliation

This work did not need another named method. Divergence compared
manual reading, engine/parser acquisition and bounded authored
composition. Depth and adversarial reasoning separated resource
declaration, use, configuration, tree membership and runtime meaning.
Actual first use changed the construction: an ext_resource-only
view could not answer the destination question, so the explicitly
nominated property view was added and exercised on the same source.
Architecture synthesis reused the existing source-access boundary
without universalizing Python syntax or introducing a second
knowledge system. The result is a retained engineering capability
and an actual source-grounded choice, not a demonstration checklist
or evidence of independent agent intelligence.

Source and diff reviewed. Local unit/synthetic evidence tests NOT_RUN
under the existing owner construction policy; actual source analysis
as above was executed. Hosted checks remain in force. No Atlas writes
or Godot runs. The bounded responsibility is complete on integration;
the strategic state is reaffirmed, not reopened. A future case may
warrant more language-specific understanding, but another adapter is
not a mandatory next task.
