# Representation witness for the active snapshot path (2026-12-04)

Next responsibility named by [the source-identity note](2026-12-04-source-identity-representation.md), section 10. Observation O4 there: a clean working copy in a non-canonical representation for the current `core.autocrlf` gives a different snapshot digest on the active path than the committed view or a temporary checkout does. Real-path runs in scratch Git repositories on Windows, system `core.autocrlf=true`, with an explicit repository-local value per clone. No unit or synthetic tests were run (construction-phase rule).

## 1. Decision

A snapshot built from the active checkout now first checks each regular tracked file's working representation against the one this configuration checks out. A mismatch refuses the build and names the route: `--temporary-checkout`. This is refusal, not automatic routing, for two reasons: the acquisition label stays truthful, and the route is the same one that hidden index entries already use.

Scope:

- Applied in `build_knowledge_snapshot` on the active-checkout route (`verified_tracked_sources(..., representation=True)`): a mismatch refuses.
- Applied in the workspace query fast path (`workspace_knowledge._snapshot_for`, clean HEAD branch) before its checkout snapshot is used. A mismatch there does not refuse: control falls through to the committed view, then to a temporary checkout, so the answer is the committed representation. A Git failure in the witness raises (fail closed).
- Applied to temporary checkouts too. Those are created by Git under the same configuration, so the witness should pass there; it acts as a self-check.
- Not applied to the other `verified_tracked_sources` callers (audit, orientation, patch rehearsal, relationships, refactor preview), which keep their previous behaviour. They read active bytes without the representation check; that is a stated limit, not a verification.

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
- **W5 `text=auto` on a tracked path.** Witness: `not_applicable` (conversion attributes). The build is admitted as before. This is a limit, not a verification.
- **W6 `core.eol` set.** Witness: `not_applicable`. Admitted as before.
- **W7 cost on the owner repository**, 5,038 tracked regular files, best of three: about 1.1 s in total. Of that, `git ls-files --eol` (which reads the working bytes) takes about 0.87 s, `check-attr` about 0.10 s, and `ls-files -s` about 0.05 s. The witness reported 16 mismatches in the owner's working tree; these are the files already modified, matching the dirty status.
- **W8 workspace fast path, O4 reproducer** (scratch repository, LF committed under `core.autocrlf=false`, config switched to `true`, no checkout; probe run through `workspace_knowledge._snapshot_for`). Status clean; witness mismatch on 4 files. Acquisition `committed_object_view`; snapshot equal to a temporary committed checkout's. Control: the unwitnessed active-checkout snapshot of the same tree is not equal to the temporary checkout's, which is the divergence the guard prevents.
- **W9 workspace fast path, canonical** (CRLF under `true` and LF under `false`, both clean). Witness canonical. Acquisition `active_checkout`; snapshot equal to the temporary checkout's. Admission unchanged.
- **W10 witness cost on the sensemaking worktree itself**: 5,878 regular files, one run, 1.62 s, canonical. The witness is added to every fast-path query, so this is the per-query cost to weigh; it is larger than W7 because the tree has more files.

## 3. Method

- `ls-files -s` selects regular files (modes 100644 and 100755). Symbolic links and submodules are excluded, as the source reader excludes them.
- `check-attr` reads `text`, `eol`, `ident`, `crlf` and `working-tree-encoding` for those files. Any value other than unspecified (and, for `text`, unset) makes the witness `not_applicable`.
- `core.eol` set makes the witness `not_applicable`.
- The expected worktree class of a file is its index class, except LF-only with `core.autocrlf` true (and `text` not unset), which is expected as `crlf`.
- Mismatches are reported as a count and the first 20 paths. The refusal names the first three.
- Every regular path must appear in `ls-files --eol` output. A regular path without a record raises instead of being silently left unwitnessed.
- Git failures in the witness raise `ValueError`, with stderr passed through `ascii()` so the message stays ASCII.
- Configuration is read as a fresh temporary worktree would see it: `core.autocrlf` and `core.eol` entries with worktree scope are excluded, because such a checkout never inherits them.

## 4. Limits

- Plain configuration only. Repositories with `text`, `eol`, `ident`, `crlf` or `working-tree-encoding` attributes, or `core.eol`, are not witnessed, so O4 stays open there. This is a deliberate narrowing: extending the rule needs Git's conversion semantics per attribute, and the committed view has its own refusal for those.
- Symbolic links could not be created on this host, so the symbolic-link exclusion is not observed here. It follows from the mode filter, not a run.
- Submodule entries are excluded by mode, not observed.
- Cost grows with the number of tracked regular files, because `ls-files --eol` reads each working file.
- Worktree-scoped `core.autocrlf` and `core.eol` are excluded by design (see Method). A working tree written under a worktree-scoped value that differs from the repository value is not witnessed.
- The witness reads configuration and index metadata once, before the snapshot read. A configuration change made during the build is not detected: the after-build check compares HEAD and status, which cannot show it.
- Retrieval record-change classification is unchanged. Other active-checkout readers outside the build and query fast path are unchanged (Scope).
- Unit and synthetic tests: NOT_RUN. Hosted CI not awaited, per the merge rule.

## 5. Consequences for existing data

No identity format, stored value or snapshot schema changed. A build that previously succeeded on a non-canonical plain-configuration checkout is now refused; a canonical one is unaffected. A workspace query over such a checkout now answers from the committed representation instead of the working bytes, and a Git failure in the witness makes that query raise where it previously answered. Existing snapshots are not reinterpreted. The witness adds roughly 1.1 to 1.6 s per fast-path query, scaling with tracked file count (W7, W10).