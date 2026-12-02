# Consequence depth, reflective judgment and synthesis — when evidence changes meaning in transit

**Date:** 2026-12-02 (owner local date). **Baseline:** Sensemaking main
a1d20ea1b9aca221e1fe7cb125f2cdbae463a276, after #1190 and #1191. Owner-authorized concentrated development
of Depth Exploration, Reflective Judgment and Architecture Synthesis.
No other repository is a write target. ADR 0038 and PATH-1 remain
controlling. The work below is source inspection, conditional intellectual
construction and a bounded code change. It is not an observed customer
incident, independent capability comparison or empirical proof of
cognitive improvement.

## Begin with a real choice, not a general impact list

The [Reflective Judgment review](../../artifacts/history/2026-12-02-reflective-judgment-decision-leverage.md)
at the baseline examines the existing local-memory architecture. It
reaffirms selective retention while refining the criterion from fidelity
alone to marginal future decision leverage. Its audit adds an evidence
basis that compares the historical review's actual citations with indexed
assessment membership even when the outer consequence list is limited.
The [prior compound capability workpieces](2026-12-01-compound-intellectual-capability-practice.md)
develop ordinary success and changed access. Here the material question
is different: can the *meaning of the evidence available to a later
decision* change merely because it travels through a different view?

Inspect the exact governing
[knowledge contract](https://github.com/ThorStarlord/sensemaking-skills/blob/a1d20ea1b9aca221e1fe7cb125f2cdbae463a276/skills/repository-semantic-steward/references/knowledge-contract.md)
and [ontology, section 7.1](https://github.com/ThorStarlord/sensemaking-skills/blob/a1d20ea1b9aca221e1fe7cb125f2cdbae463a276/docs/semantic-architecture/prospective-reasoning-ontology.md).
One assessment is an attributed observation resolving one prediction
through its consequence_ref attribute, a recognized status and an explicit
references edge. Supersession changes active membership, not historical
authorship or the earlier observation. Actual later choice remains the
agent's responsibility.

The real retained
[assessment pack](https://github.com/ThorStarlord/sensemaking-skills/blob/a1d20ea1b9aca221e1fe7cb125f2cdbae463a276/.sensemaking/knowledge/consequence-assessments.json)
contains a candidate-recall assessment originally marked NOT_OBSERVED
and a later correction marked NOT_YET_OBSERVABLE. Both explicitly refer
to the same prediction, conseq:candidate-recall-in-later-discovery.
The correction supersedes the earlier observation. The earlier
[November 22 review](https://github.com/ThorStarlord/sensemaking-skills/blob/a1d20ea1b9aca221e1fe7cb125f2cdbae463a276/.sensemaking/knowledge/decision-reviews.json)
cites the correction, and the December 2 review preserves that limit.
These are facts of authored records, not a new observation of later recall.
Other named predictions concern persistence authority, knowledge-surface
bootstrap, prospective memory reuse, citation noise and maintenance burden.

## Depth: follow an interpretation through successive consumers

First proposed failure: an observation references two different predictions;
a broad standing calculation accepts both while a focused review only
uses the declared prediction. The broad consumer appears less strict.
However, [validate_consequence_assessment](https://github.com/ThorStarlord/sensemaking-skills/blob/a1d20ea1b9aca221e1fe7cb125f2cdbae463a276/src/sensemaking_skills/semantic_architecture/knowledge.py#L129)
requires the matching relation and expressly rejects other consequence
targets for an actual assessment. The ordinary indexed state cannot
contain that counterexample if validation was successful. **Withdraw
that as a diagnosis of normal valid-snapshot behavior.** Do not add
a new validator to repair a condition already refused.

Develop the nearest permitted neighboring case. The validator returns
early when assessment_status is absent; an ordinary observation can
mention a consequence without becoming a consequence assessment.
Generic references and supersedes relationships have uses outside
consequence standing. The baseline
[assessment_supersession function](https://github.com/ThorStarlord/sensemaking-skills/blob/a1d20ea1b9aca221e1fe7cb125f2cdbae463a276/src/sensemaking_skills/semantic_architecture/consequence_standing.py)
only checks the observation kind and equal consequence_ref attributes,
not whether either record has a recognized assessment status or the
matching prediction reference. Nothing in the inspected snapshot
validator prohibits a plain observation with that attribute from
participating in a generic supersedes edge.

Consider a **conditional** later observation O that discusses a
decision-related update, mentions the real candidate-recall prediction,
and supersedes the correction as an ordinary historical observation.
O has no assessment_status. This is an analytical counter-world, not a
new committed record, actual command run or report that O exists.

| Transition | Concrete conditional consequence |
| --- | --- |
| Creation | O is an ordinary observation; its new information need not resolve the predicted benefit. No new assessment is warranted by the hypothetical premise. |
| Full indexed standing | The earlier supersession code can mark the actual correction inactive. O is not itself in assessment_history because it lacks a status. The older assessment was already superseded, so the prediction could now appear SUPERSEDED without an eligible active replacement. |
| Focused review evidence | The historical review scopes its input to actual assessments with matching references. O is absent; the correction can remain active. The two views can disagree about the same authored review, even though display bounds did not change the original records. |
| Context re-entry | The context-for consumer uses the full supersession map when annotating anchored evidence. The correction could be marked inactive there, while a focused review still presents it as active. |
| Later review production | The direct historical decision-review producer uses the same full supersession map and can reject a citation of the correction as inactive. A source-faithful agent may be unable to retain its actual evidential rationale. |
| Return to the development trajectory | An agent might spend effort rediscovering evidence or narrow a choice because it mistakes the missing active assessment for a change in what was observed. This final effect is a conditional risk; no such agent choice is observed. |

This is a representation-driven consequence chain. Its load-bearing
distinction is not "all observations should be stricter" but whether an
endpoint has the **role that the relationship presupposes**. Even when
the original observation is real, a later interpretation of supersession
can change the apparent evidential picture without any new assessment
of the predicted outcome. More durable memory can therefore create
additional work if a receiving view confuses roles; better fidelity alone
would not repair that mechanism.

Scope and stopping conditions: the full/scoped difference is traced from
the source, not executed or measured. An actual qualified later
assessment can legitimately replace the correction; a generic
observation with a different target, no supersedes edge, or no matching
consequence_ref does not create the same old-code path. Actual evidence
may justify changing a preference regardless of these mechanical
memberships, but that is a different responsibility. No numerical
likelihood, agent effect or observed user harm is inferred.

## Reflective judgment: change the intervention when the first premise fails

The first apparent candidate was to repair a permissive broad assessment
join. The validator rules out the particular cross-target counter-world
in admitted snapshots; the expected normal-use value of that change
alone was therefore weaker than it initially appeared. The adjacent
supersession case changes the object of the judgment. Instead of asking
which projection is more defensive, ask which record is entitled to
participate in the existing assessment-specific relation.

Consider no change (preserves code simplicity; leaves a source-level
role mismatch), consumer-by-consumer filtering (addresses individual
views; the producer and context may still disagree), an expanded
generic schema (would constrain legitimate ordinary observations), and
one shared role-qualified membership calculation. The latter preserves
ordinary observations and existing schema, addresses the direct historical
producer as well as full/scoped projections and gives a precise repair
condition. A direct source-based manual review is still a credible
fallback. The preferred change is a bounded evidence-interpretation
repair, not a new semantic reasoning engine or general validation layer.

Reconsider the judgment if a real existing consumer uses intentional
partial inputs without the corresponding prediction/edge, if a valid
historical assessment no longer appears, or if this relationship is
already guaranteed by an uninspected boundary. Such a result changes the
specific implementation, not the product purpose. The earlier #1191
memory-retention selection and historical review remain intact.

## Architecture synthesis: preserve meaning at the shared boundary

The relevant responsibilities in the current implementation are
[consequence standing](https://github.com/ThorStarlord/sensemaking-skills/blob/a1d20ea1b9aca221e1fe7cb125f2cdbae463a276/src/sensemaking_skills/semantic_architecture/consequence_standing.py),
[context projection](https://github.com/ThorStarlord/sensemaking-skills/blob/a1d20ea1b9aca221e1fe7cb125f2cdbae463a276/src/sensemaking_skills/semantic_architecture/knowledge_architecture.py),
[historical decision-review admission](https://github.com/ThorStarlord/sensemaking-skills/blob/a1d20ea1b9aca221e1fe7cb125f2cdbae463a276/src/sensemaking_skills/decision_review.py)
and the [existing typed validator](https://github.com/ThorStarlord/sensemaking-skills/blob/a1d20ea1b9aca221e1fe7cb125f2cdbae463a276/src/sensemaking_skills/semantic_architecture/knowledge.py).
The producer reads exact committed authored packs rather than an admitted
complete indexed snapshot; its own admission conditions matter.

Selected concrete design:

- A shared linked-assessment membership function identifies observations
  with a canonical assessment status, one matching consequence reference
  and a target that is a hypothesis. It is the relational membership
  portion of the existing contract, not full source or record validation.
- Standing and supersession consume that membership. A valid replacement
  retains the existing active/inactive and cycle behavior; a generic
  observation cannot silently erase an actual assessment.
- Focused possibility/review views already restrict the operand to
  relevant assessment records; their standing calculation now applies the
  same membership rule. Context annotation already calls the shared
  supersession function. Direct review admission also checks the shared
  membership against cited predictions instead of relying solely on
  consequence_ref. The producer's historical exact revision, authority
  and proposal boundaries remain.
- Do not reject generic observations, rewrite earlier claims, introduce
  ontology types, or infer currentness/semantic truth. Full typed
  validation continues to own complete record admissibility.

This design keeps the meaning of a role at the point where the consumers
apply a relationship, not at the last display surface. A narrower
producer-only change would leave contradictory read-side interpretation;
a broad new schema would treat all related observations as assessments.
The shared relationship is a useful abstraction because it changes
actual evidence membership across distinct consumer paths.

## Source correspondence and evidence ceiling

Inspected four committed packs at the baseline: consequence-assessments,
prospective-reasoning, decision-reviews and
possibility-value-feedback-detached-stewardship. Seven records carry
assessment statuses, each has its declared matching consequence reference
in the inspected relation set; no observation with consequence_ref but
without assessment_status was found in those four packs. The actual
candidate-recall correction is the one assessment supersession edge
identified in that inspection, with recognized statuses at both ends.
This is bounded static inspection, not a census of every target, full
runtime regression test or observation of a malformed current record.

The genuine historical pair should continue to expose the earlier
inactive assessment and later active correction. The conditional plain
observation should not affect either. Legitimate supersession cycles
must remain disclosed; no semantic truth, automatic choice or authority
follows. Existing hosted checks remain. Local unit and synthetic evidence
tests NOT_RUN under the repository's owner-directed policy.

## Intellectual development

The substantive transferable operation is to follow one intellectual
object through each representation and receiving decision, checking
what the producer actually admits before reasoning about downstream
effects. A failed initial objection can be productive: move to the
nearest valid neighboring world and reassess the original intervention.
Where consumers disagree, discover whether their shared relationship
requires a more precise role, rather than adding procedures to each
consumer. This develops the existing depth, judgment and synthesis
methods through a real architectural decision. It is a conditional
method improvement supported by this source-inspected application,
not a demonstrated independent benefit or a universal reason to expand
every local task into systems reasoning.
