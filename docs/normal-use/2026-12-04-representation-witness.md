# Representation witness for the active snapshot path (2026-12-04)

Next responsibility named by [the source-identity note](2026-12-04-source-identity-representation.md), section 10. Observation O4 there: a clean working copy in a non-canonical representation for the current `core.autocrlf` gives a different snapshot digest on the active path than the committed view or a temporary checkout does. Real-path runs in scratch Git repositories on Windows, system `core.autocrlf=true`, with an explicit repository-local value per clone. No unit or synthetic tests were run (construction-phase rule). Baseline for every "unchanged" or "admitted as before" statement below is `main`, which has no witness.

## 1. Decision

A snapshot built from the active checkout now first checks each regular tracked file's working representation against the one this configuration checks out. A mismatch refuses the build. The CLI names the route (`--temporary-checkout`); library callers receive the message, which names a temporary committed checkout. This is refusal, not automatic routing, for two reasons: the acquisition label stays truthful, and the route is the same one that hidden index entries already use.

Scope:

- Applied in `build_knowledge_snapshot` on the active-checkout route (`verified_tracked_sources(..., representation=True)`): a mismatch refuses. This includes the CLI active-checkout knowledge build.
- Applied in the workspace query fast path (`workspace_knowledge._snapshot_for`, clean HEAD branch) before its checkout snapshot is used. A mismatch there does not refuse: control falls through to the committed view, then to a temporary checkout. A Git failure raises (fail closed). When `include_js_module_imports` is set, the committed view is not tried and a mismatch goes straight to the temporary checkout.
- Applied to temporary checkouts too: the checkout is verified with `representation=True` like any active tree. Those are created by Git under the same configuration, so the witness should pass there; it acts as a self-check. On `main` the temporary route does not read configuration scope; with this change it does, through the witness (see Limits).
- Not applied to the other `verified_tracked_sources` callers, which keep their `main` behaviour: `semantic_cli.py` (around lines 267 and 306), `knowledge_intervention.py`, `workspace_orientation.py` (clean-HEAD reads, no witness), `source_relationships.py`, `patch_rehearsal.py`, `refactor_preview.py`, and the knowledge audit in `knowledge_store.py`. They read active bytes without the representation check. This is a stated limit, not a verification.

## 2. Observations

Git's checkout classes in a scratch repository (`git ls-files --eol`), index classes against worktree classes after a checkout:

| index class | `core.autocrlf` true | `core.autocrlf` false |
|---|---|---|
| `lf` (LF only) | `crlf` | `lf` |
| `crlf` | `crlf` | `crlf` |
| `mixed` | `mixed` | `mixed` |
| `none` (no newline) | `none` | `none` |
| `-text` (binary, or lone CR) | `-text` | `-text` |

So under plain configuration only the LF-only class changes at checkout, and only when `core.autocrlf` is true. This is the rule `representation_witness` applies.

- **W1 canonical, `core.autocrlf=true`.** Witness: canonical, 6 of 6 files checked. Build admitted.
- **W2 canonical, `core.autocrlf=false`.** Witness: canonical. Build admitted.
- **W3 O4, LF files written under false, config switched to true, no checkout.** `git status` is clean, because status normalises line endings. Witness: mismatch on `lf.txt`. `verified_tracked_sources` refuses. An end-to-end build refuses with the new message, and the snapshot is not stored.
- **W4 the opposite switch, CRLF files written under true, config switched to false.** Status is dirty, so the existing clean predicate refuses before the witness runs. The witness also reports `lf.txt`. The witness does not change that outcome.
- **W5 `text=auto` on a tracked path.** Witness: `not_applicable` (conversion attributes). The build is admitted as on `main`. This is a limit, not a verification.
- **W6 `core.eol` set.** Witness: `not_applicable`. Admitted as on `main`.
- **W7 cost on the owner repository**, 5,038 tracked regular files, best of three: about 1.1 s in total. Of that, `git ls-files --eol` (which reads the working bytes) takes about 0.87 s, `check-attr` about 0.10 s, and `ls-files -s` about 0.05 s. The witness reported 16 mismatches in the owner's working tree; these are the files already modified, matching the dirty status.
- **W8 workspace fast path, O4 reproducer** (scratch repository, LF committed under `core.autocrlf=false`, config switched to `true`, no checkout; probe run through `workspace_knowledge._snapshot_for`). Status clean; witness mismatch on 4 files. Acquisition `committed_object_view`; snapshot equal to a temporary committed checkout's. Control: the unwitnessed active-checkout snapshot of the same tree is not equal to the temporary checkout's, which is the divergence the guard prevents. Re-run after the review-round-2 edits: same result.
- **W9 workspace fast path, canonical** (CRLF under `true` and LF under `false`, both clean). Witness canonical. Acquisition `active_checkout`; snapshot equal to the temporary checkout's. Admission unchanged. Re-run: same result.
- **W10 witness cost on the sensemaking worktree itself**: 5,878 regular files, canonical; 1.62 s on the first run and 1.41 s on the re-run. The witness runs on each cold fast-path build (cache miss or refresh). A warm read reuses the cached snapshot for the commit and does not run it.
- **W11 `filter` attribute on a tracked path** (scratch repository, `*.md filter=scratchfilter` with no driver configured; the O4 switch as in W8). Witness: `not_applicable` (conversion attributes). Acquisition `active_checkout`: admitted as on `main`. The temporary route refuses the same commit by design (`target_ref assigns Git filters to tracked paths`), so the active checkout is the only route for such a repository. An earlier revision of this change refused the O4 state of such a tree (its rule would report `mismatch`, derived from the rule and not run); the `filter` check removed that refusal. Relative to `main`, admission is unchanged. Whether filter repositories should refuse on mismatch is an owner decision (see Limits).
- **W12 scope reporting unavailable (simulated)**: the scoped configuration read was forced to fail on real Git, and the witness used its unscoped fallback. Canonical (B, C) and mismatch on 4 files (A) gave the same results as the scoped read. With `extensions.worktreeConfig` on, the witness refused with a message naming the Git 2.26 requirement. This exercises the fallback logic; no Git binary older than 2.26 was run.
- **W13 CLI hint** (real mapper, `semantic_cli._refusal`): the witness refusal gets the `--temporary-checkout` hint when the flag is not set, and no hint when it is set.

