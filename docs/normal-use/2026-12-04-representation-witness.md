# Representation witness for the active snapshot path (2026-12-04)

Status: accepted as a bounded transitional safeguard, not a completed representation-independent source architecture (owner decision 5, [source-integrity owner decisions](2026-12-04-source-integrity-owner-decisions.md)).

Next responsibility named by [the source-identity note](2026-12-04-source-identity-representation.md), section 10. Observation O4 there: a clean working copy in a non-canonical representation for the current `core.autocrlf` gives a different snapshot digest on the active path than the committed view or a temporary checkout does. Real-path runs in scratch Git repositories on Windows, system `core.autocrlf=true`, with an explicit repository-local value per clone. No unit or synthetic tests were run (construction-phase rule). Baseline for every "unchanged" or "admitted as on main" statement below is `main`, which has no witness.

## 1. Decision

For repositories in plain configuration, a snapshot built from the active checkout now first checks each regular tracked file's working representation against the one this configuration checks out. A mismatch refuses the build. Repositories outside plain configuration get no claim (Limits). The CLI names the route (`--temporary-checkout`); library callers receive the message without that hint. This is refusal, not automatic routing, for two reasons: the acquisition label stays truthful, and the route is the same one that hidden index entries already use.

Scope:

- Applied in `build_knowledge_snapshot` on the active-checkout route (`verified_tracked_sources(..., representation=True)`): a mismatch refuses. This includes the CLI active-checkout knowledge build.
- Applied in the workspace query fast path (`workspace_knowledge._snapshot_for`, clean HEAD branch) before its checkout snapshot is used. A mismatch there does not refuse: control falls through to the committed view, then to a temporary checkout. A Git failure raises (fail closed). When `include_js_module_imports` is set, the committed view is not tried and a mismatch goes straight to the temporary checkout.
- Applied to temporary checkouts built by `build_knowledge_snapshot`, which is the workspace and CLI temporary routes. The checkout is verified with `representation=True` like any active tree. Those are created by Git under the same configuration, so the witness should pass there; it acts as a self-check. On `main` the temporary route does not read configuration scope; with this change it does, through the witness (see Limits). The temporary branch in `workspace_orientation.py` is not witnessed (below).
- Not applied to the other `verified_tracked_sources` callers, which keep their `main` behaviour: `semantic_cli.py` (around lines 269 and 308), `knowledge_intervention.py`, `workspace_orientation.py` (clean-HEAD and temporary branches, no witness), `source_relationships.py`, `patch_rehearsal.py`, `refactor_preview.py`, and the knowledge audit in `knowledge_store.py`. They read active bytes without the representation check. This is a stated limit, not a verification.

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
- **W7 cost on the owner repository**, 5,038 tracked regular files, best of three: about 1.1 s in total. Of that, `git ls-files --eol` (which reads the working bytes) takes about 0.87 s, `check-attr` about 0.10 s, and `ls-files -s` about 0.05 s. The witness reported 16 mismatches in the owner's working tree. The witness does not read status, so whether these are the files already modified was not checked.
- **W8 workspace fast path, O4 reproducer** (scratch repository, LF committed under `core.autocrlf=false`, config switched to `true`, no checkout; probe run through `workspace_knowledge._snapshot_for`). Status clean; witness mismatch on 4 files. Acquisition `committed_object_view`; snapshot equal to a temporary committed checkout's. Control: the unwitnessed active-checkout snapshot of the same tree is not equal to the temporary checkout's, which is the divergence the guard prevents. Re-run after the later review edits: same result.
- **W9 workspace fast path, canonical** (CRLF under `true` and LF under `false`, both clean). Witness canonical. Acquisition `active_checkout`; snapshot equal to the temporary checkout's. Admission unchanged. Re-run: same result.
- **W10 witness cost on the sensemaking worktree itself**: 5,878 regular files, canonical; 1.62 s on the first run and 1.41 s and 1.54 s on re-runs. The witness runs on each cold fast-path build (cache miss or refresh). A warm read reuses the cached snapshot for the commit and does not run it.
- **W11 `filter` attribute on a tracked path** (scratch repository, `*.md filter=scratchfilter` with no driver configured; the O4 switch as in W8). Witness: `not_applicable` (conversion attributes). Acquisition `active_checkout`: admitted as on `main`. The temporary route refuses the same commit by design (`target_ref assigns Git filters to tracked paths`), so the active checkout is the only route for such a repository. An earlier revision of this change refused the O4 state of such a tree (its rule would report `mismatch`, derived from the rule and not run); the `filter` check removed that refusal. Relative to `main`, admission is unchanged. Owner decision 1 preserves this admission: no blanket refusal for filter-attributed repositories (see Limits).
- **W12 scope reporting unavailable (simulated)**: the scoped configuration read was forced to fail on real Git, and the witness used its unscoped fallback. Canonical (B, C) and mismatch on 4 files (A) gave the same results as the scoped read. With `extensions.worktreeConfig` on, the witness refused. This exercises the fallback logic; no Git binary older than 2.26 was run.
- **W13 CLI hint** (real mapper, `semantic_cli._refusal`): the mismatch refusal gets the `--temporary-checkout` hint when the flag is not set, and no hint when it is set. "Representation check unavailable" refusals get no hint.
- **W14 `core.autocrlf` parsing** (real Git): `2` is read as true (the witness is canonical for files Git checks out with CRLF, and the active snapshot equals the temporary checkout's). `garbage` gives `not_applicable` with a reason; the witness does not raise for it. Git itself may refuse such a value, so the no-claim outcome is the conservative one. The parser reads `true/yes/on`, `false/no/off`, the empty value and decimal integers as Git does; `input` converts nothing. Git also reads hex and `k/m/g`-suffixed integers; this check does not, and gives `None` for them (not_applicable for `core.autocrlf`, refusal for `extensions.worktreeConfig`), which is the safe outcome. Under the earlier four-string reading, `2` would have been read as false and the same tree would have been reported as a mismatch; that is derived from the rule, not run.

## 3. Method

- `ls-files -s` selects regular files (modes 100644 and 100755). Symbolic links and submodules are excluded by mode; the witness does not read them.
- `check-attr` reads `text`, `eol`, `ident`, `crlf`, `working-tree-encoding` and `filter` for those files. Any value other than unspecified (and, for `text`, unset) makes the witness `not_applicable`.
- `core.eol` set makes the witness `not_applicable`.
- `core.autocrlf` is read as Git reads booleans (decimal integers included; hex and suffixed integers are not read); `input` converts nothing; a value the reader does not accept makes the witness `not_applicable`.
- The expected worktree class of a file is its index class, except LF-only with `core.autocrlf` true (and `text` not unset), which is expected as `crlf`.
- Mismatches are reported as a count and the first 20 paths; a path with several index stages counts once. The refusal names the first three.
- Every regular path must appear in `ls-files --eol` output. A regular path without a record raises instead of being silently left unwitnessed.
- Git failures in the witness raise `ValueError`, with stderr and the OS error text passed through `ascii()` so the message stays ASCII.
- Configuration is read as a fresh temporary worktree would see it: `core.autocrlf` and `core.eol` entries with worktree scope are excluded, because such a checkout never inherits them. The scoped read (`config --show-scope`, Git 2.26 or later) does this directly. Without it, the witness reads the same keys unscoped, which is exact only while `extensions.worktreeConfig` is off; with it on, the witness refuses.
- The CLI appends the `--temporary-checkout` hint to the mismatch refusal (`semantic_cli._TEMPORARY_CHECKOUT_REFUSALS`, matched by prefix). Library callers receive the message without the hint.

## 4. Limits

- Plain configuration only. Repositories with `text`, `eol`, `ident`, `crlf`, `working-tree-encoding` or `filter` attributes on a tracked regular path, or with `core.eol`, get no claim (`not_applicable`); O4 stays open there and their admission is unchanged from `main`. This is a deliberate narrowing. For `filter`, the witness cannot predict a filter's output, so refusing on a mismatch would be a new admission rule for repositories that use filters (for example, Git LFS). Owner decision 1 (2026-12-04) keeps the current admission and the honest `not_applicable` claim boundary; blanket refusal is not introduced.
- Symbolic links could not be created on this host, so the symbolic-link exclusion is not observed here. It follows from the mode filter, not a run. The committed view refuses symbolic links and tracks submodules as gitlinks; the witness reads neither.
- Submodule entries are excluded by mode, not observed.
- Cost grows with the number of tracked regular files. Timeouts: the scoped configuration read has 120 s (`committed_source`); the other witness calls have 60 s; `ls-files --eol`, which reads every working file, is the long one. A timeout on the scoped read is followed by the unscoped read, which also has 60 s. On a very large tree a cold query can raise (fail closed) instead of answering.
- Git versions: the scoped read needs Git 2.26 or later. Below that, the witness uses the unscoped read (exact only while `extensions.worktreeConfig` is off; with it on, it refuses; W12). The witness also needs `ls-files --eol` and `check-attr --stdin`. Their minimum Git versions were not verified in this environment; a Git without them raises and the build refuses (fail closed). No older Git was run.
- The temporary-checkout route now reads configuration scope through the witness. On `main` it did not, so this is a new dependency of that route, covered by the same fallback.
- Snapshots cached before this change are not re-witnessed. A warm read whose cached snapshot passes the read-scope admission reuses it without the witness. If admission fails, the read rebuilds cold and is witnessed; the store may then refuse conflicting content and ask for `--refresh`. Existing snapshots are neither invalidated nor reinterpreted; owner decision 4 (2026-12-04) keeps that rule, and stronger evidence where consequential comes through the existing `refresh` and audit mechanisms.
- Worktree-scoped `core.autocrlf` and `core.eol` are excluded by design (see Method). Such a tree is compared with the repository-scope expectation: it usually differs and is reported as a mismatch (the fast path falls through, the build refuses). A tree whose files match both expectations, such as binary-only or CRLF-only content, is canonical, which is correct for those files.
- The witness reads configuration and index metadata once, before the snapshot read. A configuration change made during the build is not detected. A line-ending-only edit made during the build is not detected either: the after-build check compares HEAD and status, and status normalises line endings.
- The temporary-checkout self-check can fire only if Git writes bytes the rule does not predict. Its refusal names the working bytes and the digest, not a route.
- Other active-checkout readers are unchanged (Scope), including `workspace_orientation.py`, which reads the clean HEAD checkout without the witness.
- Retrieval record-change classification is unchanged.
- Unit and synthetic tests: NOT_RUN. Hosted CI not awaited, per the merge rule.

## 5. Consequences for existing data

No identity format, stored value or snapshot schema changed. A cold build that previously succeeded on a non-canonical plain-configuration checkout is now refused; a canonical one is unaffected. A cold workspace query over such a checkout now answers from the committed representation instead of the working bytes, and a Git failure in the witness makes that cold query raise where it previously answered. Warm queries and existing cached snapshots are unchanged. Repositories with the attributes or `core.eol` listed in Limits keep the admission they have on `main`. A cold fast-path build adds roughly 1.1 to 1.6 s, scaling with tracked file count (W7, W10). On Git older than 2.26 with `extensions.worktreeConfig` off, the witness works through the unscoped read rather than failing every active build, provided `ls-files --eol` and `check-attr --stdin` are available (not verified below the current Git).

## 6. Correction (2026-12-05): worktree-scoped configuration premise

Sections 3 and 4 say a fresh temporary worktree never inherits this worktree's `config.worktree` entries, so those entries are excluded. That premise is false on Git 2.51.0: `git worktree add` copies `config.worktree` into the new worktree's administrative directory, and a reference checkout then writes the copied conversion. Observed in scratch clones with system and global configuration isolated: a root with worktree-scoped `core.autocrlf=true` served LF through the committed view while `git worktree add --detach` checked out CRLF.

The shared reader `_conversion_config` now refuses (raises `CommittedSourceUnsupported`) when any worktree-scoped `core.autocrlf` or `core.eol` exists, and when any `includeIf` section is visible alongside such a key. The witness catches that refusal and falls back to the unscoped read, which refuses whenever `extensions.worktreeConfig` is on. A worktree-scoped conversion therefore makes the witness refuse, where Sections 3 and 4 described exclusion. The conditional-include half of the premise is also unsound: an `includeIf` condition is evaluated against the gitdir and branch of the reading worktree, which a temporary checkout does not share. The witness's unscoped fallback still reads conditional includes in the root context; that residual limit is not addressed here. Unit and synthetic tests: NOT_RUN.

Further correction (2026-12-05, see the [source-integrity record](2026-12-05-source-integrity-conditional-configuration.md)): that residual limit is repaired. A configuration the witness cannot judge now reports `unsupported`, never a canonical verdict and never an unscoped reading of conditional includes. The build path refuses it, and the workspace fast path falls through to the committed view and then the checkout.
