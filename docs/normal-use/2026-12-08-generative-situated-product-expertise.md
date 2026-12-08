# Generative situated product expertise — develop provisional product conceptions

**Standing:** 2026-12-08 owner-delegated continuation of the reconstructed
[developing-sensemaking specialist](../../.claude/skills/developing-sensemaking/SKILL.md).
Starting revision [82880ea1](https://github.com/ThorStarlord/sensemaking-skills/commit/82880ea108df6153640828847a441d10ccbaf0fa).
ADR 0038, Conception C, PATH-1 and [#1285](https://github.com/ThorStarlord/sensemaking-skills/issues/1285)
retained. No Level-4 change, new public Skill, other-target write,
reviewed knowledge admission, release or independent qualification.

## 1. Open-ended product inquiry

Load the reconstructed specialist and its two explanatory resources.
Recover CONTEXT, the realization model and roadmap, ADR 0029, the DTR
reference, actual prior developmental work and current implementation.
The specialist's supplied distinction between the intended accomplishment,
the intellectual transformation and the receiving relationship changes
the inquiry from extending a familiar scanner to asking what richer
beneficiary activity could be realized by the existing architecture.
Same active agent, not an independent fresh-context effect measurement.

Compare genuinely different directions:

| Direction | Potential value | Consequential limit / disposition |
| --- | --- | --- |
| Improve ordinary strategic return on a sustained mandate | R4-R6; useful next action in a changed context | Existing goal/capability evolution, handoff and method context already cover major source-side routes; independent actual later use remains open. Retain, not another return projection solely for assurance. |
| Enable provisional product-design development before technical commitment | R2/R3; compare rival intended experiences, develop assumptions and design, and carry useful intellectual objects without admitting them | Existing direct reasoning and detached knowledge proposals support construction; paired rehearsal largely projects BASE and mechanical observations rather than focal proposed authored content. Select a bounded design-bearing composition when the structured operands matter. |
| Introduce a persistent autonomous design workspace or ranking engine | More explicit central view of alternatives | No demonstrated need for a separate runtime; automatic semantic selection conflicts with current boundary. Direct and existing mechanisms remain strong alternatives. Do not build. |

The selected product possibility is an ordinary **revisable design-object
experience**. The beneficiary can hold the authorized end steady while
developing the intended experience and inspecting candidate relationships
before implementation. Product design, architecture, and technical
construction need not start at the same epistemic maturity.

## 2. Develop the actual conceptual alternatives

Take the real current mandate: develop a coherent integrated Sensemaking
product under its accepted thesis, not a sequence of locally correct tasks.
The question is whether the agent should primarily begin with a useful
vertical, or transform the intended design before selecting one.

A — **Vertical-first realization.** Recover a sufficiently developed
beneficiary experience, compare implementation routes, construct the next
independently valuable vertical and reconsider the evolving trajectory.
The decisive premise is that the intended design already discriminates
consequential architecture choices. Benefit: earlier tangible value and
feedback. Separating failure: all requested features work while the
intended experience was never sufficiently conceived.

B — **Revisable design-object practice.** When the intended design is
consequentially underdetermined, construct rival beneficiary experiences,
compare assumptions and proposed relationships, revise the intended
object, then construct a warranted vertical. The decisive premise is
that rival intended experiences demand materially different architectures
or a success-without-outcome countercase changes the design. Benefit:
avoid committing technical work to an inadequate conception. Separating
failure: speculative models and repeated critique postpone a sufficiently
grounded direct improvement.

These alternatives are not rival product theses or universally exclusive
methods. The generative judgment is a conditional synthesis: **develop the
object at the level at which consequential uncertainty actually resides**.
For stable intended experience, direct construction can be the best
intellectual and engineering activity. For competing experience
conceptions, the design itself must be developed; technical rehearsal
cannot resolve an end that is underdetermined. The ordinary transition
between them is warranted by the changed decision, not a required
phase. The new software affordance is optional for the latter case,
especially when multiple authors, exact candidate bytes or reused
relationships make manual association error-prone.

## 3. Realization design and actual owning seam

Source review at BASE:
[knowledge_intervention.py](../../src/sensemaking_skills/knowledge_intervention.py)
constructs detached patches from explicit proposal files, including
knowledge-only patches. It independently verifies exact candidate bytes
and preflight. [patch_rehearsal.py](../../src/sensemaking_skills/patch_rehearsal.py)
does not index candidate bytes; its single-pack mode exposes preflight
and a digest. Its optional relation delta is confined to incident
nominated BASE claims in a selected pack. [prospective_contrast.py](../../src/sensemaking_skills/prospective_contrast.py)
retains each side's preflight and path/claim/scene/route witnesses, but
not the actual focal proposed design records and incident relations.
[possibility_contrast.py](../../src/sensemaking_skills/possibility_contrast.py)
compares authored scenarios against committed candidate ecology, not
detached provisional design records. Direct reading of the drafts is
adequate for a simple case and remains supported.

The distinct desired receiving operation is a matched explicit question
about both candidate designs, whose contents remain associated with
their independently verified patch/pack identity. Compare (a) manual
inspection of drafts and verified preflights, (b) optional scoped
projection at the existing rehearsal seam, (c) constructing a candidate
graph/index or new design store. Select (b) for reusable candidate-local
inspection; reject (c) because it introduces larger scope and invites
conflating provisional and reviewed knowledge. The direct rival (a)
can still be preferable when the draft is small.

Add optional design_claims to single/paired rehearsal (CLI --design-claim,
1..8 exact IDs, one nominated new/updated pack per side). Reuse existing
authored parsers, validated preflight and verified byte digest; inspect
the selected pack after its mechanical preflight. Return normalized focal
authored records and incident direct relations ordered by ID, explicit
total/omitted counts and candidate-local status. A shared BASE goal can
be an endpoint without being authored in the candidate pack; distinguish
NOT_IN_SELECTED_PACK from NOT_ASSESSED. Same local ID is a nomination,
not proof of concept equivalence. Failed/unavailable preflight must not
yield negative presence claims. Compare exact ref, patch digest, pack
identity, preflight and ordered nominations per side. No global
neighborhood, indexing, acceptance, automatic ranking or authority.
No new command, storage schema or controller. Joint pack comparison,
full candidate ecology and automatic semantic comparison are not
part of this bounded mode.

## 4. Actual bounded exercise

Both #1342 canonical workflows passed:
[Product Validation](https://github.com/ThorStarlord/sensemaking-skills/actions/runs/47994281149)
and [Distribution](https://github.com/ThorStarlord/sensemaking-skills/actions/runs/47994281197).
Use the earlier checksum-verified #1341 distribution artifact 16135846952
and exact sdist sources: all four affected original code blobs match
#1342 BASE (prospective_knowledge.py 1d17773547275a08e450fd58b85d8b2cd99a6d98,
patch_rehearsal.py 977009c52de64cf492fb88a8a0b648a14cb445b8,
prospective_contrast.py bbb5529edee34a365ff488c961c53515f1f4b724,
semantic_cli.py 4291cbc5d8efb8f4fee22709f9b17d6301781720).
Full original clone failed DNS. Run the actual changed source overlay.

Construct a disposable Git checkout with two authentic, byte-exact
original source documents: coherent-product-realization-v1.md
b2d0a61a4268a286942d30e606c935097a202cd9 and specialist
sensemaking-expertise.md a1bf6e9eb916b8d57c0233ce2a380fec199fc7a4;
one explicitly scratch authored goal goal:provisional-development-judgment
derived from the accepted purpose, not a copied original full knowledge
pack or canonical new claim. Local scratch BASE
a4d4da6fbd6ececc51b20bffd2a943f8f520882e. The two actual authored design
alternatives above are detached proposals, each with two claims and
two direct relations, same alt:development-experience and shared goal,
distinct hypothesis ID and authored statement. Use existing
knowledge-intervention-draft to construct and preflight each.
Both DRAFT_WRITTEN/MECHANICALLY_VALID; identical selected destination
.sensemaking/knowledge/design.json, never applied to scratch active
checkout or real repository.

| Operand | SHA-256 |
| --- | --- |
| A pack | 285ba64c4593e8509d07dc88ec1a18e0c4c4bf144037047e249205bf5cb36c02 |
| A patch | 08be6d40283069bbf6986987a355ed495bd99d888655d6eabc790f2aae456566 |
| B pack | 51cf8e9c1239f9853802642e7e82939e963166549abe5a86eab3e4badf2abc00 |
| B patch | d2f453238d5098b9ad69260ebc68533b65011bcd486c868896bcf79b0ea71b5c |

Actual paired CLI with four design-claim nominations (the shared alternative,
goal and two hypotheses): both OBSERVED_PROPOSED_DESIGN, two direct
relations per candidate, zero omitted, exact patch/pack digests, distinct
statements and premise endpoints. The goal is not present as a record in
either selected pack but has one incident relation on each side. Each
other side's premise is NOT_IN_SELECTED_PACK, not an invalidated
hypothesis. Paired result 23,620 bytes SHA256
dd388fb5160f9855bcec473cb1f9fa4bed4494ec629173d1cf8a66cf5f20f167.
No candidate indexing/selection/action. Scratch checkout clean.
Legacy paired no-design-option output byte-identical on original
wheel and changed overlay (13,434 bytes, SHA256
706e913b553622270a15e2b5d5d4635cdc4ebde905c2b29a0a1b0d4aeab056d2).

Retained [targeted regression](../../tests/test_candidate_design_rehearsal.py)
exercises actual single and paired CLI, common ID with different
statements, common goal as incident endpoint, missing counterpart
record, bounded detail with exact omission, invalid preflight,
duplicate nomination and missing required co-design refusal, legacy
shape, clean checkout. With the existing scene and Godot realization
regressions: 3 passed in 3.09s. Compile check passed. The initial
exercise is on new single packs; existing-pack update behavior, joint
packs, larger-scale consumption and full original repo run are not
claimed tested. Tested four changed source blobs and regression identity
checked before integration.

## 5. Specialist and product realization review

Same-context Development Strategy Review using current repository v6
capability-realization operation. The specialist's product account
supports distinguishing a missing transformation from an inaccessible
resource, and a substantive design problem from a patch comparison.
The new design conception discriminates a concrete choice: whether
to build directly or develop rival experiences first. It makes a
credible use of the existing co-design architecture for an additional
intellectual accomplishment. The new projection is a bounded
enabling mechanism, not generative expertise by itself.
Direct reasoning and direct draft reading remain credible and might
be cheaper; no measured improvement in time, cognition or actual user
outcome. The common ID is explicitly a question operand, not concept
identity; invalid preflight produces NOT_ASSESSED and omits content.
No need to add to specialist instructions merely because it was used.
Retain the concrete conditional practice in the existing coherent
product realization and CLI references; no new standalone Skill.
Potential maintenance cost: another option on a large CLI; keep narrow,
opt-in and verify actual receiving value on later unfamiliar work.

No full local suite, manual CI trigger, independent actor, native
fresh-agent use or comparative qualification. The product-level inquiry
and useful construction advance R2/R3 within the scoped exercise.
R4-R6 same-context continuation and intellectual resource application,
not established independent learning. B1/B2 partial, B3 open, B4 not
reached. Keep PATH-1 and #1285; next use the richer design-object
practice when a real receiving product question warrants it, not
another mechanical rehearsal feature by default.
