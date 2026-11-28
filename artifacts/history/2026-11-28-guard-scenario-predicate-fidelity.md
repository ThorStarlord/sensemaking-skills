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