## 3. Method

- `ls-files -s` selects regular files (modes 100644 and 100755). Symbolic links and submodules are excluded, as the source reader excludes them.
- `check-attr` reads `text`, `eol`, `ident`, `crlf`, `working-tree-encoding` and `filter` for those files. Any value other than unspecified (and, for `text`, unset) makes the witness `not_applicable`.
- `core.eol` set makes the witness `not_applicable`.
- The expected worktree class of a file is its index class, except LF-only with `core.autocrlf` true (and `text` not unset), which is expected as `crlf`.
- Mismatches are reported as a count and the first 20 paths; a path with several index stages counts once. The refusal names the first three.
- Every regular path must appear in `ls-files --eol` output. A regular path without a record raises instead of being silently left unwitnessed.
- Git failures in the witness raise `ValueError`, with stderr and the OS error text passed through `ascii()` so the message stays ASCII.
- Configuration is read as a fresh temporary worktree would see it: `core.autocrlf` and `core.eol` entries with worktree scope are excluded, because such a checkout never inherits them. The scoped read (`config --show-scope`, Git 2.26 or later) does this directly. Without it, the witness reads the same keys unscoped, which is exact only while `extensions.worktreeConfig` is off; with it on, the witness refuses.
- The CLI appends the `--temporary-checkout` hint to this refusal (`semantic_cli._TEMPORARY_CHECKOUT_REFUSALS`, matched by prefix). Library callers receive the message without the hint.

## 4. Limits

- Plain configuration only. Repositories with `text`, `eol`, `ident`, `crlf`, `working-tree-encoding` or `filter` attributes on a tracked regular path, or with `core.eol`, get no claim (`not_applicable`); O4 stays open there and their admission is unchanged from `main`. This is a deliberate narrowing. For `filter`, the witness cannot predict a filter's output, so refusing on a mismatch would be a new admission rule for repositories that use filters (for example, Git LFS). That choice is an owner decision and is not made here.
- Symbolic links could not be created on this host, so the symbolic-link exclusion is not observed here. It follows from the mode filter, not a run.
- Submodule entries are excluded by mode, not observed.
- Cost grows with the number of tracked regular files. Each Git call in the witness has a 60 s timeout; `ls-files --eol`, which reads every working file, is the long one. On a very large tree a cold query can raise (fail closed) instead of answering.
- Git older than 2.26: see W12 and Method. The fallback is exact only while `extensions.worktreeConfig` is off, and it was verified by simulation on current Git.
- The temporary-checkout route now reads configuration scope through the witness. On `main` it did not, so this is a new dependency of that route, and it is covered by the same fallback.
- Snapshots cached before this change are not re-witnessed. A warm read whose cached snapshot passes the read-scope admission reuses it without the witness. If admission fails, the read rebuilds cold and is witnessed. Existing snapshots are neither invalidated nor reinterpreted; a `refresh` or a new commit recomputes through the witness.
- Worktree-scoped `core.autocrlf` and `core.eol` are excluded by design (see Method). Such a tree is compared with the repository-scope expectation: it usually differs and is reported as a mismatch (the fast path falls through, the build refuses). A tree whose files match both expectations, such as binary-only or CRLF-only content, is canonical, which is correct for those files.
- The witness reads configuration and index metadata once, before the snapshot read. A configuration change made during the build is not detected. A line-ending-only edit made during the build is not detected either: the after-build check compares HEAD and status, and status normalises line endings.
- Other active-checkout readers are unchanged (Scope), including `workspace_orientation.py`, which reads the clean HEAD checkout without the witness.
- Retrieval record-change classification is unchanged.
- Unit and synthetic tests: NOT_RUN. Hosted CI not awaited, per the merge rule.

## 5. Consequences for existing data

No identity format, stored value or snapshot schema changed. A cold build that previously succeeded on a non-canonical plain-configuration checkout is now refused; a canonical one is unaffected. A cold workspace query over such a checkout now answers from the committed representation instead of the working bytes, and a Git failure in the witness makes that cold query raise where it previously answered. Warm queries and existing cached snapshots are unchanged. Repositories with the attributes or `core.eol` listed in Limits keep the admission they have on `main`. A cold fast-path build adds roughly 1.1 to 1.6 s, scaling with tracked file count (W7, W10). On Git older than 2.26 with `extensions.worktreeConfig` off, the witness works through the fallback rather than failing every active build.
