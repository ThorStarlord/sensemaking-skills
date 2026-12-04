# Source identity and representation integrity (2026-12-04)

Mission c4f8 (generative source identity). Continues [the prospective evidence composition note](2026-12-04-prospective-evidence-composition.md) from PR #1248 and the paired-acquisition correction in PR #1250. All observations below are real-path runs in scratch Git repositories on Windows with system `core.autocrlf=true`, unless a configuration is stated. No unit or synthetic tests were run (construction-phase rule).

## 1. Recovered state

- `origin/main` now includes PR #1248 (`7fd0b1aa`), PR #1250 (`f61faf87`), PR #1251 (`a8d746fe`) and PR #1253 (`ff2d3fcf`). The hosted runs for #1245, #1248 and #1250 were successful, as recorded before this mission.
- PR #1251's head failed the **Semantic Context Re-entry** workflow. That workflow runs only on pull requests, so the failure was not a push run on `main`. PR #1253 (`e84f00e6`) fixed the same check per reference. My own repair branch (PR #1254) was superseded and closed unmerged.
- Issue #880 was closed as resolved within its original scope; see section 9.

## 2. The source contract as recovered from code

| Object | What it identifies | Representation-dependent? | Where it is used |
|---|---|---|---|
| Committed revision (40-hex SHA) | The commit; a single identity for the tree | No | Cache keys, audit refs |
| Literal blob (`cat-file blob`, sha1 identity checked by `read_committed_blob`) | Exact committed bytes of one path | No | Committed view reads; the proposed canonical identity (section 6) |
| Committed view bytes (`CommittedFile.read_bytes`) | The bytes a checkout of this commit would write under the local configuration (autocrlf true reproduces CRLF; CR or control bytes route to the checkout path) | Yes, by design | Snapshot build without a worktree |
| Temporary checkout bytes | Bytes Git writes under the local configuration; filter attributes refused | Yes | Snapshot build for non-HEAD or dirty worktrees |
| Active checkout bytes | Bytes currently on disk; admitted when HEAD matches and `status` is clean | Yes, and not verified to be canonical | Clean-HEAD fast path |
| `source_sha256` (fingerprint) | sha256 of the bytes the build read, per cited path | Yes | Claim attributes; currency audit; record-change classification |
| Snapshot digest | sha256 of the serialized snapshot, including fingerprints | Yes, through fingerprints | Cache identity |
| `build_source_at_store` | Acquisition statement | Outside the digest | Stored statement only |

Established guarantees (checked by observation): within one configuration, the committed view, the temporary checkout and a clean active checkout produce identical snapshot digests (section 4, O2).

Descriptive assumptions that do not hold in general: a Git-clean worktree equals the committed bytes (false under hidden index entries, O1); a Git-clean worktree has the canonical representation for the current configuration (false after a configuration change, O4).

## 3. Distinctions that changed the analysis

- **Git-clean is a relation, not a representation.** `git status` says the working file matches the index under Git's normalisation. It does not say the working bytes are the bytes this configuration would check out (O4), nor whether the index entry is compared at all (O1).
- **Committed identity is not byte equality of checkouts.** Two checkouts of one commit under different `core.autocrlf` values are different byte sequences of one committed object.
- **Semantic content and fingerprints are different things.** Across configurations, claim ids, statements, predicates and non-digest attributes are identical; only the digest-bearing attributes differ (O3, O5).
- **Acquisition mechanism is a statement, not an identity.** The stored `build_source_at_store` label is unauthenticated; it is not evidence of which bytes were read.

## 4. Observations

Fingerprints below are the first 12 hex digits.

