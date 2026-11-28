# Guard scenario predicate fidelity — behavior-aware engineering intervention

Decision-time BASE `6effe8f3fe447d9421105c8b80dab16bc1a76bd8`. Resume from the completed relative-import provenance increment (#1029/#1030); canonical Product Validation and Release Candidate Distribution passed on both. ADR 0038 and PATH-1 remain current. The target is the Sensemaking repository, not only its Skill.

## Responsibility and source finding

Existing source context reports direct guard scenarios from `semantic_architecture/verification_scenarios.py`; `source_relationships.py::_symbol_context` supplies them to the public change-context surface, and `verification_plan.py::_scenario_candidate` copies the condition into the plan. The producer used every ancestor's positive `if.test`, irrespective of whether the selected guard lies in the body or orelse; it omitted the assert predicate itself and joined unparenthesized strings. On the real committed `decision_review.py::record_decision_review`, the opportunity-validation raise at line 193 is inside the positive possibility_review branch, but the alternative-validation raise at line 196 is inside its else branch. The pre-change algorithm places both under possibility_review and can flatten the inner disjunction. The actual `patch_rehearsal.py::_patch_paths` tracked-file and optional-new-file alternatives similarly lead to an else guard; the antecedents must be negated, not affirmed. In `semantic_architecture/catalog.py::build_semantic_catalog`, the assertions at lines 62 and 96 both assert data is not None; omission of the failure predicate loses the condition. These are source-inspected deficiencies, not observed runtime failures of those target functions.

## Choice

A: leave the producer alone and tell agents to inspect original branch context. B: repair the existing bounded AST projection at its owning producer, preserve branch polarity (including nested elif represented as else-if), include assertion failure predicates, construct conjunctions as AST expressions before rendering, and disclose non-reachability and text bounds. C: implement a general control-flow/path or runtime behavior model. Select B. It directly improves both existing consumers, avoids a schema, new query or runtime engine, and is small and reversible. No semantic assertion of test coverage, complete execution paths, exception reachability, dynamic evaluation, or change authorization. Positive single-predicate guards retain their representation; existing guard identity, count/limit and source citation contracts remain.

## Prospective evidence

Use actual source from the same fixed BASE with pre-change and changed scenario builder. Compare opportunity versus alternative validation, tracked/optional-new-file else, and the real catalog assertions where available. Preserve guard count, expected exception, line citation, definition association, list bounds and unchanged positive guards; demonstrate explicit polarity and grouped conjunction; no target code execution. Public context and verification-plan integration depend on the same producer and copy the condition; verify through the real CLI when available. Local unit/synthetic tests NOT_RUN per CLAUDE.md; existing hosted CI unchanged. Do not claim observed runtime or independent cognitive benefit from source comparison or same-agent evidence.

## Reconciliation

Implementation and returned evidence are recorded in the associated PR and follow-up evidence below when available. No strategy change is warranted by the bounded defect.

### Returned actual component evidence

The container could not resolve github.com, so no full repository checkout, public CLI or canonical patch rehearsal was available here. Retrieved the exact old/new scenario producer source and verified both Git blob SHA-1s (`7987922d7fd8a193e767cf414687f2c3f5649bc8` and `5520496e24f5a32aa3b0a3cb0bf3c0ecbf4db9d4`). Executed those actual producer implementations on identical BASE source inputs, not synthetic fixtures. The catalog file's full Git blob matched `5ddba1ce6279c7db71920752e20226dc6e0ee48d`; the patch rehearsal input was its complete real `_patch_paths` function excerpt (not the whole module, so module constants outside the excerpt are not assessed), with original source-line offsets. No target function or tests executed.

| Actual source | Guard count before / after | Changed condition text | Unchanged condition text |
| --- | --- | --- | --- |
| catalog.py, build_semantic_catalog | 2 / 2 | 2 | 0 |
| patch_rehearsal.py, _patch_paths (function excerpt) | 10 / 10 | 3 | 7 |

- Catalog line 62: `unconditional` -> `not data is not None` (syntactic negation of the assertion); line 96: `packs_root is not None` -> `packs_root is not None and (not data is not None)`.
- Patch rehearsal line 125: `path in tracked and knowledge_proposal is not None` -> `not path in tracked and (not knowledge_proposal is not None)`. Line 136 preserves the grouping of the inner disjunction; line 138 corrects both the polarity of the existing-pack branch and disjunction grouping. The conditions deliberately preserve syntax rather than applying algebraic rewrites.
- All returned guard kind, expected exception, line, definition line, and evidence-reference tuples were equal between implementations; guard counts and list truncation were unchanged at limits 50 and 1. Seven unaffected condition strings remained byte-identical. The real decision-review branch finding above remains source-inspected, not an executed full-file comparison.
- Source/diff inspection confirms both existing consumers use this producer output; end-to-end installed CLI and independent cognitive benefit NOT_ESTABLISHED. Local unit/synthetic tests NOT_RUN; ordinary hosted CI unchanged.

### Strategic disposition and next action

REAFFIRM ADR 0038/PATH-1. This retained repair improves the fidelity of an existing behavior-aware engineering aid; it does not establish that an agent makes better verification decisions. The earlier verification-plan possibility and prediction are unchanged. The history record retains scoped component evidence; reviewed semantic-pack promotion is deferred pending an exact-checkout public-consumer run and applicable knowledge preflight. Do not count this as an independent learning outcome. The next useful action is to exercise the corrected public context and verification-plan paths on a real change and determine whether their guard-condition evidence changes a consequential engineering judgment. If they do not, reassess the next construction opportunity rather than automatically adding a more elaborate control-flow analysis.
