# Integrated intellectual practice through construction — complementary interventions

Date: 2026-12-02. Starting source: main at
8fe46d8407a8fda1320f9398fe793c38c8bf726b (#1195).
ADR 0038 and PATH-1 remain governing. The owner delegated integrated
generative design, developmental construction and adaptive intellectual
economy through useful work, not a new set of methods. Only Sensemaking
is modified. Prior #1195 canonical
[Product Validation](https://github.com/ThorStarlord/sensemaking-skills/actions/runs/46811311485)
and [Distribution](https://github.com/ThorStarlord/sensemaking-skills/actions/runs/46811311500)
passed.

## A new productive activity, not another evaluation surface

The existing pair of exact-BASE rehearsals supports a choice between
different architectural realizations. However a useful design inquiry
does not always end with A or B. An agent may discover that a good
part of A and a good part of B address different necessary
responsibilities, and wish to construct C. The concrete problem is
not general patch merging: prepared changes may already be explicit,
disjoint and mutually complementary, but their isolated outcomes
cannot establish the behavior or validity of the new arrangement.

Prior [paired co-design actual use](../../artifacts/history/2026-12-01-transformative-design-paired-codesign.md)
reported a real six-path complete construction that passed pack
preflight, and the same pack alone that did not validate because its
supporting evidence was missing. It also reported a real joint
two-pack construction compared with one isolated dependent pack.
These observations are mechanical and historical, not independent
beneficiary qualification. They show why individual validity is
neither the right criterion for all complementary design components
nor a substitute for joint validity.

At the pinned starting source,
[paired rehearsal](https://github.com/ThorStarlord/sensemaking-skills/blob/8fe46d8407a8fda1320f9398fe793c38c8bf726b/src/sensemaking_skills/prospective_contrast.py)
compares explicit patches and returns evidence, while
[knowledge intervention draft](https://github.com/ThorStarlord/sensemaking-skills/blob/8fe46d8407a8fda1320f9398fe793c38c8bf726b/src/sensemaking_skills/knowledge_intervention.py)
constructs a detached patch from explicit working-file mappings.
Neither directly constructs and verifies a joint patch from two
already prepared patch operands with their distinct provenance.
Existing joint rehearsal can assess an explicitly authored combined
patch and partition it afterward; that remains a viable direct route.

## Integrated generative design

Consider the activity of an agent revising an architectural repair:
it has separately prepared a change in source and an attributed
knowledge proposal describing it. It can preserve both, abandon
either, or create a new coherent candidate containing both. The
important conceptual distinction is **complementary realization**,
not just alternative ranking. Compare actual arrangements:

- A or B only: a useful narrow intervention when the rest is
  unnecessary; may fail to express a needed joint obligation.
- Manual combined patch with one existing rehearsal: efficient when
  the agent already knows the union is faithful. This is the serious
  simpler rival, not a deficient method.
- Explicit disjoint composition (selected): preserve the two
  captured operands, compare their independently observed exact
  source versions with a new joint rehearsal, and publish a detached
  joint artifact if its limited mechanical checks permit.
- General-purpose semantic merge, conflict resolver or automatic
  hybrid chooser: could support overlapping implementations but
  cannot preserve architectural meaning merely by merging bytes;
  would widen scope and decision authority. Do not build it here.

The synthesis makes the relationship between design and evidence
concrete: an isolated proposal can be mechanically incomplete
without being a worthless design component. A component's isolated
validity also does not justify its inclusion in a joint candidate.
A new configuration has its own obligations. The agent selects
the meaningful complementary components; the tool constructs only
the explicit disjoint realization and verifies it.

The selected arrangement reuses the exact committed-source
identity, disposable admission, Git scope, pack preflight and
call-contract owners. It writes an external patch rather than a
report alone. A short shared exclusive patch writer preserves
the existing output behavior. No new method, schema, state machine,
controller or automatic prioritization.

## Developmental construction: source-bound workpiece

The actual historical [PR #1011](https://github.com/ThorStarlord/sensemaking-skills/pull/1011)
merge ddccfe08d9c4b7fca64730cae9821772cd9eeed9 has first parent
c1f95ed50a0791a57faa4e96bba2e6415df446e8. The exact Git comparison
returns six paths, one new knowledge pack and five source/evidence
paths. The pack's cap:prospective-definition-comparison cites
src/sensemaking_skills/patch_rehearsal.py, the added comparative
construction history and the CLI contract. Thus it is an actual
example of a candidate whose evidence cannot be separated from
its configuration without changing admissibility. Use Git to
derive both fragments, not invented fixture bytes.

Run with a Sensemaking installation that contains this increment,
from a target Git checkout with the historical commits available.
Choose an external directory (the following POSIX example uses
a temporary one outside the checkout):

```bash
base=c1f95ed50a0791a57faa4e96bba2e6415df446e8
target=ddccfe08d9c4b7fca64730cae9821772cd9eeed9
scratch=$(mktemp -d)
pack=.sensemaking/knowledge/comparative-prospective-construction.json
git diff --no-ext-diff --no-textconv --no-renames "$base" "$target" -- \
  STATUS.md \
  artifacts/history/2026-11-27-comparative-prospective-construction.md \
  docs/cli-reference.md docs/semantic-architecture/persistent-knowledge-cli.md \
  src/sensemaking_skills/patch_rehearsal.py > "$scratch/a.patch"
git diff --no-ext-diff --no-textconv --no-renames "$base" "$target" -- \
  "$pack" > "$scratch/b.patch"
sensemaking-skills semantic intervention-compose --repo . --ref "$base" \
  --patch-a "$scratch/a.patch" --patch-b "$scratch/b.patch" \
  --knowledge-pack-b "$pack" --output "$scratch/c.patch" --json
```

The expected discriminators are five source/evidence paths attributed
to A, one pack attributed to B, exact before/after versions for all
six, NOT_REQUESTED for A, and a joint preflight that can differ from
B's isolated outcome. Prior #1189 observed the pack-alone failure and
full success on actual historical operands. At original construction, this invocation of the new command had not
been executed. The later developmental replay below exercises a
three-component arrangement using the same historical source. A useful follow-up
actual use would compare every joint file digest with the historical
Git version, check both separate statuses, check the written patch
digest and preserve the active checkout. If the joint result is not
mechanically valid, do not publish a candidate merely because the
historical full patch was valid.

A second inspected source case is the exact five-path change
868685766197e400ca1901a3863d22a6f3a4a54f ->
75247e50e343f77b1e1cff2f124421bfa83c6852. It adds
fixed-target-comparison-method.json, updates possibilities.json
and adds two source history records. Both the new method pack and
the changed capability-learning possibility cite the new
premise-sensitive-developmental-reconsideration.md. Nominate the
packs on their respective sides, allocate the supporting source
files to one disjoint component or the other, then jointly preflight
both; the earlier actual comparison makes this a meaningful
composition question. No new replay or success is claimed.

The implementation preserves exact component file identity and
the complete joint rehearsal. It does not infer semantic compatibility
of disjoint files, even when each parses and all packs validate.
An optional joint contract set exposes direct changed-file calls
under the combined arrangement, rather than adding isolated
observations. A future independently warranted overlap construction
would require an explicitly authored resolved patch and its own
mechanics; a future developmental sequence would need actual
intermediate-state obligations. Neither is necessary for this
present useful slice.

## Adaptive intellectual economy

Used the existing generative architecture distinction from #1195
(shared purpose versus candidate-local realization) to formulate the
third-candidate activity, then concrete consequence reasoning to
distinguish isolated and joint admissibility. Actual historical
source and prior mechanical results determined the scope. The
existing patch and knowledge boundaries supplied the construction;
there was no reason to rerun priority framing, a broad divergence
funnel, a complete architecture analysis, a new method trial or a
strategic reopening. Direct manual composition was seriously
considered. For a single readily inspected patch it may be the
better route. Three rehearsals are intentional only when independent
component provenance and context-specific preflight matter. No
latency, total cost or cognitive advantage has been measured.

The reusable lesson is a modest intellectual result, not a new
general procedure: consider a constructive combination when the
credible candidates supply different useful obligations; assess the
new arrangement rather than treating each isolated verdict as its
final value. Keep the simpler alternative. Existing synthesis
instruments already express this; no shared method revision is needed.

Retain the product increment and this scoped practice record.
PATH-1 reaffirmed; no other repository write, protected transition,
automatic decision or independent qualification. Local unit and
synthetic tests NOT_RUN per CLAUDE.md; exact source/diff review only.

## Actual developmental reuse and an evidence-only counterexample

The [actual execution](https://github.com/ThorStarlord/sensemaking-skills/actions/runs/46817550263)
ran the public command at exact Sensemaking revision
`785bf66cf10425b2fcd79a42b02940e74bb34b8b`, with the historical BASE
and TARGET above. The completed #1011 contribution was used as material:
its one implementation file, four other source/evidence files and one
knowledge pack were extracted separately from real Git history. The
first two parts were composed into a five-file detached draft, then
the actual written draft was composed with the pack on the same BASE.

| Actual arrangement | Component preflights | Joint preflight | Output |
| --- | --- | --- | --- |
| Implementation + evidence (5 paths) | NOT_REQUESTED / NOT_REQUESTED | NOT_REQUESTED | DRAFT_WRITTEN |
| Intermediate draft + pack (6 paths) | NOT_REQUESTED / NOT_VALIDATED | MECHANICALLY_VALID | DRAFT_WRITTEN |
| Evidence + pack, without the implementation (5 paths) | NOT_REQUESTED / NOT_VALIDATED | MECHANICALLY_VALID | DRAFT_WRITTEN |

Every reported before/after digest matched the corresponding historical
Git blob (or absence for an addition); the full and intermediate written
patch digests matched their reports, and the second invocation's A digest
matched the first output. The actual run also verified the evidence-only
output and clean active checkout. The source file
`src/sensemaking_skills/patch_rehearsal.py` has different bytes in BASE
and TARGET and is absent from the evidence-only patch. The pack's code
authority for `cap:prospective-definition-comparison` names that file.
The exact same proposed knowledge can therefore pass the scoped
mechanical admission with either the inherited BASE code or the newly
constructed implementation. This is not a validator defect: preflight
does not establish the meaning or adequacy of a source citation.

**Retained construction:** reuse the already returned successful
preflight local-path inventory and verified component scope to partition
checked local evidence into immediate A, B and unchanged BASE origins
in `intervention-compose`. An agent comparing the two valid drafts can
see which cited paths are actually brought into the new arrangement,
without another source read or rehearsal. The projection includes
local evidence, owned paths and mechanically checked code/policy/test
authority paths collectively; it does not distinguish individual claim
roles or infer whether an inherited path is sufficient. Keep the
original manual path/source inspection as the simpler alternative when
the evidence is obvious. Preserve the successful draft bytes, existing
preflight semantics and output conditions; do not reject unchanged
authority automatically. The new projection itself was source/diff
reviewed and is separate from the earlier observed composition behavior.

**Developmental consequence:** a detached construction can be a useful
operand, not just a terminal draft. A different arrangement with the
same mechanically valid knowledge may realize a different capability
or none at all. For recursive use, retain intermediate reports when
their provenance matters; each new invocation independently checks the
same exact BASE and sees only its immediate components. No automatic
dependency inference, method registry, new Skill, semantic approval,
or action authority follows. Manual combined patch plus one rehearsal
remains potentially cheaper. This is one scoped actual historical use,
not a general multi-step cost or cognitive advantage claim.
