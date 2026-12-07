# Integrated intellectual practice — authored resource roles and localized architectural change

**Standing:** December 6, 2026. Sensemaking BASE
[f8342e40](https://github.com/ThorStarlord/sensemaking-skills/commit/f8342e405bc290793df34b09b5d7cc76b2e04314),
PR #1321; Product Validation and Release Candidate Distribution passed
(47724542312 and 47724542268). Continue the owner-authorized integrated
practice under [#1285](https://github.com/ThorStarlord/sensemaking-skills/issues/1285),
[ADR 0038](../adr/0038-long-horizon-adaptive-strategic-development.md),
PATH-1 and local review/merge discipline. Atlas Midgard is read-only at
[6aa20c8e](https://github.com/ThorStarlord/atlas-midgard/tree/6aa20c8ea0a5bade61e39f634573d78309898cfb);
no Atlas change, Godot execution, release, host installation, new Skill
or reviewed-knowledge admission.

## 1. Meaningful accomplishment and prior intellectual return

A software agent considering a change to the visual identity of one
Causeway location must distinguish changing a shared asset, changing
a reusable dressing algorithm, changing one node's configuration, and
changing gameplay geometry. The [December 2](2026-12-02-integrated-intellectual-practice-godot-scene-composition.md)
and [December 4](2026-12-04-generative-intellectual-composition-scene-resource-uses.md)
workpieces distinguished declaration, instance/script binding and authored
literal destination; the latter developed same-node counterpart
composition. Read and use those actual prior conclusions, not an
inherited task list. Their governing operation is to preserve the
distinct roles and actual operands while letting a shared target
produce a focused architectural question. Their literal-path-only
property representation cannot recover a PackedScene assigned through
ExtResource. This is a new receiving question, not replay of the travel
case or a reason to implement a universal resource graph.

**Evidence available at the decision:** original
[Ruined Causeway](https://github.com/ThorStarlord/atlas-midgard/blob/6aa20c8ea0a5bade61e39f634573d78309898cfb/game/ruined_causeway.tscn)
(26,943 bytes, Git blob 30e5eb5538ee9481970b7b5bb61f0ed547c60188)
and [KitBoxDressing](https://github.com/ThorStarlord/atlas-midgard/blob/6aa20c8ea0a5bade61e39f634573d78309898cfb/game/scripts/visual/kit_box_dressing.gd)
(blob 988e3c08c6a788e0791cc9ec5c7ffed190e98d74).
The current released build artifact
[16018833210](https://github.com/ThorStarlord/sensemaking-skills/actions/runs/47724542268/artifacts/16018833210)
provided a source distribution and wheel; SHA256SUMS verification passed.
The scanner and CLI source from the distribution matched the BASE Git
blobs 8e2e76f1579568fa140374a8791cc053226ddfaa and
77f77801ff6c2c4bf23899698c30894efccc09e1. A local byte copy of the full
original scene matched its Git blob, not an extracted fixture. Direct
GitHub clone failed DNS; the connector supplied original evidence.

## 2. The developed architectural design, not just an evidence report

The actual mechanism is **configuration-mediated reuse with distinct
mechanical authority**. A shared dressing script attaches to specific
body nodes and selects a resource through a node-local assignment.
The same resource can serve a different role at another node.

| Actual authored relation | Witness (Causeway lines) | Architectural consequence |
| --- | --- | --- |
| Six ground dressing nodes use one floor PackedScene through `piece` | 476, 485, 494, 503, 512, 521; declaration 19 | Changing the shared floor asset's bytes affects the candidate presentation inputs of all six observed floors, not only the bridge. |
| Each of the six also sets `variant_piece` and `edge_piece` | 478/480 through 523/525; declarations 20/21 | A visually compatible replacement must consider base, variant and foundation together; the assignment roles are not interchangeable. |
| Four gate dressing nodes use one wall_gated PackedScene | 558, 564, 570, 576 | A local gate appearance request need not imply a shared gate asset or gate-rule change. |
| Two cover dressing nodes use crates as `piece`, while CampCrates directly instantiates the same declaration | 544, 551, 587; declaration 24 | Global crates replacement spans both procedural mesh fitting and an ordinary packed-scene instance. One declaration or one binding count understates the relevant intervention scope. |
| One WorldEnvironment resource assignment | 411; declaration 17 | A nominated resource property need not occur on a node with a script binding; it remains meaningful independently. |

This yields concrete rival changes for a prospective bridge-specific
art direction: (A) replace shared floor GLB, (B) replace the common
dressing algorithm, (C) nominate a bridge-specific compatible
base/variant/foundation resource combination and reassign only
BridgeGround/Dressing, (D) modify the parent physical geometry.
For an objective limited to local presentation with existing gameplay
geometry preserved, choose C as the architectural design; it localizes
the authored change without duplicating the fitting mechanism. A global
art-direction request can make A appropriate, a general change in
fitting semantics can warrant B, and a real traversability redesign
can warrant D. No new art assets or game-side patch are authorized here;
the selected software implementation is the Sensemaking capability
that makes this architectural distinction recoverable. Existing
direct source inspection remains a strong alternative.

The script makes this more than a declaration comparison:
[`_ready`, lines 24–39](https://github.com/ThorStarlord/atlas-midgard/blob/6aa20c8ea0a5bade61e39f634573d78309898cfb/game/scripts/visual/kit_box_dressing.gd#L24-L39)
reads its parent's BoxShape3D and scale, hides the parent's ordinary
mesh children, and selects the floor or row algorithm. The
[floor algorithm, lines 42–70](https://github.com/ThorStarlord/atlas-midgard/blob/6aa20c8ea0a5bade61e39f634573d78309898cfb/game/scripts/visual/kit_box_dressing.gd#L42-L70)
fits repetitions using the base tile AABB and uses that tile's
transform for variants; the
[edge and row algorithms, lines 74–118](https://github.com/ThorStarlord/atlas-midgard/blob/6aa20c8ea0a5bade61e39f634573d78309898cfb/game/scripts/visual/kit_box_dressing.gd#L74-L118)
use their own bounds and fitting dimensions. The
[mesh extractor, lines 135–149](https://github.com/ThorStarlord/atlas-midgard/blob/6aa20c8ea0a5bade61e39f634573d78309898cfb/game/scripts/visual/kit_box_dressing.gd#L135-L149)
instantiates the PackedScene to take its first matching mesh descendant;
it can return null. The fitting routines immediately call get_aabb()
on base/edge mesh results and divide by dimensions. A replacement must
supply the expected mesh and suitable nonzero dimensions, orientation
and compatible variant footprint. A resource may exist and be declared
while failing those conditions. Source inspection establishes the
visible algorithm and the conditional requirement, not imported GLB
contents, actual render fit, load success, gameplay neutrality or
runtime collision equivalence. The script's presentation-only comment
is not proof of every asset's runtime effects. This is a substantive
software-design relation: preserving a boundary between presentation
and mechanics does not remove the receiving component's asset contract.

Tree-entry inspection at the exact Atlas tree
a907322eed946d73533cfb1cb66bbfe2715b8b14 confirms the scene, project
marker, script, environment, and all six selected GLB assets are
regular 100644 Git blobs. Examples: floor
953468a2f75ae10a673f7f064ccea4b088628f53, variant
5c1379a202cb5caf95eee3b114d44036fd68481b, foundation
4a699d17ff33a8d27715f02491069c6ed066cadb, crates
7f273be5ebd143b58135ecc1d061d22a633cad92. This is tree membership,
not a runtime import or validity claim.

## 3. Selected construction and actual exercise

Compared alternatives: (1) direct source reading, adequate for a
one-off; (2) treat every ExtResource expression as a binding or make a
generic dependency graph, which erases assignment role and could
mistake subresource/internal expression syntax for node configuration;
(3) extend existing explicit property nomination, resolve direct
ExtResource identifiers within the recognized declaration inventory of
the same scene, and reuse existing focused role/same-node composition;
(4) full Godot parsing or engine expansion, warranted for a different
runtime question but not for this bounded source accomplishment.
Select (3). Preserve the existing 512 KiB and row/path limits, literal
res:// rows, direct script/instance bindings, target tree membership,
unresolved status and original source witnesses. No new CLI, schema
registry, index, routing, Skill or graph. The two existing commands
now recognize direct external assignments and expose the identifier,
unique recognized declaration status/line, authored URI and target
candidate path, separately from literal paths. Missing/duplicate
recognized declarations remain unassessed; a found declaration with
unsupported path is not a resolved path. Do not follow the target
or execute its contents. See [CLI reference](../cli-reference.md#godot-scene-composition).

**Actual executed source comparison** on the full original scene,
using the BASE scanner and the changed scanner with
`resource_properties=("piece","variant_piece","edge_piece","environment","target_scene")`:

| Output | BASE | Candidate |
| --- | ---: | ---: |
| External declarations | 31 | 31 (equal rows) |
| Script/instance bindings | 79 | 79 (equal rows) |
| Nominated quoted literal path rows | 2 | 2 (equal rows) |
| Nominated external property paths recovered | 0 | 27 |
| Nominated unassessed rows | 27 | 0 |
| Recognized issue total | 27 (20 details displayed) | 0 |

Default pure scanner payloads were equal on this scene. The actual
focused composition functions recover six same-node floor contexts,
four gate contexts, two cover contexts with the crates property plus
one separate direct CampCrates binding, and fourteen contexts when
focusing the common dressing script plus base floor. The environment
property remains an ordinary observation. Source-level roles, not
runtime consumers. Pure scanner and focused functions executed; the
full scene-composition/resource-uses CLI against the original Atlas
checkout and engine NOT_RUN. No fabricated runtime/effectiveness
comparison, no unit/synthetic tests.

## 4. Actual systematic/adaptive composition on this construction

The PR #1321 scope instrument was actually run through the current CLI
on the real two-file candidate diff in an isolated local Git import
of the verified published source distribution. This is an honest
local derivative, not the original source repository or original Git
history. Local BASE ec5ccf305e57b9f5440338c25fd4e2a1b787d5bf,
TARGET 8b301e202c857028542567028ae73ae4de7af48c; source snapshot digest
47358d5a8bdbbe44e196bf9082551295d5fe123328c68a04b0780e03a20cdd64.
The candidate scanner/CLI code blobs at that point were
e15b77a0adf4d9e25c5ad68c4b3cb71e358d1977 and
343c6b37425e66654a3a16186e341c85e79b3784. With max-paths=1 the
view selected godot_scene.py and disclosed one omitted path, with
both changed paths uncited in the distribution-only knowledge context.
The matching full packet was 12,491 bytes; the scope view was 7,222
bytes. BASE/TARGET, snapshot digest, review scope and truncation
matched. Product semantic coverage remained false; ownership and
contract/constraint/decision categories were NOT_ASSESSED. This
exposed the need to inspect semantic_cli.py and original repository
authority rather than infer clearance from zero affected records.
Explicitly selecting the omitted CLI path recovered its scope with
other_changes_assessed=false and the same snapshot; inspected its
actual diff (two help strings, no caller behavior change). Original
GitHub sources supplied the separate authority/evidence inquiry.
No source-acquisition savings or cognitive superiority claimed.

A separately downloaded authentic Nov 29 review packet predates
snapshot_digest and cannot directly feed the current pure scope
projection (KeyError on that field). This is outside the documented
same-producer contract; do not fabricate a digest, silently drop
source identity, or build historical-packet migration absent a
real consumer requirement. The successful current CLI run supersedes
that attempted execution route, not the historical artifact.

## 5. Review, integrated expertise and developmental return

Same-context Development Strategy Review (independent context not
available) retained the bounded scanner extension and identified a
claim-boundary correction: "unique" is unique among recognized
declarations, not engine-level or exhaustive uniqueness. Clarify the
limits and doc; explicit script nomination may overlap a direct binding
witness, not produce independent evidence. Retain the existing source
contract and default pure scanner results. The consumer's actual mesh
and fitting requirements defeat a simplistic "presentation-only means
any asset is safe" judgment, and were integrated in the chosen
architectural alternative. The two original shipped code blobs match
the compared distribution and the changed functional implementation
was exercised on exact Atlas bytes. The final clarification changes
a limit string, not the scanner operation. This is constructive
criticism in the same context, not independent conceptual criticism.

The substantive intellectual outcome is configuration-mediated reuse:
shared implementation, resource identity, assignment, receiving
algorithm and gameplay authority can vary independently. A local
substitution is warranted only if the actual receiving role and
protected relations survive; a globally shared replacement requires
considering all relevant use roles. Same-node co-occurrence itself is
insufficient: read the actual consuming code when the design depends
on consumption. Preserve direct inquiry and rival design under
variation; do not install a compulsory method or equate every
configuration with runtime behavior. This develops the existing
December 4 workpiece's conditional relationship into an actual
different receiving result. A future visual refinement can compare
local vs shared assignments; if the question concerns traversability,
follow actual physical and encounter contracts instead.

| Developmental mission | Returned accomplishment / boundary |
| --- | --- |
| I — integrated workpiece | Actual design choice, implemented source capability and executed authentic source result; scope-only exercise on real candidate. |
| II — critical independence | Same-context source-based criticism changes contract wording and asset design conditions. A genuinely separate agent remains unavailable; no independent result. |
| III — cumulative substantive expertise | Concrete explanatory account of configuration-mediated reuse and receiving asset contracts, integrated into existing source-role case continuity. |
| IV — developmental continuity | Later receiving inquiry actually reads and adapts the December 2/4 source-role operation; exact original scene and old/new implementation used. This is attributed subsequent use in this engagement, not an independently isolated agent's appropriation or qualification. |

Advance R2/R3 scoped actual source comprehension and construction,
R4/R5 through recovered source and actual continuation, and R6 through
attributed later appropriation of the earlier resource-role distinction.
Do not equate this with completion of R2/R3/R6 for all intended
conditions. Native installed-skill discovery on the owner's host,
independent review, full Atlas CLI, runtime gameplay and sustained
independent return remain open. B1/B2 partial; B3 advances in
attributed continuity but remains open; B4 not reached. Preserve
#872/#873/#874 and RC5. No separate experiment or another universal
scope artifact warranted by these actual results. Source/diff review
and local compile checks, local unit/synthetic NOT_RUN, existing
hosted CI in force. Retain PATH-1 and the existing product target.
