# Source-grounded behavioral consequence reasoning — guard predicate change context

Decision BASE `fefd8330bc5ddd099e3a36359cb2131aa91d4fcf`. PR #1031 is merged; canonical Product Validation 46172474199 and Distribution 46172474284 passed. Resume using strategic-sensemaking-loop and using-sensemaking. Governing ADR 0038/PATH-1 reaffirmed. Target Sensemaking product, not a Skill-only edit.

## Actual engineering question and alternatives

PR #1019 (base bfa213c6617000df84f09a3a81486408e0000a3c, merge 868685766197e400ca1901a3863d22a6f3a4a54f) changed patch_rehearsal.py::_patch_paths from requiring a new explicit pack to distinguishing existing-pack update from new-pack addition. Existing behavior review shows signature, raises and source hash changes; raw paired guard lists contain the specific differences but do not compose them. The prior #1031 predicate repair makes the false branch interpretable. Source inspection identifies one prior guard and two target guards around the changed knowledge-pack contract. The latter distinguish when an existing pack must NOT be added and when a new pack MUST be added. Exact source lines and verification obligations matter for real review. PR #1023's detached review output is a second genuine changed-guard case.

A: manually reconcile paired lists (available but repetitive, can miss duplicate guard occurrences). B: add a bounded multiset comparison to the existing selected-symbol review; preserve source occurrences and distinguish incomplete/ambiguous inputs, leaving interpretation and verification selection to the agent. C: infer guard equivalence and transitive behavioral effects (not warranted by syntax). Select B, an additive reversible composition; no new command, persistent schema, test execution or authorization. No site pairing across revisions; equality is only syntax/kind/exception name, not runtime behavior, message, constant value or logical equivalence.

## Prospective criterion

Use actual #1019 historic source pair with same exact BASE/TARGET for old/new review implementation. New public output should recover the old guard group and both new existing/new-pack groups, with unchanged group multiplicities and exact source citations. Stable symbol on same historical file should yield no changed groups; limit 1 must be VISIBLE_ONLY; absent/class/ambiguous contexts are NOT_COMPARABLE. Carry explicit 500-character condition clipping through verification plan; do not equate clipped prefixes. Preserve existing behavioral comparison, source-side data apart from additive clipping marker, no-action-authority and default unselected review contracts except additive limit disclosures. Exercise prior #1031 through actual public verification-plan on fixed actual source. No local unit/synthetic tests; existing hosted CI unchanged. Record returned evidence separately; do not claim causal agent improvement.

## Consequence interpretation (source inspection)

For the existing-pack path, verify that a patch touches the named pack without adding it; for the new-pack path, verify it actually adds the named pack. Inspect the exact original source, source-access and public patch-rehearsal consumers; a difference in visible predicates alone does not establish coverage or safety. This is a bounded reasoning aid, not a behavioral verdict.