- **O1 Hidden index entries defeat the clean predicate.** With `assume-unchanged` (tag `h`) or `skip-worktree` (tag `S`) set on a tracked file, `git status` and `git diff` were both empty after an edit. The pre-change code reported `worktree_clean=true`, verified the source, and built a snapshot labelled `active_checkout` whose digest (`c3f2669b...`) differed from a clean clone at the same commit (`278a63a2...`). The authored knowledge pack carried the uncommitted claim.
- **O2 Within a configuration, every path agrees.** With `core.autocrlf=false`: committed view, temporary checkout and clean active checkout all gave `d0ac6ade3ed0`. With `core.autocrlf=true`: all gave `e8d7697f347e`. Under `autocrlf=true`, a dirty worktree forces the committed view, which gave the same digest as the clean active checkout. The dirty-forcing case was observed only under `autocrlf=true`.
- **O3 Across configurations, one committed blob gives different digests.** The committed blob of `docs/x.md` had sha256 `475d82...`. Under LF the working bytes were `475d82...` and under CRLF they were `9242cb...`. The snapshot digests differed (`d0ac...` versus `e8d7...`). Claim content excluding fingerprints was identical, including Python import claims. Relation content differed only in digest-bearing attributes; with 64-hex digests masked, the relations were identical.
- **O4 A Git-clean worktree in a non-canonical representation gives a different digest on the active path.** In one clone whose files were checked out under `autocrlf=false`, I set `autocrlf=true` without re-checking out. `git status` stayed clean. The active-path digest was `d0ac...` (LF bytes), while the committed view and temporary checkout gave `e8d7...` (CRLF). So within one clone and one configuration, the digest for a SHA depends on which acquisition built the cached snapshot. The cache is keyed by SHA alone.
- **O5 Audit reported false drift across configurations.** An index built under LF was audited against a CRLF checkout of the same commit. Before the correction, the audit reported `source_changed` for two paths whose committed bytes had not changed. After the correction it reports no drift and lists both paths under `representation_explained_sources`.
- **O6 The correction still detects an index built from hidden bytes.** An index built by the pre-change code from the O1 scenario has a digest no committed blob explains. The corrected audit reports `source_changed` for that pack against the clean clone.
- **O7 Cleanup visibility.** With a file held open inside a temporary checkout, the removal failed. A successful operation now emits a `RuntimeWarning` naming the residue and the `git worktree prune` remedy. A failing operation keeps its own `KeyError` and gains an `__notes__` entry for the cleanup failure. A clean run emits nothing. Three residues created by this session's test were removed. One residue in the temp directory belongs to another process and was left alone.
- **O8 Cost.** On a 5,873-file repository, the new hidden-entry read takes 0.037 s and the full `inspect_worktree_context` takes 0.239 s. The owner repository has zero hidden entries, so its behaviour does not change.

## 5. Alternative arrangements

- **A. Canonical committed-blob identity for every fingerprint and digest.** Representation-invariant by construction. It needs each active-path file's blob identity, which the index already has for clean files. It changes digests for CRLF configurations, so snapshot caches must be rebuilt there and retrieval comparisons across snapshots need the same identity. Historical committed fingerprints from LF checkouts remain valid, because the owner's LF checkouts equal the literal bytes; they would be reported as representation-explained, not reinterpreted.
- **B. Explicit representation qualification.** Record the representation with each snapshot and report cross-representation comparisons as not assessed. Honest and needs no value migration, but it does not restore cross-configuration comparability and does not fix O4.
- **C. Dual fingerprints (literal and representation).** Accurate, but a schema change and double hashing.
- **D. Line-ending normalisation before hashing text.** Representation-insensitive, but it would treat an EOL-only commit as unchanged, which weakens exact-byte evidence where it matters. It also changes every CRLF-built digest. Rejected for identity; the same idea is used only for explaining a recorded digest (see the implemented correction below).
- **E. Refuse or route when the representation cannot be established.** A blanket EOL refusal would break ordinary Windows checkouts and was not selected. A narrow form, routing the active fast path to the committed view when a working file is not in the canonical representation, is the candidate for the next responsibility (section 10).
- **F. Git object identity as the currency test across revisions.** Currency of a cited path between two revisions is a question about committed object identity, which Git already answers. Implemented partially now: a mismatch is explained only when the committed object is identical at both revisions. Not yet: direct object-identity comparison without any digest.

**Implemented now:** the three independently useful corrections in section 7, which do not change any identity or stored value.

**Retained decision (not implemented):** A combined with F. Committed object identity governs cross-revision and cross-configuration comparison; checkout representation becomes a qualified observation. Migration consequences: new digest semantics on CRLF configurations mean rebuilt derived caches; the retrieval record-change classification still compares digests across snapshots and would need object identities recorded per source; no committed record is rewritten, and existing fingerprints are classified, not reinterpreted.

## 6. What each consumer actually requires

- **Snapshot cache keyed by SHA.** Needs one digest per SHA for a given configuration. O4 violates this within one clone.
- **Source currency audit.** Needs a committed-level answer, with any digest mismatch explained (implemented).
- **Retrieval record-change classification.** Compares fingerprints across two snapshots. Representation-dependent across configurations. Not corrected here.
- **Patch rehearsal.** Applies a candidate to a temporary checkout made under the local configuration. Both sides use the same path, so paired comparisons hold. Not separately verified here.
- **Execution integrity (framework and target checkouts).** Needs a clean HEAD with no hidden entries (implemented).
- **Semantic reading (claims and relations).** Needs content invariance under line endings. Verified for one claim family (section 4, O3); not verified for every parser.

