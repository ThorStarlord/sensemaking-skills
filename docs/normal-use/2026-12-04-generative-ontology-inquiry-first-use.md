# Generative Ontology Inquiry — first bounded application

**Standing:** Owner-requested small capability exercise and retained construction, 2026-12-04. Exact input `main@8b222203d3ec6fb322fbdc2aa3fc951585540633` (#1245), including #1244's [optional instrument](../../skills/using-sensemaking/references/generative-ontology-inquiry-v1.md). Source-level exercise in the actual repository, by the same active agent that developed the instrument; no blinded or independent comparison, no synthetic tests, no Campaign execution or state mutation, no other repository write. PATH-1 and ADR 0038 remain governing.

## Question and ordinary approach

The current [evidence-continuity work](2026-12-04-evidence-continuity.md) introduced distinct current and stored acquisition provenance in workspace-query. It also corrected attribution of an actual 107,566-byte / four omitted of twelve relationship measurement: it concerned a possibility-ecology projection, not its Campaign capability-outcome bridge consumer. The latter was not executed in that December 4 work. Earlier same-mission Campaign use is documented in [bridge consumer](2026-11-23-capability-outcome-bridge-consumer.md); do not erase that history.

Ask what information about the acquisition and its standing a returning agent receives when using the existing bridge. A strong ordinary solution is to inspect the producer and the actual consumer, preserve exactly the relevant source metadata and disclose any missing evidence. It can find the same result without an explicit ontological lens; this is not a frozen independent baseline.

## Actual source exercise

Inspect the [producer's functions](https://github.com/ThorStarlord/sensemaking-skills/blob/8b222203d3ec6fb322fbdc2aa3fc951585540633/src/sensemaking_skills/workspace_knowledge.py), and the [bridge's functions](https://github.com/ThorStarlord/sensemaking-skills/blob/8b222203d3ec6fb322fbdc2aa3fc951585540633/src/sensemaking_skills/campaign_capability_bridge.py): _index_provenance, _attach_workspace_query_metadata, run_workspace_query, _route_query and build_capability_bridge. The bridge invokes the existing possibility-ecology query and constructs a new, narrower output; it does not return the original payload unchanged.

| Producer distinction | At the input revision, bridge JSON source_identity | Significance |
| --- | --- | --- |
| indexed_ref, index_state, source_scope | Forwarded | Currentness and scope, not acquisition provenance |
| build_source | Not forwarded | Current acquisition path unavailable to the bridge reader |
| stored_build_source | Not forwarded | Historical acquisition statement unavailable |
| build_provenance | Not forwarded | Cannot distinguish STORED_STATEMENT from NOT_RECORDED by this field |
| build_provenance_note | Not forwarded | Producer's explicit claim limit is absent |

This is a source-confirmed projection omission. It is not evidence of a failed actual Campaign, corrupted cache or wrong user decision. The upstream report established fresh build, reuse and legacy cases for workspace-query; it did not execute the bridge at this revision. The bridge's own source is read-only with respect to Campaign state by contract; no live Campaign was accessed for this exercise.

## What changed in the inquiry

The entity lens asks whether the snapshot or claim survives; the relational lens asks what the receiver gets; the process lens distinguishes historical acquisition and current retrieval; the epistemic lens asks which standing can legitimately accompany the information. These combine into a specific candidate intellectual distinction: **evidence transport across an intellectual or software composition boundary**. A common referent does not guarantee common coverage, acquisition history, or claim ceiling.

The producer already records three relevant cases: CURRENT_ACQUISITION, STORED_STATEMENT and NOT_RECORDED. The original bridge could collapse the latter two into index_state reused. Conversely, the bridge adds its own source-ref presence and capability alignment observations; these are not inherited from the original projection. The bridge selects required routes rather than forwarding the whole possibility ecology, so the earlier 107,566-byte size, overall relationship truncation and compactness judgment cannot simply be transplanted to it. Preserve the subresult's identity and scope; inspect the added and discarded information independently. A shared claim ID is not evidence equivalence.

## Retained result and alternatives

Forward the existing four provenance fields together in the bridge's JSON source_identity, with its existing index_state. Use the same returned workspace_index; no acquisition, rebuild, inference, new enum, schema or additional Campaign state. Existing get semantics preserve unknown values as null rather than inventing status. Existing source/route alignment and truth/authority limits remain unchanged. Document the actual JSON surface in the Campaign CLI guide; non-JSON output is unchanged.

Alternative 1: retain current compact output and ask the agent to repeat the workspace query; reasonable if provenance is immaterial, but the acquisition may then describe a different run and the source detail is already available to the bridge at effectively no acquisition cost. Alternative 2: return the full workspace query envelope; unnecessary breadth and a misleading invitation to confuse component and whole. Select the small additive projection, not a generalized evidence transport service.

Countercase: a consumer that only needs a source commit ID does not need all upstream metadata. Omitting unrelated data is a legitimate projection. Preserve a provenance note with the specific data it qualifies, not every field by default. New labels never certify stored acquisition. This exercise does not establish correctness of unrelated bridge projections.

## Disposition

Source-level application completed: concrete question, actual inspected boundary, discriminating contrast, retained small construction, countercase. Source/diff inspection and exact field-flow review are appropriate to this change; local unit and synthetic evidence tests NOT_RUN per CLAUDE.md. No new CLI execution or bridge-size measurement performed. Hosted checks are separate. Independent cognitive effect, later use, decision superiority, and runtime qualification NOT_ESTABLISHED. Continue substantive ontology development rather than expand this into a standalone verification campaign.
