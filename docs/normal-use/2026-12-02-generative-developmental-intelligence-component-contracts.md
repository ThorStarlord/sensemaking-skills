# Generative developmental intelligence — from independently prepared contributions to a new relational capability

**Standing:** bounded Sensemaking engineering construction, December 2, 2026. Initial BASE `bd6ef0d2406c019f3bda46499c72b1d7074f4dc2` (#1212). PATH-1 and ADR 0038 retained. No new Skill, ontology, control stage, automatic selection, other-repository mutation, or independent cognitive qualification.

## The opportunity created by accumulated construction

Earlier work created several independently useful capabilities:

- [#1199](https://github.com/ThorStarlord/sensemaking-skills/pull/1199) changed the guarded Git reader to accept an explicit timeout and changed real callers to use that contract.
- [#1201](https://github.com/ThorStarlord/sensemaking-skills/pull/1201) made a shared recorded opportunity or decision optional for a structural comparison: discover before formalizing.
- [#1204](https://github.com/ThorStarlord/sensemaking-skills/pull/1204) made explicitly nominated unchanged declarations available to a rehearsal, rather than restricting every focus to a changed file. [#1209](https://github.com/ThorStarlord/sensemaking-skills/pull/1209) corrected changed caller provenance independently of the declaration's origin. The repaired historical [replay 46826298020](https://github.com/ThorStarlord/sensemaking-skills/actions/runs/46826298020) observed three explicit timeout calls with different reported declaration-shape assessments in complete and caller-only arrangements.
- [#1205](https://github.com/ThorStarlord/sensemaking-skills/pull/1205) independently rehearses two prepared contributions and their joint candidate, preserving every admitted path's exact source version and optionally an identical shared non-knowledge foundation.
- [#1212](https://github.com/ThorStarlord/sensemaking-skills/pull/1212)'s [judgment-as-legacy construction](2026-12-02-generative-evaluative-intelligence-two-ways-to-carry-it.md) distinguishes an accomplishment's earlier benefit from a further activity that encountering it makes possible.

The current composition can expose that the joint candidate preserves an exact contributed caller file and can report its call contract. It does not expose what happened to the same reported call's declaration-shape assessment when its component was studied alone. Ordinary paired rehearsal and manual source inspection can answer this separately; both are legitimate alternatives. The developer's actual question is not merely whether A and B can mechanically be combined: **what does a contribution become capable of in the combined arrangement that its isolated arrangement did not establish?**

This question became practical because unchanged declaration nomination, independently verified candidate scopes and exact component-to-joint source correspondence already exist. There is no need to add a general composition planner, graph of inferred compatibility, or mandatory intellectual-development workflow.

## A new attainable activity

Select a bounded reversible construction of the existing `intervention-compose` operation. Keep its default joint-only optional call-contract evidence, output shape, and publication conditions. With `--compare-component-contracts` and 2..8 explicit `--call-contract-focus` nominations, independently request the same existing contract evidence in A, B and joint. Each must satisfy existing admission; this is not a way to infer an absent declaration or to relax the requirement for changed Python scope. Optional unchanged-consumer acquisition is applied to all three only when explicitly requested.

Use the existing verified source correspondence and existing paired declaration contrast. For each focus and each component-to-joint pair, compare only uniquely reported candidate call occurrences in that component's changed Python files, which have the same exact verified candidate version in the union. Require full file SHA-256 correspondence, same path/line/column and equal reported callee/argument shape. Preserve both assessments and both citation sets; report unmatched, unavailable and ambiguous occurrence counts. Do not attempt arbitrary BASE-to-overlay call alignment, import resolution, matching across rewritten source, comparison of unreported calls, or pairing of unchanged consumer files. Shared exact contributions may occur in both contrasts; they are not independent corroboration. Unpacking or unsupported syntax may remain NOT_ASSESSED. The bounded reports retain their independent coverage limits.

The [contrast owner](../../src/sensemaking_skills/prospective_contrast.py) provides the comparison; [composition](../../src/sensemaking_skills/knowledge_intervention.py) requests and combines existing rehearsals before publication, and the [existing CLI contract](../semantic-architecture/persistent-knowledge-cli.md#construct-a-complementary-intervention-from-two-detached-patches) exposes the explicit opt-in. Identity discrepancies refuse the operation; syntactic mismatch itself is not a new publication gate. Three independent rehearsals remain the construction; acquisition cost increases with requested contract detail. A joint contract must be observed, never inferred by union of component verdicts.

## Actual historical receiving construction

Use the real three-Python-file #1199 contribution from BASE `785bf66cf10425b2fcd79a42b02940e74bb34b8b` to TARGET `bf7a3b3d34dd0a089313e9df69ac52032403c60e`. This is the selected Python slice, not the complete historical PR including its documentation.

- A contributes the changed `worktree_context.py` declarations.
- B contributes the changed callers in `execution_identity.py` and `target_checkout.py`.
- The joint candidate retains each exact source version. The same two focal declarations, `guarded_git_text` and `_git`, are nominated independently.

```bash
base=785bf66cf10425b2fcd79a42b02940e74bb34b8b
target=bf7a3b3d34dd0a089313e9df69ac52032403c60e
decl=src/sensemaking_skills/semantic_architecture/worktree_context.py
caller_a=src/sensemaking_skills/exploratory_execution/execution_identity.py
caller_b=src/sensemaking_skills/exploratory_execution/target_checkout.py
scratch=$(mktemp -d)
git diff --no-ext-diff --no-textconv --no-renames "$base" "$target" -- "$decl" > "$scratch/a.patch"
git diff --no-ext-diff --no-textconv --no-renames "$base" "$target" -- "$caller_a" "$caller_b" > "$scratch/b.patch"
sensemaking-skills semantic intervention-compose --repo . --ref "$base" \
  --patch-a "$scratch/a.patch" --patch-b "$scratch/b.patch" \
  --call-contract-focus "$decl#guarded_git_text" \
  --call-contract-focus "$decl#_git" --compare-component-contracts \
  --limit 80 --output "$scratch/joint.patch" --json
```

The actual question is whether a verified B-contributed call with explicit timeout can change its reported shape assessment without changing its own bytes, when A supplies the complementary declaration. Check both original Git source versions, call identity, both independently observed assessments, default joint-only behavior, identical detached output and unchanged active checkout. The inherited #1209 replay supplies the historical expected contrast, not evidence that this new composition path passed.

### Observed result

[Actual replay 46829220904](https://github.com/ThorStarlord/sensemaking-skills/actions/runs/46829220904) / job 143281814678: PASS. The execution-only branch runs the source pinned at `528a399d9436c578ad3ca5cfc06ed60f287a13da`. Two earlier attempts ([46828957709](https://github.com/ThorStarlord/sensemaking-skills/actions/runs/46828957709), [46829080307](https://github.com/ThorStarlord/sensemaking-skills/actions/runs/46829080307)) stopped at shell array quoting errors before the comparison; the wrapper was repaired, without weakening the assertions.

| Component-to-joint comparison | Focus | Matched exact contributed calls | Changed assessments |
| --- | --- | ---: | ---: |
| A | `_git` | 9 | 0 |
| A | `guarded_git_text` | 0 | 0 |
| B | `_git` | 0 | 0 |
| B | `guarded_git_text` | 4 | 3 |

The three explicit timeout calls in B are SHAPE_MISMATCH (unexpected keyword timeout) in isolation and BINDABLE_BY_DECLARATION in the independent joint rehearsal. All 13 matched observations preserve full caller-file SHA-256 and reported syntax, with zero unmatched unique, unavailable or ambiguous reported occurrences in these four contrasts. The unchanged fourth B witness is not evidence that all calls bind. No runtime binding or target execution was established.

The actual detached candidate reconstructs the three selected historical source paths, with one A and two B origins and exact Git before/after fingerprints. Both ordinary joint-only composition and opt-in triad composition write byte-identical output, SHA-256 `3ec3780c9ce7b7d6b8229026321726a3b14f013efcabca8216fd45c67d7fc857`, and the existing joint call-contract set compares equal. The ordinary output omits component-contract evidence. The no-nomination invocation refuses without writing a patch; all three reports preserve independent patch and BASE identities; active checkout identity and cleanliness are preserved. Knowledge preflight NOT_REQUESTED. These observations concern this actual disjoint historical slice, not every potential overlap, declaration, caller, or source revision. No new local unit/synthetic tests were run.

## Developmental consequence

This is a small but real instance of capability multiplication.

| Developmental operation | Receiving result |
| --- | --- |
| Developmental diagnosis | Locate the missing relational observation between existing independent composition and call-contract evidence. |
| Developmental sequencing | Use the already realized invariant declaration and provenance repairs before requesting comparative evidence across the three arrangements. |
| Capability multiplication | Combine verified contributed-file identity, independent overlay rehearsal, declaration comparison and syntactic call assessment. |
| Generative inheritance | Reuse the historical caller-only contrast without freezing the old two-alternative inquiry or reproducing manual alignment. |
| Developmental emergence | Make the isolated-to-joint change in a same-source call's assessed relation directly inspectable. |
| Developmental transformation | Advance from reconstructing a mechanically valid joint patch to understanding a particular contribution's changed relationship within that construction. |

The strongest counterexample is a joint design that rewrites a caller file: same-line similarity does not establish occurrence identity. The current composition refuses divergent overlap, and the new comparison deliberately remains restricted to exact contributed source. Similarly, a candidate's signature may permit a call whose runtime effect is still wrong, and absence from a bounded report is not proof of absence. A component with no Python change or an unavailable invariant focal file may require a different direct inquiry. These are reasons to retain manual or ordinary paired rehearsal as alternatives rather than to expand this projection into a general causal evaluator.

The value of the construction is a new source-grounded question the agent can investigate through existing components. It does not establish automatically detected complementarity, semantic safety, runtime success, or independent intellectual growth. Reaffirm PATH-1; do not infer another required composition feature from this success. Local unit and synthetic evidence tests NOT_RUN under construction policy; ordinary hosted qualification remains separate.
