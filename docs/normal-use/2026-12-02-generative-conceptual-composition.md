# Generative conceptual composition — continuity that restores agency

**Standing:** December 2, 2026. Actual same-agent source-grounded
intellectual work; new detached Atlas candidate patch, not applied or
accepted. Sensemaking main [20561af68bf549854200e1a4874ed0982cb72e07](https://github.com/ThorStarlord/sensemaking-skills/tree/20561af68bf549854200e1a4874ed0982cb72e07);
#1222 Product Validation, Distribution and Semantic Context Re-entry
all passed. Atlas read-only [6aa20c8ea0a5bade61e39f634573d78309898cfb](https://github.com/ThorStarlord/atlas-midgard/tree/6aa20c8ea0a5bade61e39f634573d78309898cfb).
PATH-1 and ADR 0038 unchanged. No new Skill, runtime controller,
ontology, strategy, target-repository write or independent cognition claim.

## 1. Compose the concepts rather than accumulate them

The earlier [earned dispensability](2026-12-02-cumulative-invention-earned-dispensability.md)
case asks how a contributor's accomplishment can make continued
intervention unnecessary. [Recoverable discrimination](../../skills/generative-understanding/references/conceptual-instruments.md)
asks whether a later person can recover why a choice made sense, rather
than merely its answer. [Conditional substitutability](2026-12-02-generative-abstraction-conditional-substitutability.md)
asks which outcome survives when a specific enabling relation is
unavailable. [Relational enablement](2026-12-02-generative-cross-domain-transfer-the-hand-that-could-not-come.md)
asks what changes around a valid capability so that it can become usable
without appropriating its owner. [Generative transformation](2026-12-02-generative-transformation-foundation-as-possibility.md)
treats a successful construction as material for new arrangements.

These interact, not as a five-step procedure but as a new explanatory
relation. A preserved accomplishment supplies continuity. A surviving
alternative or changed enabling condition supplies present opportunity.
Recoverable discrimination lets the recipient distinguish what changed
and decide independently. If the arrangement instead requires the
original contributor to repeat its decision or grant permission every
time, the apparent legacy has created continued dependence.

**Working concept: agency-bearing continuity.** Retaining a valid
accomplishment is developmentally valuable when it also supports a
recipient's ability to understand and choose a *different next action*
under changed conditions. That does not mean every accomplishment must
be reusable, every agent must be independent of all infrastructure,
or present resources can substitute for a missing historical fact.
This concept composes the earlier ideas into a new design object:
a return experience that preserves what happened, discloses what is
possible now and enables a legitimate choice without consuming the
accomplishment or binding its beneficiary to the previous choice.

A real countercondition matters. If a new choice is not actually
available, a display of possible choices is only misleading decoration.
A historical claim can be true even when no substitute exists; preserve
that history and report the constraint rather than manufacture agency.
If a decision is immediate and obvious, an elaborate historical record
may impede action. The relation is not a demand for universal redundancy
or memory.

## 2. A consequential receiving decision: the world-memory alternative

The original [Atlas October 28 architectural synthesis](https://github.com/ThorStarlord/atlas-midgard/blob/6aa20c8ea0a5bade61e39f634573d78309898cfb/docs/analysis/2026-10-28-world-memory-architectural-synthesis.md)
preferred a History-derived consequence catalog (B) over a second durable
world-state authority (C). It explicitly retained C and a condition for
reconsideration: an authored consequence needs a fact that History
does not hold. The [actual first-target application](prospective-reasoning-atlas-001.md)
records same-session source construction and three design changes,
not longitudinal memory benefit or independent agent use. The
[December 2 decision leverage reconsideration](../../artifacts/history/2026-12-02-reflective-judgment-decision-leverage.md)
identifies this non-History condition as exactly the kind of discriminating
knowledge worth retaining. Do not claim that this particular receiving
agent was blind to the earlier result.

Read the actual current source. [WorldConsequenceCatalog](https://github.com/ThorStarlord/atlas-midgard/blob/6aa20c8ea0a5bade61e39f634573d78309898cfb/game/scripts/progression/world_consequence_catalog.gd)
derives SHARED_COORDINATION from both Ruined Causeway and Silent Archive
History. [WorldConsequenceSite](https://github.com/ThorStarlord/atlas-midgard/blob/6aa20c8ea0a5bade61e39f634573d78309898cfb/game/scripts/world/world_consequence_site.gd)
displays that consequence in present context, not Chronos. Separately,
[RegionalPreparationCatalog](https://github.com/ThorStarlord/atlas-midgard/blob/6aa20c8ea0a5bade61e39f634573d78309898cfb/game/scripts/progression/regional_preparation_catalog.gd)
derives availability from actual unbreached CONNECTED Hearths and
service eligibility from actual Hearth state. It stores no new
availability state. Route Support needs Causeway; Archive Intel needs
Skald Archive; Relief Support needs both. The selected regional
preparation can be unavailable; active_modifiers returns defaults in
historical context or for unavailable selection.
[PlayerProfile](https://github.com/ThorStarlord/atlas-midgard/blob/6aa20c8ea0a5bade61e39f634573d78309898cfb/game/scripts/progression/player_profile.gd)
already stores History, Hearth state and selected regional preparations
under distinct existing authorities. [Living Continuity](https://github.com/ThorStarlord/atlas-midgard/blob/6aa20c8ea0a5bade61e39f634573d78309898cfb/docs/decisions/living-continuity-network-model.md)
explicitly calls for new durable network representation only when
existing authority cannot truthfully represent it.
[Civilizational biography](https://github.com/ThorStarlord/atlas-midgard/blob/6aa20c8ea0a5bade61e39f634573d78309898cfb/docs/decisions/civilizational-biography-and-collective-accomplishment.md)
and [Belonging and Homecoming](https://github.com/ThorStarlord/atlas-midgard/blob/6aa20c8ea0a5bade61e39f634573d78309898cfb/docs/decisions/belonging-homecoming-and-continuity-after-absence.md)
protect remembered accomplishment, present applicability and freedom
after absence; real-world elapsed time is not fictional failure.

The original condition has become relevant: a player may need to know
an actual non-History fact to decide the next outing. But that does not
imply the originally retained architecture C should be adopted.
The fact may already have its own legitimate authority. A better
receiving discrimination is **not in History versus not representable
by existing authority**. This is a refinement of the earlier rationale,
not an overwrite or ratification of a new Atlas decision.

Consider three concrete arrangements:

- A: use only completed Saga History as the readiness signal. Simple,
  but the same History can coexist with different current preparation
  availability. It cannot answer the actual next-outing question.
- B: make a separate civic-world state track remembered restoration
  and present service readiness. It can express the desired view but
  duplicates independently authoritative facts, creates drift risk
  and may force a return player to repair an invented obligation.
- C: compose the existing historical, operational and player-selection
  authorities at a *receiving activity*. This preserves the earlier
  derived-only history architecture and supplies a new practical view.
  It does not claim all future non-History consequences can be expressed
  this way. If the player actually chooses a permanent rebuilding outcome
  not represented anywhere, a new durable owner may be necessary.

Select C for an actual candidate, not a new product framework. The
original more ambitious durable option remains retained, not rejected
forever. If a different scene genuinely needs an unrepresented choice,
reopen the architectural judgment.

## 3. Actual authored construction: the next-outing board

The [Larkspur Commons scene](https://github.com/ThorStarlord/atlas-midgard/blob/6aa20c8ea0a5bade61e39f634573d78309898cfb/game/larkspur_commons.tscn)
already provides a Hearth Commons board and a station interaction.
[OrdinaryLifeStation](https://github.com/ThorStarlord/atlas-midgard/blob/6aa20c8ea0a5bade61e39f634573d78309898cfb/game/scripts/world/ordinary_life_station.gd)
dispatches an alternate interaction only when alternate_action_text is
nonempty. [LarkspurMorningCircuit](https://github.com/ThorStarlord/atlas-midgard/blob/6aa20c8ea0a5bade61e39f634573d78309898cfb/game/scripts/world/larkspur_morning_circuit.gd)
has an existing primary status-board result, current support HUD and
capability markers. The current regional_support_name can describe
an active or strained selection or report no available capability.
The player cannot infer all current preparation alternatives from a
single strained selection. The source already has most of the
information needed: avoid another overview UI or a new state authority.

The candidate is a two-view board, with no new quest or obligation.
L preserves the existing authored regional status result exactly.
K optionally reads **the next-outing choices**:

- What survives: "Both crises remembered" only when the actual
  SHARED_COORDINATION derived consequence is active.
- What is currently selected: a known selection, explicitly marked
  unavailable where appropriate; absence or unrecognized stored
  choice is separate.
- What else is available: actual catalog-derived choices, and whether
  any of the existing eligible Hearth preparation services can be used.
  This is not a travel-route or physical-access guarantee.
- No real profile or historical context: no fabricated readiness;
  present-day preparation is not active in historical context.

The new view does not select a preparation, grant an item, claim a new
historical accomplishment, award a civic score, require a return trip,
or assume participation in the original Saga. The existing service
continues to own actual selection; the player may keep the current
build, use an eligible service, or leave. The accomplishment remains
meaningful even if every present capability is unavailable.

[Detached candidate patch](2026-12-02-generative-conceptual-composition/atlas-next-outing-board.patch)
is authored against the two exact target files at 6aa20c8ea0a5bade61e39f634573d78309898cfb, with
literal source context and hunk offsets. It is an actual implementation
proposal, not just pseudocode. It changes the existing scene's
alternate action and controller's read-only text calculation; all
other world state and existing primary interaction remain as before.
The patch is retained in Sensemaking only, not committed or applied
to Atlas. In an authorized Atlas checkout at that revision, inspect it
and use the usual target-specific checks, including layout and actual
scene interactions, before adopting it. Do not export Sensemaking's
local construction test exception to Atlas.

Representative source-derived situations (hypothetical legal inputs,
not generated save files or executed gameplay):

| History | Current supporting Hearths | Stored preparation | Candidate view and player possibility |
| --- | --- | --- | --- |
| Both Sagas | Both connected, eligible service | Relief Support | Both crises remembered; Relief selected; three available choices; keep or change. |
| Both Sagas | Causeway connected, Archive breached, eligible service | Relief Support | Same history; Relief unavailable; Route Support remains a possible choice. No automatic replacement. |
| Both Sagas | Neither connected | Relief Support | Same history; Relief unavailable; no regional choices. The historical accomplishment is not erased. |
| Causeway only | Causeway connected, eligible service | None | No combined-history claim; Route Support available; selecting is optional. |
| Both Sagas | Both connected, no eligible preparation service | None | Remembered history, three capability choices; no eligible service for selecting now. |
| Historical context | Any | Any | New view does not surface present-day preparation as active. |
| Profile missing | Unknown | Unknown | Current choices unavailable. |

The fifth separating case is why availability alone is not agency:
even a valid alternative needs its legitimate receiving occasion.
Likewise, the second case is not a claim that an actual currently
released route will produce this state; it is a conditional contrast
under inspected authority. The existing label bounds are 860x64 design
units before wrapping; the longest candidate result, scaling and
coexistence with companion reaction text need actual visual inspection.
An interaction result is a snapshot when read; no new continuously
updating board or transaction is implied. A player should re-read or
use the actual service if profile changes. If the extra view is
redundant with an existing useful equipment/preparation view in play,
retain the simpler original board instead. No Godot test, scene
capture, engine parser or application check was executed in this
workspace.

## 4. Return the intellectual construction to Sensemaking

The board is a concrete composition, not a metaphor for an index.
Its two views show why historical integrity, present evidence and
independent action must not be collapsed into one standing.

A source-grounded receiving agent has an analogous choice. The
[handoff continuity projection](../../src/sensemaking_skills/reentry_context.py)
can recover explicit committed claims without a semantic index.
[Revision comparison](../../src/sensemaking_skills/continuity_revision.py)
can compare nominated receipt end commits and current source entries,
and optionally enrich that comparison through existing indexed
knowledge. [Portable handoff](2026-12-02-generative-strategic-intelligence-portable-source.md)
can carry explicitly nominated Skill source. These are complementary
routes to different evidence, not substitute proofs of current
semantic truth or independent learning. Where an agent can inspect
the actual sources directly, do so: the direct original-decision and
current-implementation reconstruction in sections 2–3 was sufficient
for this question. No new handoff flag is warranted. The agent's
receiving choice is the outcome, not a new ceremony for retrieving it.

Concrete conceptual interaction:
earned dispensability plus conditional substitutability exposes that
a successful accomplishment need not keep its original intervention
available; recoverable discrimination plus transformation changes
the old question from "is the durable option due?" to "does any
existing authority already represent the new fact?"; relational
enablement plus resilience identifies service eligibility as a
separate condition; abstraction plus architecture synthesis turns
those distinctions into an actual two-view, read-only candidate.
Removing any of the required distinctions changes this construction:
without preserved history it erases the accomplishment; without
current alternatives it cannot restore choice; without service
eligibility it promises action it cannot deliver; without refusal it
creates a compulsory next task. This is a combined result, not a
new mandatory checklist.

The same idea can guide an Auteur scene where a true craft-mark
remains valid while the apprentice's current availability changes:
the new event need not be another certification or another request
for labor. A later character might use the mark to choose a different
safe lesson rather than demand the original worker. That possibility
already overlaps the earlier [Mark Facing the Water](2026-12-02-generative-transformation-foundation-as-possibility.md);
do not produce a redundant manuscript solely to fill a domain quota.

## 5. Reconciliation

The previous successful construction became a new source-grounded
receiving question and an exact target-source candidate patch.
The practical discovery is a finer condition for revisiting the
durable-state alternative, not independent proof that persistent
memory improved a later agent. Do not invent a broader method,
automatic opportunity generator, world-state ontology, coordination
protocol or new Skill. Retain the new discrimination in the existing
Generative Understanding worked reference, and the full design and
candidate where a real receiving project can inspect it.

The selected ordinary responsibility is complete once integrated.
Product direction REAFFIRM; no new Level-3 frontier. Source/diff
review performed; Sensemaking local unit and synthetic tests NOT_RUN
per CLAUDE.md. The candidate patch is not run or validated by
Sensemaking CI. No Atlas application, runtime, player feedback,
independent agent outcome, author adoption, release or other-repo
mutation is claimed.
