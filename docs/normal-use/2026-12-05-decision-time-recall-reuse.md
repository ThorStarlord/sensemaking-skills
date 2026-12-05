# Decision-time recall reuse repair — 2026-12-05

**Scope:** epic [#1285](https://github.com/ThorStarlord/sensemaking-skills/issues/1285), P8 autonomous product realization. Base `origin/main` `3586ba1e`. Source change in `src/sensemaking_skills/workspace_knowledge.py`; evidence from bounded CLI probes in the owner's Windows desktop-app environment. Local unit and synthetic tests NOT_RUN per [CLAUDE.md](../../CLAUDE.md#local-verification-scope).

## Decision note

**Serves:** R4 semantic continuity (decision-time reach of reviewed knowledge) and R7 operational coherence, per the [realization model](../sensemaking-product-realization-model.md) and [roadmap](../sensemaking-product-realization-roadmap.md).

**Observed gap.** After the first build, the default `semantic workspace-query` refused its own per-user cache on every later call:

```text
Error: refusing linked index path (symlink or junction): ...\sensemaking-skills\index\5132fe7917773ebd\3586ba1e69a9b99ee6004e502519102a5def9684.sqlite
```

The default product-outline operation failed the same way. The handoff prompt directs returning agents to this query for decision-time recall, so the default path was blocked in this environment.

**Diagnosis (probe, not inference from the message alone).** The cached file is not a symlink or junction: `os.lstat` reports no reparse tag and no reparse attribute, and `os.path.isjunction` is false. Its `resolve()` result, however, is a different final path under a package-redirected profile (`...\Packages\Claude_...\LocalCache\...`). The check compared `resolve()` with the constructed path, so an ordinary file failed it.

**Alternatives considered.**

- Keep the refusal and require `--index-dir` on every call: a workaround, but the default recall path stays blocked.
- Accept all links to avoid the false positive: rejected, because it weakens a symlink and junction safety check.
- Move the default cache location: changes external state and does not fix the check.
- Narrow the check to link attributes (**selected**): removes the false positive and keeps refusal of symlinks, junctions and other reparse points at the cache entries.

## Change

`_is_linked_path` tests each cache entry's own link state: `is_symlink()`, or the Windows `FILE_ATTRIBUTE_REPARSE_POINT` bit from `lstat`. A missing entry is not linked. `_cache_paths` and `_check_refresh_destination` use it. Base-directory handling, containment, sidecar checks and the refusal message are unchanged. No CLI, schema or artifact contract changes.

## Observed verification

| Probe | Before | After |
| --- | --- | --- |
| Default `search` for "realization", second call | exit 1, linked-path refusal | exit 0, claims returned |
| Default `product-outline` | exit 1, linked-path refusal | exit 0, 50 claims |
| Real NTFS junction replacing the cache clone directory, passed via `--index-dir` | not separately probed | exit 1, linked-path refusal (still refused) |
| File-level symbolic link for the database | not probed | NOT_RUN: symlink creation needs elevated privilege here; the `is_symlink` branch is unchanged |
| Default `--refresh` | NOT_RUN before the change; the same comparison in `_check_refresh_destination` would refuse it (code inspection) | link check passes; publish fails with WinError 17 (`os.replace` across redirected storage); default cache left intact (search still exit 0) |
| `--refresh` into a separate scratch `--index-dir` | not tested | exit 0 |

The refresh row is a remaining limitation, not a closed defect. Replacing an existing redirected cache file fails at the publish step in this environment. This change does not address that. The workaround is an explicit `--index-dir` outside the redirected profile.

Unit and synthetic tests: NOT_RUN per the construction policy. Source/diff inspection found no existing test that expects the old refusal behavior. Hosted CI is the test authority for this change.

## Second observed gap (not fixed here)

Decision-time recall for the realization target fails. `semantic workspace-query --operation search --query-text "coherent product realization"` returned five reviewed claims, none about the 2026-12-05 realization model or roadmap (top hits concerned base review projections, possibility families and goal-family bridges). The target lives in unreviewed prose documents and STATUS. Milestone A deliberately declined knowledge admission, so admitting the target as reviewed knowledge is a separate decision with its own proposal and review path. It is the next R4 responsibility, not part of this repair.

## R1–R7 before and after

| Criterion | Before | After this repair |
| --- | --- | --- |
| R1 accessible repertoire | Source delivery witnessed at #1286; host load NOT_ASSESSED | Unchanged |
| R2 understanding and prospective judgment | Unchanged | Unchanged |
| R3 integrated accomplishment | Unchanged | Unchanged |
| R4 semantic continuity | Default reuse of reviewed recall refused in this environment; realization target not recalled | Default reuse works again here (observed); realization target still not recalled |
| R5 sustained strategic realization | Unchanged | Unchanged |
| R6 learning continuity | Unchanged | Unchanged |
| R7 operational coherence | Default recall path failed on a false positive | Fixed for default reuse; refresh of redirected default cache remains open |

## Ceilings

- Observed in one Windows desktop-app environment with package-redirected local data. Other machines and platforms were not probed.
- This shows that the default recall path works again here. It does not show decision influence, retrieval quality or any cognitive benefit.
- Hosted CI and source review are the verification sources; no local unit test or synthetic evidence was run.

## Next responsibility

Decide whether the realization target should become reviewed knowledge under the existing proposal and review path, using the recall miss above as the decision-changing evidence. Separately, handle `--refresh` of a redirected default cache only if a real refresh becomes necessary.
