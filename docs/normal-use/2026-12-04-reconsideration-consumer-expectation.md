# Reconcile actual PR reconsideration expectation with named-definition evidence

December 4, 2026. Construction BASE `main@b09b4478ea6c8d9e687fa44cb3d9fda58c95856d` (#1252). Source-level diagnosis and existing hosted verification-consumer repair; no new local unit/synthetic test, no bypass of CI, no semantic evaluator or authored condition change.

## Actual failed operand and diagnosis

PR [#1251](https://github.com/ThorStarlord/sensemaking-skills/pull/1251) passed Product Validation and Release Candidate Distribution but [Semantic Context Re-entry 47280422486](https://github.com/ThorStarlord/sensemaking-skills/actions/runs/47280422486) failed in [job 144864397791](https://github.com/ThorStarlord/sensemaking-skills/actions/runs/47280422486/job/144864397791), step 32, "Read committed source-overlap review packet for the actual PR." The logged Python traceback identifies stdin line 108, mapped to the exact workflow at PR head `e1647b749a85ff4c39abfc359b6f64d6a1ba25a3`, line 2795: the equality between the opportunity's aggregate FIRED status and a predicate over **file** references only.

The actual PR's BASE was `f61faf87a1a2e18286f28434ed948d1cf6128275`. The BASE authored opportunity `poss:possibility-reconsideration-from-change` in [possibilities.json](../../.sensemaking/knowledge/possibilities.json) names four structured references. Actual PR source/diff inspection, independently of the old aggregate assertion:

| Reference | Exact source comparison | Expected scoped effect |
| --- | --- | --- |
| file:src/sensemaking_skills/semantic_architecture/possibility_revisit.py | not changed | NO_MATCH |
| symbol:src/sensemaking_skills/workspace_knowledge.py#run_workspace_review_context | named definition gained snapshot_digest in its returned metadata | FIRED |
| symbol:src/sensemaking_skills/semantic_architecture/knowledge_store.py#query_review_projections | module changed elsewhere; named definition unchanged | NO_MATCH |
| file:src/sensemaking_skills/patch_rehearsal.py | not changed | NO_MATCH |

This explains the observed assertion failure: the file-only expected predicate is false while the named review consumer's change warrants a fired result. The actual logged failure does not include the full packet; this is a source-grounded diagnosis, not a newly executed replay of #1251. The existing [possibility evaluator](../../src/sensemaking_skills/semantic_architecture/possibility_revisit.py) qualifies named-definition comparisons separately, and [the definition reader](../../src/sensemaking_skills/semantic_architecture/source_relationships.py) compares a unique reported top-level definition from literal committed blobs, including its exact source digest and decorator surface. Do not weaken this to file overlap or revise the opportunity to satisfy the test.

## Existing verification consumer repaired

In [semantic-context-reentry.yml](../../.github/workflows/semantic-context-reentry.yml), keep the same actual PR review and same targeted authored condition. Derive each expected file status from actual committed changed paths. For a named symbol in a changed path, independently read the BASE and TARGET Git blob source with replacement objects disabled, parse the unique top-level definition, and compare its exact AST source segment digest and decorator expressions. Require the returned source digests, source_changed, reason and status to match these direct witnesses. An unchanged path must not fire a symbol. Check the aggregate assessment from the expected per-reference statuses, and require complete structured coverage for this currently supported condition. An unsupported future reference kind or unavailable/ambiguous selected definition requires adapting this targeted verification, not silently treating it as NO_MATCH. Existing review, scope, provenance and downstream assertions are preserved.

This is a concrete example of intellectual self-development through consequential return: an earlier developmental distinction (file change versus definition change) was not carried through an existing verification consumer. The corrected expectation preserves that distinction rather than counting agreement with an aggregate status as corroboration.

Source/diff review only for this repair; local unit/synthetic tests NOT_RUN under CLAUDE.md. The original failed hosted run is historical and not overwritten. New hosted checks are distinct. No claim that the original failed operand was re-executed or that the correction establishes independent cognitive benefit. PATH-1 and ADR 0038 unchanged.