## 7. Corrections integrated in this PR

1. `hidden_index_flag_paths` (worktree_context.py) reads `ls-files -v` tags. `inspect_worktree_context` counts hidden entries as not clean. `verified_tracked_sources`, `framework_tree_unchanged`, `TargetCheckout.verify_integrity` and `knowledge-build` refuse with the reason. `changed_paths_since_indexed_ref` reports hidden entries as unverified changes. The workspace query falls through to the committed view.
2. `temporary_commit_checkout` (source_access.py) reports cleanup residue. Success emits `RuntimeWarning`; failure attaches a note to the operation's own exception. Only the worktree this call created is removed; no prune runs.
3. `audit_knowledge_sources` (knowledge_store.py) explains a digest mismatch as line-ending representation only when the committed object is identical at the indexed and current revisions (literal object lookup) and both the recorded digest and the digest of the bytes read now are digests of that blob's exact bytes or its CRLF form. The explanation memo is keyed by path and recorded digest. The explanation is disclosed in `representation_explained_sources`.
4. `temporary_commit_checkout` (source_access.py) creates the temporary tree with `core.sparseCheckout=false`. Before this, a sparse repository's temporary tree held only the materialized paths, so a snapshot of it silently covered less than the commit (observed: a two-path sparse repository materialized one path).
5. `hidden_index_flag_paths` reads with the pathspec `:/`, so it covers the whole repository from any subdirectory (observed: a subdirectory argument previously returned no entries). `worktree_clean` in `semantic_architecture/stewardship_validation.py` also treats hidden entries as not clean. The Campaign target snapshot's `dirty` flag is deliberately unchanged: its digest already hashes hidden bytes, and changing the flag would change `snapshot_sha256` and drift every historical Campaign bound to such a repository. This is an owner decision, left open.

## 8. Performance and compatibility

- No identity format or snapshot schema changed. No existing stored value is rewritten or reinterpreted, and Campaign target snapshots keep their `dirty` flag (section 7, item 5).
- The new read costs one `ls-files -v` process per inspection (O8). The clean fast path is unchanged for repositories without hidden entries.
- `knowledge-build` now refuses a dirty active checkout before reading it rather than after. The outcome is the same refusal, with a clearer reason.
- Repositories with no assume-unchanged or skip-worktree entries are unaffected. A repository with such entries is refused by the active-checkout knowledge build and verified-source paths, and reports `worktree_clean` false in stewardship validation output. A sparse checkout is one such repository. Its temporary tree is now complete rather than partial, so it is a full checkout and costs more time and disk than before.
- Audit reads blobs only for paths whose digests mismatch.
- `inspect_worktree_context` gains `hidden_index_flag_count`; `changed_paths_since_indexed_ref` gains `unverified_hidden_index_paths`. Both are additive.

## 9. Issue #880

Closed as resolved within its original scope (resolving commit `bf7a3b3d`, #1199). The guarded reads are the two named modules' calls. The residual raw calls and hidden-entry gap are recorded in the closure comment as separate responsibilities.

## 10. Next responsibility

The representation witness for the active fast path (O4), taken up in [the representation-witness note](2026-12-04-representation-witness.md). It reads Git's line-ending classes once, applies only to the plain configuration, and refuses a mismatched active build with the temporary-checkout route instead of routing automatically. The committed-view fallback that this section first proposed was not taken, because it changes the acquisition label. This is the smallest step toward alternative E and does not require the migration in section 5.

## 11. Tests, checks and limits

- Unit and synthetic tests: NOT_RUN (construction-phase rule). Checks run: compile of changed modules, ASCII check on changed lines, and the real-path observations above.
- Hosted CI was not waited on, per the repository merge rule.
- Scratch repositories used system `core.autocrlf=true` and an explicit repository-local value per clone. Results for other platforms and for `core.eol` were not observed.
- Relation equality was checked for one import and structure fixture, not for every source family.
- Sparse checkouts (`git sparse-checkout`) set skip-worktree on excluded paths. The predicate counts those entries, so the active path refuses a sparse checkout (observed: `hidden_index_flag_count` = 1 for a two-path repository). The refusal message names sparse-checkout exclusions. A consumer that indexed only the materialized paths of a sparse checkout now gets this refusal; the remedy is `--temporary-checkout`, whose tree is complete (observed: both paths present, zero hidden entries). The committed view was not affected.
- Not established: that the active fast path's digest is ever compared against a committed-view digest in production consumers; that any consumer outside the audit reads the explanation field.
