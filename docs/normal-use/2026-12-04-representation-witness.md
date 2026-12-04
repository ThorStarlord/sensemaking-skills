# Representation witness for the active snapshot path (2026-12-04)

Next responsibility named by [the source-identity note](2026-12-04-source-identity-representation.md), section 10. Observation O4 there: a clean working copy in a non-canonical representation for the current `core.autocrlf` gives a different snapshot digest on the active path than the committed view or a temporary checkout does. Real-path runs in scratch Git repositories on Windows, system `core.autocrlf=true`, with an explicit repository-local value per clone. No unit or synthetic tests were run (construction-phase rule).

## 1. Decision

A snapshot built from the active checkout now first checks each regular tracked file's working representation against the one this configuration checks out. A mismatch refuses the build and names the route: `--temporary-checkout`. This is refusal, not automatic routing, for two reasons: the acquisition label stays truthful, and the route is the same one that hidden index entries already use.

Scope:

- Applied only in `build_knowledge_snapshot` (`verified_tracked_sources(..., representation=True)`). Audit, query, orientation, patch rehearsal and the other `verified_tracked_sources` callers are unchanged.
- Applied to temporary checkouts too. Those are created by Git under the same configuration, so the witness should pass there; it acts as a self-check.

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

## 3. Method

- `ls-files -s` selects regular files (modes 100644 and 100755). Symbolic links and submodules are excluded, as the source reader excludes them.
- `check-attr` reads `text`, `eol`, `ident`, `crlf` and `working-tree-encoding` for those files. Any value other than unspecified (and, for `text`, unset) makes the witness `not_applicable`.
- `core.eol` set makes the witness `not_applicable`.
- The expected worktree class of a file is its index class, except LF-only with `core.autocrlf` true (and `text` not unset), which is expected as `crlf`.
- Mismatches are reported as a count and the first 20 paths. The refusal names the first three.

## 4. Limits

- Plain configuration only. Repositories with `text`, `eol`, `ident`, `crlf` or `working-tree-encoding` attributes, or `core.eol`, are not witnessed, so O4 stays open there. This is a deliberate narrowing: extending the rule needs Git's conversion semantics per attribute, and the committed view has its own refusal for those.
- Symbolic links could not be created on this host, so the symbolic-link exclusion is not observed here. It follows from the mode filter, not a run.
- Submodule entries are excluded by mode, not observed.
- Cost grows with the number of tracked regular files, because `ls-files --eol` reads each working file.
- Retrieval record-change classification and the query fast path are unchanged.
- Unit and synthetic tests: NOT_RUN. Hosted CI not awaited, per the merge rule.

## 5. Consequences for existing data

No identity format, stored value or snapshot schema changed. A build that previously succeeded on a non-canonical plain-configuration checkout is now refused; a canonical one is unaffected. Existing snapshots are not reinterpreted.