# Source-integrity: conditional configuration and checkout representability - 2026-12-05

**Scope:** epic [#1285](https://github.com/ThorStarlord/sensemaking-skills/issues/1285), continuation of [PR #1291](https://github.com/ThorStarlord/sensemaking-skills/pull/1291) (merged `61f9724d`). Base `origin/main` `5d5d22ea`. Owner decisions: a bounded correction of the remaining conditional-configuration deficiency; the representation witness stays an accepted transitional safeguard; no canonical source-identity migration, no propagation to further consumers, filter and historical-identity decisions preserved.

Probes ran in scratch repositories with system and global configuration isolated (`GIT_CONFIG_NOSYSTEM=1`, `GIT_CONFIG_GLOBAL=/dev/null`) on Git 2.51.0. Unit and synthetic tests: NOT_RUN per the construction policy; the probes below are finding-specific confirmation, not a test suite.

## 1. Reconciliation of the previous repair

- #1291 (`61f9724d`), #1292 (`6de5cf19`), #1293 (`9fd1363d`), #1294 (`9bb8368f`), #1295 (`5d5d22ea`) are merged. Post-merge Product Validation and Release Candidate Distribution passed on `5d5d22ea`. Hosted checks on #1291 all passed (Campaign product 3.11 and 3.12, Filesystem security Linux and Windows, Full test suite, Installed core wheel, Repository and Skill contracts, Source-pinned context consumer, v1.0 release distribution).
- Reproduction versus verification: the original defects (worktree-scoped `core.autocrlf`, and a root-visible `includeIf` setting it) were reproduced before #1291. #1291 made the committed view refuse those configurations (S4 and the root-visible case). It did not make the witness refuse them: for the root-visible case the witness still answered `canonical` (M2, Section 3), which this change repairs.

## 2. Retained lesson, critically applied

[lesson:worktree-config-copied-on-add](../../.sensemaking/knowledge/stewardship.json) says a temporary worktree is not a fresh clone of the configuration it reads. Applied to this problem:

- **Version-specific, so not relied on.** The copy of `config.worktree` into a new worktree was observed on Git 2.51.0 only. The repair does not depend on it: a worktree-scoped conversion key is refused whether or not a reference checkout would copy it.
- **Structural, so the repair targets it.** An `includeIf` condition is evaluated against the reading worktree's gitdir and branch. That is Git's evaluation context, not a version quirk.
- **Not covered by the lesson's examples.** The lesson does not state the direction that matters most here: a condition that is inactive in the root but active in a temporary worktree. The root shows no conversion key, so a rule keyed on visible keys cannot see it. The previous repair (#1291) keyed on visible keys and missed this direction.
- **Refinement.** A detached temporary checkout never matches an `onbranch:` condition, so `onbranch` can only be active in the root. Its risk is covered by the same target inspection rather than by a separate rule.

## 3. Three mechanisms, separate evidence obligations

| Mechanism | Status before this change | Evidence | Resolution |
| --- | --- | --- | --- |
| **M1** Conditional include inactive in the root, active in a temporary worktree; the early return skipped the inspection | Reproduced | S1: root shows no conversion key; committed view served LF; temporary checkout wrote CRLF; witness `canonical` | Repaired: conditional includes are inspected whether or not the root shows a key |
| **M2** An intentional refusal read as unavailable scope reporting, sending the witness to the unscoped fallback, which regained a canonical verdict | Reproduced | S2: include active only in the root, working tree CRLF; committed view refused; witness `canonical` while the temporary checkout wrote LF | Repaired: a configuration refusal raises `CommittedConfigurationUnsupported`; the witness reports `unsupported`, never falls back, and the fast path falls through to the checkout |
| **M3** The committed view reads paths a particular Windows checkout cannot materialize | Reproduced as a divergence | A 254-character path: view served 5 bytes; `git worktree add` with `core.longpaths=false` exited 128 ("cannot create directory") | Narrowed claim, no code change: the view makes checkout-byte equivalence for served paths, not physical representability. No consumer requires a successful checkout (Section 5) |

## 4. Verification

Repaired `_conversion_config` and witness, probed in scratch repositories:

| Case | Module (committed view) | Temporary checkout | Witness | Build (`refuse_representation_mismatch`) |
| --- | --- | --- | --- | --- |
| S1 M1: include active only in temporary worktree | refused | CRLF | `unsupported` (was `canonical`) | refused |
| S2 M2: include active only in root, CRLF working tree | refused | LF | `unsupported` (was `canonical`) | refused |
| S3: include that sets no conversion key | LF (served) | LF | `canonical` | proceeds |
| S4: worktree-scoped `core.autocrlf` | refused | CRLF | `unsupported` | refused |
| S5: nested include, no conversion keys | LF (served) | LF | `canonical` | proceeds |
| S6: plain `core.autocrlf=true` | CRLF (served) | CRLF | `mismatch` (LF working tree, correct) | refused |

Fallback path, with the scoped read forced to report unavailable (the Git-before-2.26 route):

| Case | Witness |
| --- | --- |
| F1: include sets `autocrlf` in the root | `unsupported` (fallback does not answer it) |
| F2: include sets nothing | `canonical` |
| F3: plain configuration | `canonical` |

M3 probe: the path length is 254 characters, the view serves it, and a checkout with `core.longpaths=false` fails with exit 128.

Static checks: `ruff` reports one unused import in `workspace_knowledge.py` (`verified_tracked_sources`), which is present on `origin/main` and was not introduced here; it is left alone.

## 5. Decisions and alternatives

- **M1 repair, selected:** inspect each visible `includeIf` target for conversion keys, nested includes or nested conditions, whether or not the root shows a key. Preserves ordinary supported configurations (S3, S5 remain on the committed route).
  - Rejected: refuse on any `includeIf`. Common work/personal splits would lose the committed route (about 14 to 17 times slower by the earlier measurements) without any conversion risk.
  - Rejected: keep the visible-key rule. That is the defect (S1).
- **M2 repair, selected:** a distinct `unsupported` status. The fast path falls through to the committed view and then to the checkout; the build path refuses with the temporary-checkout hint.
  - Rejected: `not_applicable` for unsupported configurations. That would let the active build publish working bytes that the witness could not judge, which loosens the fail-closed refusal of mismatches.
  - Rejected: keep the unscoped fallback for conditional includes. That is the less informative reading the owner excluded.
- **M3, narrowed claim:** the view claims checkout-byte equivalence for the paths it serves and does not claim physical representability. Refusing long paths would need a location- and configuration-dependent path-length rule, which is the emulation subsystem the owner excluded.

Consumers of the committed view (checked by call-site search): `knowledge_sources.build_knowledge_snapshot` (accepts the view as its source) and `workspace_knowledge._snapshot_for`. Both build snapshots from bytes. Neither compares a successful checkout, and a commit whose checkout fails has no temporary-route digest to disagree with.

## 6. Consequences

- Repositories with a worktree-scoped conversion key, or a conditional include that sets, nests or conditions a conversion key, now use the temporary checkout on the workspace path. That is exact and slower.
- A build from such a configuration with an active checkout is refused where the witness previously answered `canonical`; use `--temporary-checkout`.
- Every committed-view open now runs one extra Git process to list `includeIf` entries, and one more per visible include target. The owner's checkout has no `includeIf` entries, so its default path is unchanged in behaviour.
- `_conversion_config` now raises `CommittedConfigurationUnsupported` (a subclass of `CommittedSourceUnsupported`). Existing callers that catch the base class keep their behaviour.

## 7. Residual limits

- Probes ran on Git 2.51.0 only. The Git-before-2.26 fallback was exercised by forcing the scoped read to fail, not by an old Git binary.
- Target inspection is conservative: any `include.path` or nested `includeIf` inside a target, and any non-file origin, is refused. It does not evaluate conditions; it refuses on the possibility of a difference.
- `hasconfig:` conditions and `gitdir/i:` (case-insensitive) were not probed.
- The M3 divergence is recorded, not repaired, by design: the claim is narrowed. A consumer that needs a materialized checkout must take the checkout path.
