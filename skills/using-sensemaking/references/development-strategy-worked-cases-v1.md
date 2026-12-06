# Development Strategy Reasoning — worked cases (v1)

These are decision instruments, not fixed process profiles or benchmark results. Examples marked illustrative are not observations. Adapt to source and authority. See [method](adaptive-development-strategy-v1.md).

## 1. Stable goal, uncertain solution

**Illustrative:** a narrative editor must create, edit and reopen a story, but its interaction design is uncertain and a production data migration is irreversible.

| Route | Next concrete outcome | Benefit and risk |
| --- | --- | --- |
| Comprehensive design first | Domain model, data contract, interaction specification | Protects migration; may overspecify UI before use. |
| Discovery slice | Create/edit/save/reopen on disposable data | Reveals actual interaction/schema requirements; does not verify migration. |
| Composed approach | Protect migration contract; exercise reversible slice and refine interaction | Preserves outcome and learns cheaply if data can be isolated. |

If isolation is impossible, reconsider. If the desired outcome is uncertain, inquire into authors' needs instead of optimizing the assumed workflow. Do not claim story quality or release readiness from save/reopen. Beginner-facing explanation: "I'll make a small version that lets you create and reopen a story, while keeping existing data safe. Then we can adjust the editor based on how it works."

## 2. Same expertise, different consequence

**Illustrative:** a live payments service needs invariant-preserving ledger migration; a small single-user game needs a movement loop. The former needs grounded contracts, reconciliation, rollback/appropriate protected-transition review; the latter can prototype and replace a reversible implementation. Neither Agile nor Waterfall decides security/evidence requirements. A game that later adds purchases or shared persistence changes its constraints; re-warrant the approach.

## 3. Real observed counterexample: Sensemaking, 2026-12-05

**Source-reported historical observation, not rerun here:** [consolidation sections 10–11 at main@3affa53f](https://github.com/ThorStarlord/sensemaking-skills/blob/3affa53f3642825e963834542e585dfa7bb446e3/docs/normal-use/2026-12-05-realization-consolidation.md) records #1302's proposed cross-device publish repair. A same-directory rename failed in the affected cache location and succeeded under temporary storage; the proposed change failed on the intended host and was closed. #1305 corrected the misleading refusal, and an alternative index directory worked. The general filesystem cause remains unknown. A second case in the same record: a comparison of actual outline outputs refuted the hypothesis that the limit hid per-goal implementation routes. #1306 supplied a missing remedy rather than raising the default or introducing paging.

The lesson is conditional: cheap decisive observation of a causal premise can outrank a dependent build. For a straightforward reversible source correction that observation is unnecessary; an intrinsically useful reversible build can dominate when cheaper inquiry cannot resolve the uncertainty. The index-directory alternative also exposes a different constructive mechanism: preserve atomic publication and staged verification while substituting an admissible location where the needed rename succeeds, rather than assume the default location must be repaired. This is conditional on permissions, storage semantics and the actual beneficiary outcome; the default-cache limitation remains unresolved. The prospective condition-substitution contrast in ADSR generalizes the operative relationship, not the local filesystem diagnosis. This is not a statistical method comparison.

## 4. Situated strategy in two real receiving projects

[Source-grounded receiving designs at pinned revisions](https://github.com/ThorStarlord/sensemaking-skills/blob/main/docs/normal-use/2026-12-05-situated-development-strategy-reentry.md) apply the existing repertoire to Auteur's working Realization review/apply journey and DeepSeek Harness's owner-facing mobile experience. Both favor useful receiving slices over speculative new architecture; they differ in the protected boundary (authorial acceptance versus caller/access/execution) and actual evidence required. The designs include source traces, rival routes, bounded implementation proposals, acceptance and reconsideration. They are real source-based intellectual results, not executed external implementations or independent cognitive qualification. Read only when the analogy changes the current decision; target-specific policies remain local.

## 5. Receiving practice

Use the method on a real authorized product task, not necessarily another campaign. Recover current source/target/authority. Compare two materially different routes when a choice matters. Name the evidence that favors the route, produce a worthwhile design, build, correction or justified no-change, and verify as appropriate. On later return check whether prior conditions and lesson still apply; accept, adapt or reject. Countercases: feature list mistaken for product outcome; supposedly reversible action changes persisted data; feedback measures a proxy; project-specific workaround treated as a universal law. The framework's [initial workpiece](https://github.com/ThorStarlord/sensemaking-skills/blob/main/docs/normal-use/2026-12-05-adaptive-development-strategy.md) is provenance, not required input.
