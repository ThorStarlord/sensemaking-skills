# Generative abstraction — conditional substitutability

December 2, 2026. Bounded construction and intellectual practice on
[main 61808726bbd193a813bbaca131e5638c7d3ae0a8](https://github.com/ThorStarlord/sensemaking-skills/tree/61808726bbd193a813bbaca131e5638c7d3ae0a8).
Prior #1221 Product Validation and Distribution passed. ADR 0038 and
PATH-1 retained. No new Skill, scheduler, authority, runtime dependency
verdict or other-repository mutation.

## From several concrete relations to an inventive concept

[Generative transformation](2026-12-02-generative-transformation-foundation-as-possibility.md)
showed an independently extracted implementation reachable through an
old alias and later through a directly migrated caller. The previous
[collective inquiry](2026-12-02-dsh-collective-inquiry-design.md)
distinguishes a provider report from its independent source basis.
[The Passing Place](2026-12-02-generative-intellectual-composition-the-passing-place.md)
distinguishes the needs of two necessary traffic movements from the
proposed wider road. [The Last Message alternate manuscript](2026-12-02-generative-abstraction-changing-relationships.md)
distinguishes the visible consequence of a lie from access to the
actual lost message.

The shared conceptual problem is not simply scarcity or the existence of
more than one option. Two routes that deliver a similar outcome may
depend on the same enabling relation, and an alternate observation may
only answer part of the desired question. **Conditional substitutability**:
given a particular outcome and a specifically unavailable relation, what
other arrangement can still realize that outcome under the remaining
conditions? A true substitute must preserve the relevant result, not just
a common label. Independence is relative to the nominated dependency;
common infrastructure and shared evidence are often appropriate.
Do not treat human choices as graph edges or require unnecessary redundancy.

A stronger definition than "two paths exist" generates an actual new
engineering question: what syntactic route can still be witnessed on the
same committed source when one selected directed edge is excluded?
The earlier incomplete redirect was a different patch, so its results
do not answer this exact question on unchanged source.

## Concrete construction

Extend the existing source-route single-ref inquiry with
`--avoid-edge IMPORTER.py CANDIDATE.py`. Keep the original module
inventory and all ambiguity rules; skip only the nominated ordered
pair after unique candidate matching. Keep source hashes, exact ref,
BFS bounds, and existing negative/incomplete semantics. Two distinct
existing regular Python files must be named; a count of skipped
candidate occurrences records actual encountered exclusions, not an
edge inventory. An unencountered edge is not proved absent.
The ordinary payload is unchanged. Compare with ordinary source-route
separately. No inferred edge selection, graph-wide failure analysis,
source mutation, speculative patch admission or runtime simulation.
Paired revision mode is explicitly refused with the new option;
individual committed queries answer the present question sufficiently.

The strong alternatives were direct manual source inspection (best for a
small familiar question) and authoring an actual deletion patch
(appropriate when changed source and real application matter). Neither
requires this option. The new bounded operation is useful when we want
to ask a different path question without changing the evidence operand.
No general graph reliability engine or automatic cut-set finder.

## Actual returned evidence

[Hosted run 46839101150](https://github.com/ThorStarlord/sensemaking-skills/actions/runs/46839101150),
job [143314828734](https://github.com/ThorStarlord/sensemaking-skills/actions/runs/46839101150/job/143314828734),
completed successfully. Implementation source
`59e23958974654ae146a8b7eabec3e975148994c`; execution-only workflow
[5ab2d6594afe9de01433b88bba2b252aaa1de75e](https://github.com/ThorStarlord/sensemaking-skills/commit/5ab2d6594afe9de01433b88bba2b252aaa1de75e).
The workflow is not merged. It used six actual public CLI inquiries on
the historical extraction BASE
`6a89e6cd7c1e138f7e04cbcd16c90b03b421f73e` and TARGET
`0521788a1882954838d8f86b345fa382e7e0f768`. It verified each returned
edge's importer Git blob ID against the pinned source and checked that
no returned edge equalled the nominated exclusion. Source checkout
remained clean; no target code was executed. Observed log results
(all paths below are under src/sensemaking_skills/semantic_architecture):

| Source and question | Excluded edge | Observed result | Skipped occurrences |
| --- | --- | --- | --- |
| BASE preview to builder | None | FOUND, 1 hop, preview:21 to builder | Not requested |
| BASE preview to builder | preview to builder | FOUND, 2 hops, preview:22 to relationships:24 to builder | 1 |
| BASE preview to builder | relationships to builder | FOUND, 1 hop, preview:21 to builder | 0 |
| TARGET preview to access | None | FOUND, 1 hop, preview:21 to access | Not requested |
| TARGET preview to access | preview to access | FOUND, 2 hops, preview:22 to relationships:24 to access | 1 |
| TARGET relationships to access | relationships to access | NO_ROUTE_FOUND_WITHIN_BOUNDS | 1 |

Every reported search_partial was false. The last result is a
bounded constrained no-witness, not proof of necessary runtime coupling.
The third result illustrates why a zero skip count is meaningful only
in the encountered traversal: the ordinary direct witness was found
before the intermediate importer was visited. Both historical revisions
show the same direct-versus-indirect shape for the respective destination;
the migration changed the destination and ownership, not every form of
path diversity. A separate reader can still lack a witnessed substitute.
The two-hop import candidate is not proof that preview can obtain the
specific names it imports from the owner through the intermediate module.

Reproduce the first separating case using the current command:

```bash
base=6a89e6cd7c1e138f7e04cbcd16c90b03b421f73e
p=src/sensemaking_skills/semantic_architecture
sensemaking-skills semantic source-route --repo . --ref "$base" \
  --from-path "$p/refactor_preview.py" --to-path "$p/knowledge_sources.py" \
  --avoid-edge "$p/refactor_preview.py" "$p/knowledge_sources.py" --json
```

Run without the last option for the ordinary witness. The hosted run
retains the full JSON reports as a time-limited artifact. Source-level
observations are genuine, not an independent cognitive benchmark.

## A new receiving design: recover the question, not an unavailable report

The [DSH Activity authority](https://github.com/ThorStarlord/deepseek-harness/blob/db0821af0b50a4cfa41b85b64ef0ef9e03f78d9a/docs/subsystems/home-activity.md)
separates a durable user undertaking from delegation facts, reports,
user-linked artifact pointers, handoffs, user reviews and advisory
strategic episodes. An external provider report is not verified or
accepted by its presence. Activity cannot resume external sessions;
saved reports have unknown freshness; opening an Activity does not retry
work. Read-only assessment requires explicitly selected workspaces and
the existing separate approval. A source pointer is not a verified
execution link.

Develop a concrete different collaboration using that existing surface.
The user wants to know whether a refactor has removed the residual
preview-to-builder relationship. One Session's archived output is no
longer available (hypothetical). Instead of dispatching another copy
of the unavailable report or inventing a fallback provider status,
preserve the narrow question and its two exact source revisions in an
ordinary user-linked handoff. An authorized receiving agent may read
the original Git sources directly or use the existing approved
read-only assessment. A useful advisory return is:

> The historical direct BASE import at preview:21 is not the whole
> relationship. Preview:22 also imports source_relationships, which
> imports the builder at :24. The named edge exclusion returns the
> two-hop syntactic witness at the same BASE (run 46839101150).
> The original unavailable provider's actions and report remain
> unverified. This answers the narrower source question; it cannot
> replace the provider's runtime observation or user acceptance.

If the agent cannot read the pinned source, a copied claim or second
agent repeating that claim does not independently recover it.
If the decision actually requires an observed runtime outcome, a
new authorized runtime inquiry is a different responsibility; no
provider retry or execution is inferred. A user can retain the
decision despite the unavailable report if the narrower source
evidence is sufficient, or keep the stronger claim unresolved.

This is a usable alternate receiving design, not a new DSH protocol,
runtime feature, Session dispatch, confirmation or independently
observed collaboration. It creates a genuine alternative to dependence
on a particular report for a particular question, preserving the
difference between source recovery and execution recovery.

## A different creative possibility: The Dry Room

The [actual Larkspur civic-disagreement premise](2026-12-02-generative-intellectual-composition-the-passing-place.md)
has two urgent movements needing a constrained shared route, with
ecological reasons not to widen it. Do not add another road on a
map and assume it avoids the same physical bottleneck. The
abstraction reveals another possibility: change the *need to move*
when an independently suitable local refuge exists. This is not a
substitute for evacuation to safety if that refuge is exposed, full
or unreachable. No new geography or engineering facts are asserted.
The following is a proposed short ordinary-life exchange, not a
second mandatory choice or approved Atlas scene.

The Roadwarden set a wooden cart beside the stall. The keeper laid
two strips of reed on the table, one for each of the proposed roads.
Both ended at the same small wooden bridge.

"Then we're drawing the same crossing twice," the keeper said.

A Waykeeper who had been listening put a wooden bowl on the near
side of the bridge.

"What if the first thing we need is a dry floor?"

The Roadwarden studied the bowl. "For how many? For how long?"

"We'd have to find out. There may not be one."

"And the people who need to go farther?"

"They still need the road."

The keeper turned one of the strips away from the nesting reeds.
The three of them looked at the empty space between the bowl and
the bridge. No one put a mark there.

The scene ends with a different joint practical question: can a
real inspected refuge serve some people temporarily, reducing a
particular simultaneous crossing demand, without stranding anyone
who must leave? If the world source cannot support a safe place,
capacity and access, preserve the original civic disagreement.
Do not invent successful evacuation, reduce the ecological concern,
grant a bonus or give the protagonist power to settle the civic plan.
The conditional alternative changes the requirement, and thus only
partially substitutes for the original road function. Its value is
a new question and concrete dramatic interaction, not a claimed
solved transport problem.

## Boundaries and intellectual result

The concept does more than identify similarities. It generated a
retained software capability, an actual separating observation, a
concrete alternate receiving brief and a new proposed scene.
The counterexamples sharpen it: more routes to the same module
need not supply the specific imported name; a saved report and a
source observation answer different questions; a dry floor is not
a destination outside a hazard. When a common dependency is
desirable or cheap and reliable, no alternate design is necessary.

Update the existing Generative Understanding worked example with
the new discriminating relation. No package, ontology or compulsory
procedure is warranted. Local unit/synthetic tests NOT_RUN under
CLAUDE.md; hosted actual inquiry PASS; existing hosted checks and
publication boundaries remain. No target-repository implementation,
reader/player adoption, independent agent learning, runtime
resilience or removal safety is established.
