# Situated Sensemaking development and capability realization

**Standing:** 2026-12-08, owner-approved local development/verification refinement.
BASE [daf06a28](https://github.com/ThorStarlord/sensemaking-skills/commit/daf06a28102ee799e5d8f9727d286fcf5787d579).
[#1285](https://github.com/ThorStarlord/sensemaking-skills/issues/1285), PATH-1,
ADR 0038 and protected authorities retained. No Atlas writes, new registered
Skill, reviewed knowledge admission, host installation, release or independent
qualification.

## 1. The actual development arrangement

The owner asked whether a coding agent knows enough about the whole
Sensemaking product when implementing a capability, and whether each new
executable capability should receive a small functional check and a substantive
assessment. The previous [architectural intervention scope workpiece](2026-12-08-value-led-architectural-intervention-scope.md)
was source-reviewed and merged, but its specific new CLI path remained unrun.
The general hosted Product Validation and Distribution have both since
passed; they do not establish that path was exercised on Atlas.

The historical October 25 blanket local-test exclusion overcorrected against
verification displacement. Refine `CLAUDE.md` to default to proportionate
bounded functional checks for new/changed executable behavior, adding a small
regression when warranted. Keep prompt merge after clean review and available
local checks without waiting for the full hosted suite, preserve CI and
qualification boundaries. Update active local guides, not historical receipts.
This supports value-producing construction rather than introducing another
test campaign.

Construct a repository-local [developing-sensemaking](../../.claude/skills/developing-sensemaking/SKILL.md)
specialist with a selective context map and direct-source fallback. Its
responsibility is situated product development, not executing a fixed
checklist or duplicating the portable controller. Recover the actual target,
product purpose, architecture, intellectual resources, source identity,
technical contracts and protected authority at the appropriate depth.
Choose local mechanism or composition from actual consumers. Native
repository-local discovery is possible where supported; native host
loading is not established by source presence. No new registered or shipped
Skill ID; independent installable package is separate.

Develop [capability realization assessment](../candidate/development-strategy-review/references/focused-review-methods.md#capability-realization-assessment)
as a focused operation of the existing Development Strategy Review v6
candidate. It compares the intended beneficiary accomplishment with actual
exercise, then develops the limiting relationship. The normal broad review
obligation remains. A separate standalone Skill is not yet necessary:
the focused method is directly usable and has a real initial application.

## 2. Actual bounded exercise of PR #1339

Acquire the distribution ZIP [16131564359](https://github.com/ThorStarlord/sensemaking-skills/actions/runs/47981994504/artifacts/16131564359)
from exact canonical [Distribution run](https://github.com/ThorStarlord/sensemaking-skills/actions/runs/47981994504)
and verify archive SHA-256
`f81dde207d459985f6a549d3e0bff62fcb704be51e60d963b34debc5aece458a`.
The included SHA256SUMS check passed for wheel
`70e295d9ac29d14220680dab31b7925db566a31846a07f813ee41e3db1c39041`
and sdist
`7d3ab3f7cc7ce3989f3162fbb6c370920c93efd306044dec1db873b39214257a`.
Run installed CLI locally with Python 3.13 and available Click/PyYAML
6.0.3 (dependency path supplied after initial missing-YAML failure).
The sdist Godot implementation Git blob
`6b1a8f03774db59e679bce881344e781bb9b7292` matches the exact committed file.
[Product Validation](https://github.com/ThorStarlord/sensemaking-skills/actions/runs/47981994808)
passed at that canonical revision. These are distinct evidence sources.

Original Atlas [revision 6aa20c8e](https://github.com/ThorStarlord/atlas-midgard/tree/6aa20c8ea0a5bade61e39f634573d78309898cfb)
has 21 committed `.tscn` leaf paths under game/ (untruncated connector
tree). Direct Git clone failed DNS. The connector returned exact original
scene and script text. Four locally acquired files were checked using
`git hash-object` against their original identities:

| Original path | Exact Git blob |
| --- | --- |
| game/chronos_archive.tscn | cf14d50fe136c5728056dda333b3db29b075cefd |
| game/main.tscn | 2436e02fcc5f40a1743883e33b9eaea4c1100b9b |
| game/actors/player_proxy.tscn | 58e54272045624286ea745a3fddec5c10530e654 |
| game/scripts/fixed_isometric_camera.gd | 1c99533fa7a6280615b08c48ee0719fc5361e94e |

Construct a scratch Git tree with all 21 original scene path/blob identities,
the camera script, and project.godot's original tree-entry metadata.
The other 18 scene blobs were deliberately unmaterialized; other resource
entries were not reconstructed. Project marker bytes were not acquired.
The reconstructed local commit is `d6e7efa96e6fda30d44a90b92d89b9d951c401b0`
(tree `e1ef3529f7b4c62219d7518eecb7a329b6bc3e13`).
This is not the original Atlas commit or complete original tree: it is
an explicit partial authentic-source exercise and an unavailable-blob
boundary case, not a claim of full Atlas scan. Do not infer original
membership or absence for unmaterialized dependencies.

Execute actual `semantic scene-resource-uses --scene-scope game
--resource-path game/scripts/fixed_isometric_camera.gd --node-property offset
--node-property target_path --node-property follow_smoothing --json` on the
scratch commit. Assertions PASS: 21 inventory paths, 3 scanned, 18
NOT_ASSESSED in both scene/resource views, two RECOGNIZED_MATCH and one
NO_RECOGNIZED_MATCH (player proxy). Chronos camera binding 103,
offset 105; Main binding 161, offset 163; both `Vector3(10, 12, 10)`;
target path witnesses 104/162. Matching target blob; zero issues in
three scanned files. No action or runtime claim. 12,764-byte JSON,
SHA256 `b761adb796d984a19ff23fda5bcf96c2b0b36c08c611c567619e41750531a962`.
Conflicting scope and explicit selection refused; strict explicitly
selected unmaterialized scene refused. Prior direct-source observations
of nine declarations and three camera offsets remain their own evidence,
not reproduced in this partial runtime.

## 3. Develop the capability through its use

The intended decision is not merely retrieving resource rows, but choosing
a local override versus a shared change. The actual shared camera script
exports offset and follow_smoothing (initializer 12.0) and uses the latter
in the interpolation weight. Neither of the two acquired scene sources
authored follow_smoothing at the recognized bound node. Ask only for
`--node-property follow_smoothing`. Before correction, all three scanned
scene node_contexts were empty, including the two known camera bindings.
The resource observations still exposed bindings. This is a real
capability-level inadequacy, not necessarily a parser or source identity bug:
the useful pairing disappears precisely when the receiving question
concerns the potential absence of an authored local override. The
10,773-byte before result SHA256 is
`2f6fc7fbef3cc89403a19fb80d631b2388b4634b4368027887842c8ad177ee93`.

Compare (a) telling the receiving agent to manually join the binding
and property observations, (b) evaluating inherited/effective property
defaults (requires Godot semantics, script evaluation and broader source
coverage outside this operation), and (c) retaining recognized focused
nodes for named-property inquiries and differentiating the observations
of each name. Select (c), at the existing `_focused_node_contexts` seam.
It makes the beneficiary's decision operands visible without inventing
runtime/default semantics. No new acquisition, evaluator, schema version,
registry, or separate command.

For each nominated property on a recognized focused node, retain raw
authored rows and witness lines. Return one of four scoped assessments:

| Assessment | Meaning |
| --- | --- |
| RECOGNIZED_AUTHORED_EXPRESSION | One recognized expression witness |
| MULTIPLE_RECOGNIZED_AUTHORED_EXPRESSIONS | Several recognized expressions; not resolved |
| NO_RECOGNIZED_AUTHORED_EXPRESSION | No row recognized for that name on the node, not proof of absence |
| NOT_ASSESSED | A recognized nominated property row is unsupported |

Recognized declaration-only uses do not invent a node; uninspectable
scenes remain unassessed; unrelated nodes do not become focus nodes.
Without node-property nominations preserve the previous shape and limits.
The value is a more usable intervention comparison, not semantic inference
from missing syntax. To change only one scene's tracking behavior, inspect
its actual binding, the script's consuming code and candidate local setting;
a shared default change requires considering every relevant consumer and
actual effective settings. No change to Atlas was requested or applied.

## 4. Bounded correction verification

Use exact #1339 sdist source and the changed Godot module overlay, not
claiming a freshly built canonical distribution. Corrected Git blob
`8a6589a87893aeb15496cf4f20095858ef9d3a6e`.
A single retained [synthetic regression](../../tests/test_godot_scene_realization.py)
(Git blob `9547ea31f1a5632f87e3ee7bbb2b5791b32700bf`) uses actual CLI
and disposable Git repository with nine bound scenes, declaration-only,
no match and unsupported-format scene. It distinguishes present,
missing, multiline unsupported and duplicated authored properties;
asserts 12 inventory, 11 scanned, 1 unassessed, explicit legacy mode,
explicit named mode, incompatible selectors and strict rejection.
The regression failed on original source (new observation missing), then
passed after correction: `1 passed in 0.52s`. This fixture is not Atlas or
independent qualification.

Re-exercise the authentic partial source case on corrected overlay:
same 21/3/18 accounting, both bound camera nodes retained for missing-only
follow_smoothing, each observation NO_RECOGNIZED_AUTHORED_EXPRESSION with
empty witness lines, and original offsets recovered in all-property inquiry.
12,416-byte after missing-only JSON SHA256
`60095581ffe67ec4d336bcc111b045bb2481cf09641e96242c4bce235606b911`;
13,701-byte all-property after JSON SHA256
`191596845ef942800865e5f54045e31d7370e6800e9bdf832192ae0f7d429709`.
Original explicit no-new-options output byte-identical before/after:
4,179 bytes SHA256 `3292ed88d5594288a2b2c4b29b10e49d8cab927254bdd81f2335201bf5d188db`.
The larger result intentionally preserves missing-property decision context.
It is not measured agent utility or general performance improvement.
No full local suite or engine playtest, full exact Atlas scan NOT_RUN.
Native local Skill invocation in a separate agent remains NOT_ASSESSED.

## 5. Review and developmental return

Same-context Development Strategy Review, using original source/receiving
case, changed source and observed before/after results. Intent: more
coherent situated product development and proportionate capability exercise.
The local specialist navigates authoritative current sources; it is not
itself new effective competency evidence. Verify the changed method's
scope does not create an independent qualification claim or blanket test
gate; preserve the broad review obligation. Correct the scope/property
limitation at its owning projection instead of adding a new mechanism.
Review the negative/multiple and no-option cases, preserve actual role
distinctions and independent decision authority. Retain the bounded
improvement. The historical partial Atlas test is explicitly not a pass
of the intended full original-repository criterion.

R2/R3 scoped direct design and functional realization; R4/R5 same-context
continuation and source-informed choice; R6 method/resource development and
application to the concrete gap, not established independent learning.
B1/B2 partial, B3 open, B4 not reached. Maintain #1285, #872/#873/#874,
#917 and RC5 boundaries. The next actual original full checkout may exercise
the full scope; that unavailable evidence does not prevent independently
warranted new product work. Exercise the local specialist on later
substantial capabilities; revise it when actual receiving activity exposes
context acquisition or application failures, not automatically after every
patch. Reassess whether capability-realization assessment deserves a
standalone Skill only if actual use reveals a distinct reusable specialist
responsibility beyond the current focused operation.
