# Generative architectural intelligence — dissolve checkout-dependent route acquisition

**Standing:** Retained, bounded engineering construction, December 2, 2026. BASE `4033df69b63db4489b0fb1d50adef88572208888`, including the separately merged depth/convergence development. Actual implementation replay revision `047c949204546248786585ba1631cce7d57d48d3`. No new Skill, public command, runtime controller, inferred dependency graph or change to strategic/operational authority.

## Architectural problem and opportunity

The [November 27 architectural transformation](../../artifacts/history/2026-11-27-architectural-transformation-reasoning.md) extracted the lower-level source-access owner from the higher-level knowledge builder. At that time its exact-checkout acquisition contract was deliberately retained. Later [#1207 direct definition reconsideration](2026-12-02-generative-causal-intelligence-direct-definition-reconsideration.md) demonstrated that a particular source-only inquiry could acquire literal committed objects instead of materializing a checkout: actual historical comparisons [46824652204](https://github.com/ThorStarlord/sensemaking-skills/actions/runs/46824652204) retained their relevant evidence and removed unrelated relationship scans.

The existing directional `source-route` inquiry already traverses only reachable Python candidates, but the acquisition layer materializes a whole tree and obtains a clean tracked-file inventory before traversal. A route query needs module-name membership across the committed tree, not source bytes for every member. It needs the source bytes of visited nodes, not the working filesystem representation of that tree. The definition-only reader from #1207 makes a different architecture practical now. This is a later warranted change to one source contract, not a claim that the original extraction should have changed it.

Three real alternatives:

- Preserve the detached worktree and its clean-source contract. Useful if source checkout transformations are part of the question; its acquisition remains unnecessarily broad for a literal committed route.
- Keep the worktree and cache/reuse it for multiple route inquiries. Could amortize checkout work, but would introduce lifetime and mutable state management to solve a problem the literal committed-source inquiry does not require.
- Separate immutable module inventory from demand-driven committed blob acquisition. Preserve the existing source-relationship scanner and the existing route's BFS, bounds and semantic limits. Select this reversible construction; do not convert other consumers simply because the lower-level acquisition is now available.

## Concrete architectural transformation

In [source_access.py](../../src/sensemaking_skills/semantic_architecture/source_access.py), the #1207 bounded blob reader becomes an explicitly shared lower-level responsibility. Verify object size and SHA-1 blob identity, acquire raw bytes with replacement objects disabled, and retain the 512 KiB Python source bound for both inquiries. Existing exact-file entry lookup has an opt-in literal-object interpretation; default callers keep their current behavior. Add a Python-named committed entry inventory with regular/nonregular mode and object identity. It resolves the exact local commit and checkout root, but reads tree metadata only; no checkout, index or semantic snapshot is constructed by the route acquisition. Directory entries allow nonregular endpoint classification but are not module candidates; other nonregular Python-named entries retain ambiguity/read-gap visibility. They are never parsed.

In [source_relationships.py](../../src/sensemaking_skills/semantic_architecture/source_relationships.py), the definition consumer uses that same blob reader and literal tree-entry lookup. The directional route consumer constructs its existing module-name candidate map from the metadata inventory, then acquires and parses just the reached regular blobs. On a paired inquiry, each revision's one inventory serves endpoint classification as well as traversal; unavailable endpoints remain distinct from negative searches. Existing syntactic edge evidence now includes the exact importer Git blob ID and reports COMMITTED_GIT_BLOB_UTF8. The original AST candidate convention, BFS ordering, inspected-file budget, hop frontier, ambiguity and incomplete-negative rules are retained. A found path remains a witnessed syntactic candidate, not a resolved runtime dependency.

This exercises five architectural operations in one coherent actual responsibility:

| Operation | Construction |
| --- | --- |
| Simplification | Remove worktree acquisition, verification and cleanup from source-route traversal. |
| Inversion | The actual route question determines which blobs are acquired; the source-access owner does not preconstruct the working environment. |
| Recombination | Combine exact committed tree membership, #1207 verified blobs and existing bounded Python import traversal; both consumers share acquisition without coupling their interpretations. |
| Dissolution | For this literal-source question, the mutable-checkout lifecycle no longer exists. The richer source review, snapshot construction and patch rehearsal still have their own materialization contracts. |
| Developmental architecture | A later source-only inquiry can use the established lower-level committed-object acquisition without duplicating the Git read or requiring the higher-level semantic builder. This is an available construction option, not an automatic migration instruction. |

The changed source basis is explicit, not a blanket equivalence promise: committed raw UTF-8 bytes may differ from checkout-normalized/filter-transformed source (including line endings). A raw-source inquiry can read a commit with unrelated checkout filter assignments that would previously refuse materialization, but filtered or replacement-object edge cases are not established by this episode. The exact commit's module-name map does not reproduce real Python import resolution, platform filesystem normalization, package initialization or uncommitted context. The broader review and snapshot acquisition contracts are not weakened, and actual patch application still requires its contained materialization. No target Python or tests are executed by the query.

## Actual historical reuse and returned evidence

Execution-only branch `claude/actual-committed-route-architecture-20261202`, revision `b8323f0aee9612e2781c7b42075bbc3f2afb8bd6`; hosted [run 46826092342](https://github.com/ThorStarlord/sensemaking-skills/actions/runs/46826092342), job `143271402023`, PASS. The two implementations import exact old/new sources separately and receive the same actual committed target objects. The original [November 27 recorded route workpiece](../../artifacts/history/2026-11-27-architectural-transformation-reasoning.md) supplies the question set and revisions: BASE `6a89e6cd7c1e138f7e04cbcd16c90b03b421f73e`, TARGET `0521788a1882954838d8f86b345fa382e7e0f768`. For each of the four actual consumers, compare the route to the previous builder and the route to the newly extracted source-access owner across those exact commits. Also inquire from source_access to knowledge_sources at TARGET. These are real historical architectural questions, not synthetic fixtures. Preserve full prior route payloads apart from the intentional new source-basis/blob-identity fields and the added explicit source-basis limit. Independently check importer source hashes from Git and new blob IDs. Observe counts of the acquisition calls and elapsed values in one hosted execution. The execution workflow is not merged.

| Historical question | Original acquisition | New acquisition | Preserved observation |
| --- | --- | --- | --- |
| source_relationships to builder, BASE/TARGET | 2 checkouts / 5 checkout parse calls | 5 direct blob reads | BASE witness / TARGET bounded no-witness |
| refactor_preview to builder, BASE/TARGET | 2 / 6 | 6 | same |
| knowledge_architecture to builder, BASE/TARGET | 2 / 6 | 6 | same |
| knowledge_store to builder, BASE/TARGET | 2 / 8 | 8 | same |
| each of the four consumers to source_access, BASE/TARGET | 4 checkouts / 4 parse calls in total | 4 in total | BASE endpoint unavailable / TARGET 1-hop witness; comparison NOT_COMPARABLE |
| source_access to builder, TARGET | 1 / 2 | 2 | bounded no-witness |

Total for nine route inquiries: 13 temporary checkouts to 0; 31 checkout parse calls to 0; 31 direct regular blob reads (and their parses). Summed sequential elapsed time 7.155 s to 1.168 s in this run. These are not general performance guarantees; many visited files could increase per-blob Git overhead. Full route payloads preserved after the explicit additions above; all source SHA-256 witnesses and new Git blob IDs matched independently read objects. The earlier actual #1207 authored reconsideration condition from `4f42763a116c88993102bd6b6dff5c0a73e1bb59` to `b0051b4dc2bf582bc4cf45a7084d00121c45126e` also returned identical full output under the extracted blob reader, two direct reads, NO_MATCH / SYMBOL_UNCHANGED for `goal_opportunity_evolution`. Active implementation checkout revision and cleanliness preserved. This replay covers positive, bounded negative and missing endpoint comparisons, not every nonregular, encoding, size, filter, ambiguity or replacement case.

## Developmental consequence

Previous successful architecture becomes a condition of further development. The earlier extraction made the source-access responsibility independent of knowledge construction; the later direct-definition intervention demonstrated a distinct acquisition mechanism; their recombination eliminates the checkout lifecycle from another real inquiry without adding a new semantic layer. This is substantive architectural progress rather than a new taxonomy of architecture work. If a future inquiry requires normalized checkout bytes, wide consumer inventories or actual patch operations, preserve those stronger operands instead of automatically reusing this one. Stop this migration at the demonstrated consumers. The next separate responsibility should find a different beneficial construction or actual evidence gap, not turn the source-access layer into a universal new framework.

PATH-1 and ADR 0038 retained. Same-agent architectural work, not independent cognitive qualification. Local unit and synthetic evidence tests NOT_RUN under current construction policy; existing hosted checks remain unchanged. No cross-repository writes, release action, owner-reserved thesis revision, or claim of global runtime dependency absence.
