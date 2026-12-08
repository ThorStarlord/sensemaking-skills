# Value-led development — architectural intervention scope

**Standing:** owner-approved developmental correction and ordinary construction,
December 8, 2026. BASE [bd80b0d](https://github.com/ThorStarlord/sensemaking-skills/commit/bd80b0df0f7ba4b1c1c5ef0a74051711e812f15d).
[#1285](https://github.com/ThorStarlord/sensemaking-skills/issues/1285), PATH-1,
[ADR 0038](../adr/0038-long-horizon-adaptive-strategic-development.md), and
[local construction policy](../../CLAUDE.md) remain governing. No thesis
revision, reviewed knowledge admission, independent qualification, release,
host installation or Atlas write.

## 1. Correct the developmental relationship

The previous [continuation record](https://github.com/ThorStarlord/sensemaking-skills/issues/1285#issuecomment-7504923765)
correctly separated later practical work from independent qualification and
prepared a useful receiving mandate. Its overbroad no-additional-work decision
was not supported: the unavailable independent receiving context does not show
that other worthwhile product responsibilities are exhausted. Both canonical
[#1337](https://github.com/ThorStarlord/sensemaking-skills/pull/1337) checks
passed and the [actual operation](https://github.com/ThorStarlord/sensemaking-skills/actions/runs/47967820136)
succeeded. Retain these local results and all claim ceilings.

The governing lesson is **developmental inversion**: support or demonstration
of intellectual development can become a substitute for valuable construction
and actual intellectual activity. This is a conditional diagnostic, not a
claim that every supporting improvement is worthless. The product strategy
already requires reciprocal product and cognitive development. The
[construction guidance](../value-directed-continuous-construction.md#avoid-developmental-inversion-2026-12-08)
and [local build loop](../agents/build-loop.md#do-not-let-qualification-determine-the-construction-frontier)
now make the distinction operative at open-ended continuation. Do not create
another method, controller, qualification gate or mandatory broad review.

## 2. Reopen opportunity discovery, not the product thesis

Inspect current product purpose, STATUS, realization roadmap, current
long-horizon reconciliation, source relationships, prospective intervention,
Godot composition, knowledge architecture and reviewed record landscape.
This is a bounded whole-product opportunity pass, not an exhaustive inventory
or an assertion that prior Level-3 commitments are invalid.

| Materially distinct option | Value and limitation |
| --- | --- |
| Continue independent method qualification | Would support transfer claims; executor unavailable, and unrelated construction need not wait. |
| Compose existing detached intervention and prospective claim comparison | Supports consequential alternative implementation choices; current producers already cover recent authored alternatives. A new concrete beneficiary decision is needed before extending them. |
| Expand reviewed product knowledge and semantic exploration | Can reveal design opportunities; current product-outline, context and possibility ecology already permit it. Do not invent an additional knowledge representation or admit speculative records to fill a quota. |
| Develop domain-grounded architectural intervention reasoning | Use an actual software object's architecture to distinguish shared behavior from local configuration. The existing Godot scene producer exposes a specific limitation in discovering the relevant scene population and comparing configuration witnesses. |

Select the fourth as a retained, reversible capability. It has direct practical
value for a developer selecting a local or shared change, exercises earlier
intellectual understanding, and does not depend on an independent actor.
A more conservative manual inquiry is sufficient for a single question, but
does not retain the useful repeatable cross-scene operation. A generic
dependency/impact graph or automatic safe-edit recommendation would require
runtime, inheritance, dynamic loading and wider-language semantics not
established here. Reaffirm PATH-1 as beneficiary-grounded development;
no new strategic state machine or global future freeze.

## 3. Actual design judgment from a new receiving question

Use the prior [December 4 composition](2026-12-04-generative-intellectual-composition-scene-resource-uses.md)
and [December 6 authored-role development](2026-12-06-integrated-intellectual-practice-authored-resource-roles.md):
separate shared implementation, authored receiving role, node-local configuration
and actual mechanical authority. Their source observations concerned travel and
visual assets. Apply the distinction to a different concrete decision: if the
Ruined Causeway should have a different viewpoint, should a developer change
the shared camera script or its local configuration? This is a prospective
software design case, not a claim of a current owner request to change Atlas.

Atlas remains read-only at [6aa20c8e](https://github.com/ThorStarlord/atlas-midgard/tree/6aa20c8ea0a5bade61e39f634573d78309898cfb).
The recursive committed tree returned without truncation and contains 21
`.tscn` leaf paths under `game/`. Nine inspected exact original scene sources
declare `game/scripts/fixed_isometric_camera.gd`: larkspur_commons (line 7),
larkspur_hunger (7), larkspur_morning (5), mossbell_day (7), mossbell_hunger
(7), silent_archive (7), ruined_causeway (7), main (4), chronos_archive (6).
This is a lower bound on declarations, not a claim of complete binding or
runtime coverage. The original [shared script](https://github.com/ThorStarlord/atlas-midgard/blob/6aa20c8ea0a5bade61e39f634573d78309898cfb/game/scripts/fixed_isometric_camera.gd)
exports offset and follow_smoothing; _ready and _process consume offset to
derive camera position relative to the target. Three inspected original
scenes have distinct scene-local identifiers binding the shared script:

| Original scene | Binding | Authored local value |
| --- | --- | --- |
| [Ruined Causeway](https://github.com/ThorStarlord/atlas-midgard/blob/6aa20c8ea0a5bade61e39f634573d78309898cfb/game/ruined_causeway.tscn#L396-L400) | line 398, 5_camera | offset = Vector3(10, 12, 10) at 400; target_path at 399 |
| [Chronos Archive](https://github.com/ThorStarlord/atlas-midgard/blob/6aa20c8ea0a5bade61e39f634573d78309898cfb/game/chronos_archive.tscn#L101-L105) | line 103, 4_camera | same offset at 105; target_path at 104 |
| [Main](https://github.com/ThorStarlord/atlas-midgard/blob/6aa20c8ea0a5bade61e39f634573d78309898cfb/game/main.tscn#L159-L163) | line 161, 2_camera | same offset at 163; target_path at 162 |

A local change to Causeway's authored offset is a different intervention from
changing the shared camera positioning algorithm. Changing the script default
alone need not alter an authored offset, and changing the algorithm may
alter other scenes. If the goal is a scene-specific viewpoint while preserving
the shared tracking behavior, prefer the local override candidate; verify
actual visibility, collisions, control mapping and camera behavior in Atlas
before applying it. If the desired behavior is a shared camera algorithm, the
population of authored bindings and actual consumers becomes a required input.
Do not conflate declaration, binding, authored expression, effective value and
runtime experience.

The existing scene-resource-uses command needs 1..8 already-known scene paths;
even the nine directly inspected declarations cannot fit in one selected set.
Its focused contexts retain resource properties and script bindings, not the
actual authored non-resource offset expression. The useful new operation
combines bounded discovery and node-local authored expression witnesses:
given a shared resource, discover its candidate scene population and inspect
the local configuration at a recognized use. It enables a materially
different decision, not merely retrieval of an earlier lesson.

## 4. Construction and limits

Extend the existing command rather than add an engine, schema or generic
reverse dependency resolver. For example, on a checkout containing the actual
Atlas revision, run:

```text
sensemaking-skills semantic scene-resource-uses --repo <atlas-checkout> --ref 6aa20c8ea0a5bade61e39f634573d78309898cfb --scene-scope game --resource-path game/scripts/fixed_isometric_camera.gd --node-property offset --node-property target_path --node-property follow_smoothing --json
```

Explicit selection remains 1..8 distinct paths and strict failure, mutually
exclusive with a directory scope. The directory must be a literal committed
directory within the nominated project (or its root), with a regular
project.godot. Enumerate exact committed tree leaf names, no replacement
objects or checkout filter reads. A scope with zero or more than 64 .tscn paths
refuses with a clear alternative; within the bound every candidate path is
represented. A failed scene stays NOT_ASSESSED in both scene and resource
views, never NO_RECOGNIZED_MATCH. Existing unsupported forms and issue bounds
remain visible. No automatic traversal of submodules, inherited scenes or
referenced resources.

Optional named node properties retain literal single-line authored expression
text up to 1024 characters, at most five names and 200 rows per scene. Preserve
line/node identities and original scene blob/digest, co-occurrence with
focused resource roles, separate resource-role witnesses and raw expression
meaning. Do not infer default, effective, evaluated, inherited or consumed
values. An absent authored row is not a negative runtime claim. The same-node
co-occurrence still requires reading the consuming script. Existing calls
without the new options keep their original result shape and scan semantics.
No target write, new reviewed knowledge or permission. No automatic
architectural intervention verdict.

## 5. Development Strategy Review and return

Same-context review; independent actor surface unavailable. The original
stopping decision is corrected without claiming all previous work lacked
value. Challenge a scoped inventory containing a nonregular, oversized or
unsupported scene: preserve the unassessed path instead of hiding it or
reporting negative evidence. Challenge a global script with per-scene
overrides: retain authored expressions without treating them as effective
runtime values. Challenge a very large directory: refuse instead of returning
an arbitrary truncated population. Review found an integration defect in the initial construction: the node-context
accumulator initialized only the original binding and resource-property buckets,
so the new node-property rows would raise KeyError. Initialize the encountered
bucket without adding empty configuration keys to legacy output. Preserve the
existing strict explicit comparison and exact committed source boundary. Direct source inspection
remains a viable competitor.

Actual source inspection establishes the nine declaration witnesses and the
three binding/configuration witnesses; it does not establish new command
execution. Source/diff review only for this implementation. Local unit and
synthetic tests NOT_RUN under CLAUDE.md; new CLI, performance, engine behavior,
independent transfer and comparative benefit NOT_RUN/NOT_ASSESSED. Existing
hosted CI unchanged. No Atlas modifications. R2/R3 scoped actual design
judgment and source-level capability construction, R4/R5 use of prior
source and consequential continuation; R6 same-context intellectual return,
not independent learning. B1/B2 partial, B3 open, B4 not reached. Keep #1285,
#872/#873/#874, #917 and RC5 open under their own evidence conditions. Next
normal use of the bounded capability on actual authorized work; continue
other genuinely warranted product opportunities without waiting for independent
qualification.

**Subsequent capability-realization assessment (2026-12-08):** [Actual bounded exercise and corrective development](2026-12-08-capability-realization-assessment.md) supersedes the new-operation NOT_RUN standing only for its explicitly reconstructed partial Atlas input and focused synthetic mechanical cases. The actual #1339 distribution ran against all 21 inventoried original scene names with three acquired exact source blobs; 18 were explicitly unassessed. Two actual camera binding/property witnesses recovered, and the missing-only configuration inquiry exposed a lost focus context. The correction retains the recognized bound node and distinguishes per-name authored-expression observations. Exact original full-tree execution, runtime gameplay, independent appropriation and comparative benefit remain unassessed. The original historical construction policy/receipt is preserved.
