# Realization consolidation (G5) - 2026-12-05

**Scope:** epic [#1285](https://github.com/ThorStarlord/sensemaking-skills/issues/1285), G5 consolidation and completion ([roadmap](../sensemaking-product-realization-roadmap.md) section 2). Base `origin/main` `66a92800`. Construction completeness (C), practical realization (U) and independent qualification (Q) are kept separate throughout. Local unit and synthetic tests NOT_RUN per [CLAUDE.md](../../CLAUDE.md#local-verification-scope); hosted CI is the test authority.

**Preserved obligations.** The November 15 implementation-first amendment on [#860](https://github.com/ThorStarlord/sensemaking-skills/issues/860) (construction track closed; qualification track open in #872, #873 and #874) and the November 16 Q-2 disposition of [#872](https://github.com/ThorStarlord/sensemaking-skills/issues/872) stand unchanged. Their original qualification requirements are not weakened, and none of them is treated as satisfied here. None of them is a construction blocker either.

## 1. Reconstruction since PR #1286

| PR | Merge | What changed | Evidence class |
| --- | --- | --- | --- |
| [#1287](https://github.com/ThorStarlord/sensemaking-skills/pull/1287) | `3586ba1e` | Reconciled the receiving handoff and remaining outcomes. Hosted receiving run [47504279301](https://github.com/ThorStarlord/sensemaking-skills/actions/runs/47504279301) passed on the #1286 source: seven byte-exact selected documents (104,555 bytes), SHA-256 matches, canonical receipt VALID / AVAILABLE. | Mechanical delivery and re-entry (U for R1 source delivery). Not native host load. |
| [#1288](https://github.com/ThorStarlord/sensemaking-skills/pull/1288) | `e9e558a9` | Narrowed the linked-path check on the per-user index cache so an ordinary file under package-redirected storage is no longer refused. Symlinks and junctions still are. Default `search` and `product-outline` run again in the owner's environment. | Engineering outcome (R4, R7), observed in one environment. |
| [#1289](https://github.com/ThorStarlord/sensemaking-skills/pull/1289) | `db24c6cf` | Admitted the realization target as reviewed knowledge: 24 claims and 52 relations added to `product.json`, insertion-only. Before admission, search for the target returned five unrelated claims; afterwards the top eight included the target goal, the target decision and the non-goal. Clean-commit build `SEMANTIC_KNOWLEDGE_INDEXED`, 556 claims. | Decision-time recall reach (R4, U, same agent). |
| [#1290](https://github.com/ThorStarlord/sensemaking-skills/pull/1290) | `de89ed91` | Product-outline shows goal-to-goal edges first and a bounded `assessed_standing` list per goal, with totals and an explicit NOT ASSESSED state. | Engineering outcome (R5, R4). |
| [#1291](https://github.com/ThorStarlord/sensemaking-skills/pull/1291) | `61f9724d` | Committed-source view refuses worktree-scoped and included conversion configuration rather than excluding it. | Engineering outcome (R7). |
| [#1292](https://github.com/ThorStarlord/sensemaking-skills/pull/1292) | `6de5cf19` | Adds the equivalence matrix to the adversarial-review instruments. | Method instrument; benefit not established. |
| [#1293](https://github.com/ThorStarlord/sensemaking-skills/pull/1293) | `9fd1363d` | Retains `lesson:worktree-config-copied-on-add`. | Learning retention (R6). |
| [#1294](https://github.com/ThorStarlord/sensemaking-skills/pull/1294) | `9bb8368f` | Records one before/after pair of fresh adversarial reviews: the instrument did not measurably change the outcome. | Observation (R2), claim ceiling one pair. |
| [#1295](https://github.com/ThorStarlord/sensemaking-skills/pull/1295) | `5d5d22ea` | STATUS records the conversion-scope repair and open residuals. | Projection. |
| [#1296](https://github.com/ThorStarlord/sensemaking-skills/pull/1296) | `258fec52` | Representation witness returns `unsupported` for conditional and worktree-scoped conversion configuration rather than falling back to a canonical verdict; the fast path falls through to the checkout. Probes S1-S6 and F1-F3 in scratch repositories. | Engineering outcome (R7), probe-verified on Git 2.51.0 only. |
| [#1297](https://github.com/ThorStarlord/sensemaking-skills/pull/1297) | `66a92800` | Corrects `docs/HARDENING_STATUS.md` fog-registry claims; adds the P8 evidence-boundary record. | Documentation correction (R7); selection-time lesson application (R6, same agent). |

**Recall and lesson application in #1288-#1297, classified.**

- *Semantic recall.* Before admission, decision-time recall did not reach the realization target (#1288 and #1289 records). After admission and projection, the same query reaches it at the pinned commit (observed). That is recall, not a consequential decision made from it. The ACT section of the #1289 record is the nearest case: the orientation view changed how the remaining difference was reconstructed. It is a same-agent practical use.
- *Consequential lesson application.* `lesson:worktree-config-copied-on-add` informed the #1296 repair: the repair does not rely on the version-specific copy and targets the structural evaluation context. `lesson:separate-construction-from-learning-qualification-gates` informed the #1297 selection. Both are same-agent. Neither was an independent reuse.
- *Recall corrected by source.* A recalled memory on fog-type drift was overturned by source checking (#1297). That is verification, not lesson application.
- *Not counted.* Successful hosted CI on merge commits is operational evidence only. It is not evidence of cognitive accomplishment.

## 2. Per-criterion assessment

For each criterion: essential construction obligations (C), implemented and operational capabilities (C-impl), actual practical accomplishments (U), remaining essential deficiencies (D), independent qualification obligations (Q), and future evolutionary opportunities (E). Same-agent accomplishments are counted as practical evidence, labelled as such.

### R1 Accessible repertoire

- **C:** the intended entry and its resources can be delivered, identified and safely updated, with explicit source fallback.
- **C-impl:** distribution and install tooling exists (`setup-skills`, `scripts/probe_skill_distribution.py`, install records). Explicit source delivery was exercised in the hosted receiving run.
- **U:** #1287 receiving run (source delivery and receipt, Section 1). Native host load not assessed.
- **D (essential, practical, host-level):** the user-level installed copy at `~/.claude/skills/using-sensemaking` is content-drifted from `origin/main`. A read-only probe run against this host reports `content_drift`: the installed `SKILL.md` is 813 lines against 142 on `origin/main`, the installed copy has 25 references against 46 on `origin/main`, and the reference `coherent-product-realization-v1.md` is absent from it. On this host, the portable realization method added in #1286 is therefore not reachable through the installed route. Correcting it requires host installation, which this epic's delegated authority excludes. See Section 4.
- **Q:** native host load and appropriation by a receiving agent. Not assessed.
- **E:** deciding between install-record digests and simpler mechanisms (previously declined as Q-1, to be reopened only on operator-friction evidence).

### R2 Understanding and prospective judgment

- **C:** source-grounded model, distinct possible futures and scoped selection. Present in the guidance and in the comparison, possibility and prospective operations.
- **C-impl:** present (historical construction).
- **U:** this consolidation chose among candidate responsibilities against source and reviewed evidence, with alternatives recorded (P8 record, Section 1). The #1294 before/after pair of adversarial reviews is one observed judgment comparison, with no measured effect.
- **D:** decision-time coverage under relevant variation is not assessed. On the installed host, the prospective references are missing (R1).
- **Q:** judgment quality is not established. No comparison exists.
- **E:** broader domain-depth judgment (Horizon II).

### R3 Integrated intellectual accomplishment

- **C:** domain knowledge and complementary methods develop one common object. Present: the ontology-to-target-to-method-to-roadmap construction in #1286, the admitted target (#1289), and the standing projection (#1290).
- **C-impl:** present.
- **U:** a substantive software result with actual productive interaction: #1296 changed code after adversarial review found two mismatch classes (M1, M2), and the retained lesson shaped the repair. Same-agent, with reviewers whose independence was not isolated from ambient configuration (`lesson:subagent-inherits-ambient-context`). The result counts as practical evidence, and its independence is limited accordingly.
- **D:** fresh use on the next beneficiary product change is open. This is not a deficiency of the construction, and it is not claimed.
- **Q:** independent integrated use. Not established.
- **E:** further method integration.

### R4 Semantic continuity

- **C:** recall, source and currentness checks, coverage and review are available. Present.
- **C-impl:** present. Default recall works again after #1288. The realization target is admitted (#1289). Product-outline shows the standing per goal (#1290).
- **U:** observed at committed revision `66a92800` for the outline (`observation:default-recall-reuse-restored-20261205`, `observation:realization-target-recall-miss-20261205`). Same-agent.
- **D:** decision-time reach in a later consequential choice by a fresh context is not established. The fresh-context run in Section 4 is the next evidence for it. Refresh of the redirected default cache (WinError 17) is a limitation, not on the critical path: the default path builds a new per-commit cache for a new commit (observed in the #1289 consumer run at `3ff4db5d` without `--refresh`), and `--index-dir` remains the workaround.
- **Q:** independent encounter before decision, under #872 and #874 (unchanged).
- **E:** lexical ranking limits ("realization" matches possibility dimensions), outline envelope caps (46 claims omitted in the #1289 run), and semantic rather than lexical search.

### R5 Sustained strategic realization

- **C:** target-oriented synthesis and existing continuation tools. Present: roadmap, epic, STATUS, product-outline standing, and the reviewed target.
- **C-impl:** present.
- **U:** a real successive sequence of warranted responsibilities advanced the mandate: #1288 (recall), then #1289 (admission), then #1290 (standing), then the source-integrity repair (#1291, #1296), then this consolidation. The #1289 record states that the standing view changed the reconstruction of the remaining difference. Same-agent.
- **D:** the roadmap's section 6 and STATUS's first paragraph were stale before this pass (they said B1-B4 were active without the #1288-#1297 results). Corrected in this PR. No terminal completion is claimed.
- **Q:** a genuinely returning engagement. The fresh-context run is the first attempt.
- **E:** a broader scoped roadmap beyond the bounded target.

### R6 Learning continuity

- **C:** conditional experience can be retained and recalled with applicability and counterevidence; method adaptation is expressible. Present: scoped lessons with `claim_ceiling` and `revisit_when`, and the method-adaptation check lesson.
- **C-impl:** present.
- **U:** same-agent application in #1296 and #1297 (Section 1). Recorded as `observation:selection-time-lesson-application-p8-20261205` (partially evidences R6).
- **D:** a consequential lesson informing or being rejected in later work by a different agent. Not established. Under the fresh-context run, a lesson encountered before choice would be practical evidence; under #872 it would not be independent qualification.
- **Q:** #872 and #874 unchanged. The harness-admissibility prerequisite (#863, calibration C1 `NOT_ADMISSIBLE`) is unresolved, and ambient-configuration inheritance is recorded in `lesson:subagent-inherits-ambient-context`.
- **E:** method adaptation across domains.

### R7 Operational coherence

- **C:** guidance, packaging, validation and authority support the experience. Present: validators, the vocabulary mirror test, distribution tooling, and the authority boundaries.
- **C-impl:** present. On the merge commits `258fec52` (#1296) and `66a92800` (#1297), the hosted workflows Product Validation and Release Candidate Distribution both concluded success (`gh run list`, checked in this pass). Hosted success is operational evidence, not cognitive accomplishment.
- **U:** known defects addressed: #1288 (default recall refusal), #1291 and #1296 (conditional and worktree conversion), #1297 (false fog-registry claim). Corrected in this PR: `docs/semantic-control-map.md` SA10 (resolved), and the stale STATUS and roadmap entries.
- **D:** host copy drift (R1), which means distribution coherence on this host is not established. Other open items are not essential: `--refresh` on redirected storage (WinError 17, off the critical path), and the long-path divergence, which is a narrowed claim rather than a defect because the committed view makes no physical-representability claim.
- **Q:** release qualification. RC5 remains open. No release is claimed.
- **E:** further packaging and distribution hardening.

## 3. Construction completeness

**Question:** does any essential source-level or functional product gap still prevent the intended integrated experience?

**Finding.** No essential source-level gap was found in the repository-side chain, which runs: single entrypoint, recall of decision-relevant knowledge, orientation on the realization state, consequential choice, action and reconciliation, retained learning. Each link has source, tests in CI, or an observed run:

- recall: default path repaired (#1288) and target admitted (#1289);
- orientation: product-outline with standing (#1290);
- source identity and representation: refusal rather than fallback for conditional and worktree configuration (#1291, #1296);
- delivery: explicit source fallback and the hosted receiving run (#1287);
- authority and vocabulary: validators, the packaged-mirror test, and the HARDENING correction (#1297).

The one essential deficiency found is on the host, not in the source: the installed copy is content-drifted (R1). It needs host installation, which is outside the delegated authority of this epic (roadmap section 3: "no host installation"), so it is recorded as a practical responsibility requiring owner authorization rather than constructed here.

**Disposition.** Bounded construction completeness is established for the repository-side integrated experience at `66a92800`. It is recorded separately from practical realization and independent qualification. The #860 construction track was already recorded as closed by its 2026-11-15 amendment; this consolidation does not reopen it.

## 4. Independent qualification and later use

**Preserved, not satisfied:**

- #872 (original requirements of #861 and #862): a genuinely independent later host agent encounters a methodological lesson before a consequential method choice; source-checks it; considers counterevidence; uses, adapts or rejects it; returned evidence bears on applicability; a separate later agent reuses a retained lesson. Current disposition: OPEN, partially evidenced by limited non-comparative episodes (D1/D2).
- #873 (#863): admissible harness for independence and isolation. Calibration C1 recorded `NOT_ADMISSIBLE`.
- #874 (#864): comparison, blocked on the instrument gate.
- #552 (S5 independent-session pilot) and #554 (RSB-6): not modified.

**Later-use preparation and admissibility** (verified before any result is treated as evidence):

| Requirement | Status |
| --- | --- |
| Independence from the originating episode's history | Met by design: the run is a fresh session that receives no lesson identity, no prior verdict and no finding. |
| Independence from harness configuration | **Not met.** The fresh session inherits CLAUDE.md, the user's memory index and installed skills (`lesson:subagent-inherits-ambient-context`). Its record must say so. |
| Source identity | Pinned: a fresh worktree from `origin/main` at `66a92800` or later, with the exact SHA recorded by the run. |
| Tool access | Full tools, including shell and the repository CLI. The calibrated read-only configuration is not used. |
| Observability | The run's session transcript, its commands and its record in `docs/normal-use/2026-12-05-receiving-route-decision.md`. |
| Authentic responsibility | Real: which delivery route an agent on this host should use for the current repertoire. Selected because it is the open R1 deficiency; no artificial task. |
| Not an experiment | No matched comparison is launched. |

**Result:** the fresh-context run is recorded as **practical evidence, not independent qualification**, because the harness-configuration requirement is not met. Its result is ingested in Section 7.

**Brief hygiene:** an earlier proposed brief (task `task_291618e2`) named target lesson identities and the desired framing. It was withdrawn before any run and replaced with a brief that names only the responsibility, the boundaries and the deliverable.

## 5. Final disposition

| Standing | Disposition |
| --- | --- |
| Milestone A (developmental synthesis) | Integrated (#1286) and verified at the source and receiving levels. Complete as construction; practical scope is what Section 2 records. |
| Bounded construction completeness (repository side) | **Established** at `66a92800`, with the one host-level deficiency below recorded separately. |
| B1 usable integrated repertoire | Partially established. The refreshed entrypoint was received and used once on this host (R1 practical), but R2 and R3 practical evidence is incomplete (section 10). Sustained use, cross-host receipt and independent evidence are not claimed. Open. |
| B2 realized product vertical | Partially established: the product changes #1288, #1289, #1290, #1291 and #1296 were derived from target differences in R4, R5 and R7. Draft PR #1302 (the `--refresh` publish change) is not merged, and a test on this host shows that it does not fix the observed failure (section 10), so it does not count as realized. The R2 and R3 practical changes are not yet realized. Open. |
| B3 sustained development and intellectual return | Open. Two fresh-context runs (sections 7 and 9) are returns, not independent and not sustained. |
| B4 bounded coherent realization | Not reached. Blocked on the R1 host deficiency and on independent evidence for R2-R6 under the preserved qualification track. |
| Independent learning qualification | **Not established.** #872, #873 and #874 remain open with their original requirements. |
| Release qualification | **Not claimed.** RC5 remains open. |
| Remaining evolutionary opportunities | Semantic (non-lexical) search and ranking; outline envelope limits; `--refresh` on redirected storage; broader domain depth and collective development (Horizon II). |

**Owner decisions (2026-12-05):** (1) draft PR #1299 is closed as superseded, on the owner's authority (section 10). (2) Draft PR #1302 does not fix the observed failure on this host (section 10); the open question is whether to close it or replace it.

## 6. Remaining obligations, visible

- R1 host route refresh: executed and verified 2026-12-05 (section 8). Practical receipt by a fresh session: shown once (section 9).
- Fresh-context receiving-route run: ingested in Section 7. Its record is on branch `claude/awesome-blackwell-a1bc66` (draft PR #1299), not merged into `main`.
- #872, #873, #874, #552, #554: independent qualification, unchanged.
- RC5 release qualification.
- Draft PR #1302: `--refresh` publish change; does not fix the observed failure on this host (section 10). Owner decision: close or replace.
- Evolutionary items listed in Section 5.

## 7. Ingested result: fresh-context receiving-route run (2026-12-05)

**Run.** A fresh session started from `origin/main` `66a92800` to decide which Sensemaking repertoire an agent on this host receives and which delivery route to use. Its record is on branch `claude/awesome-blackwell-a1bc66` as draft PR [#1299](https://github.com/ThorStarlord/sensemaking-skills/pull/1299). That branch is **not merged** into `main`, and this ingestion does not merge it. Its evidence bundle is `docs/normal-use/2026-12-05-receiving-route-decision-evidence/` on that branch.

**Classification.** Practical evidence, **not independent qualification**. The run had no history from the originating episode, but it inherited the harness configuration (CLAUDE.md, the user's memory index, SessionStart context and the installed Skill set). Its record says so.

**Loaded entrypoint identity (checked in this ingestion).**

- The public `using-sensemaking` entrypoint loaded the installed copy `~/.claude/skills/using-sensemaking/SKILL.md`: 813 lines, SHA-256 `4fc3c63e40c32ab63d5bd7a0ae2b5cf32cae095a8c471e6eb4744c2e3ce897ce`.
- That digest equals the copy at commit `3a6d54bf`, which is an ancestor of `origin/main`.
- `origin/main`'s core is 142 lines, SHA-256 `a9d812b49b8309aef0a44a1db1739445ef70a549512928bc3872e68ee451fd1b`.
- A read-only probe re-run in this ingestion reports 64 skills checked, 45 synchronized, 7 with content drift and 12 missing.
- The run did not hash the text the host injected into its session. Identity rests on the file hash, the ancestry and landmark comparison.

**Route.** The run recommends a non-forced `setup-skills --target claude --scope user --update` refresh, full profile. Its dry-runs report zero refusals. It rejects `--force` (no changed or unrecorded copy exists), `--sync` (writes copies without updating the install record), plain runs without `--update` (they keep the stale copies), and leaving things as they are. An explicit source fallback is an interim only: the Skill tool keeps loading the stale copy, and the documented fallback is triggered by absence, not by staleness.

**Not performed.** No refresh was written by the run, and none was written in this ingestion. Host installation needs owner authorization. The run did not establish the refreshed state; a post-refresh fresh-session check is required before a host identity can be claimed.

**Effect on standing.**

- R1 essential practical deficiency: **still open** at ingestion; superseded by section 8, which records the host refresh.
- B1: unchanged, partially established.
- Section 2 (R1) and Section 5 are otherwise unchanged. The run adds practical evidence for the R1 route decision and does not raise any criterion to a higher standing.

**Claim ceiling.** One session, one host, one episode. The stale references' behavioural effect was not tested: the run cites `lesson:installed-skill-currency-includes-references` as a source claim, not as a re-tested result. Other sessions, hosts and surfaces were not observed.

## 8. Host refresh and post-refresh verification (2026-12-05)

**Authorization and route.** The owner authorized a non-forced refresh of the installed user-level Sensemaking Skills from the verified committed source `origin/main` `49dd30a2` (merge of PR #1300). It ran `setup-skills --target claude --scope user --update` with the full profile from a clean detached worktree. No `--force` and no `--sync` was used, and no other Skill, host configuration or repository was written. The dry-run at the same revision reported zero refusals, changed copies and unrecorded copies. The update reported none.

**Before (read-only probe, `--no-write`).** 64 skills checked; 45 synchronized; 7 with content drift; 12 missing. The install record held 52 entries: 33 recorded at `45cae4d8` and 19 at `3a6d54bf`.

**Update.** 45 copies that already matched were re-stamped (`verified`) at `49dd30a2`. 12 missing copies were installed: adversarial-review, architecture-synthesis, convergent-evaluation, depth-exploration, divergent-exploration, failure-mode-review, generative-understanding, implementation-planning, possibility-consolidation, priority-framing, reflective-learning and situational-diagnosis. 7 drifted copies were replaced: using-sensemaking, repository-semantic-steward, strategic-repository-analysis, strategic-sensemaking-loop, workflow-planner, discovery and opportunity-tree.

**After (read-only probe, `--no-write`).** 64 checked; 64 synchronized; 0 content drift; 0 missing. The install record holds 64 entries, all at `source_commit` `49dd30a2`. Remaining refusals: none.

**Entrypoint and references.** The installed `using-sensemaking/SKILL.md` has SHA-256 `a9d812b49b8309aef0a44a1db1739445ef70a549512928bc3872e68ee451fd1b`, the same as `skills/using-sensemaking/SKILL.md` at `49dd30a2`. The installed tree of 48 files is identical to the committed tree (`diff -rq`). This replaces the `4fc3c63e...` copy that section 7 recorded as loaded.

**What this shows and does not show.** It establishes that the host's installed files and install record match the committed source at `49dd30a2`. It does not show that a running session loads the refreshed copy, and it does not show productive use. The installer notes that the harness may need a reload before discovery picks up the new files. Native loading and use are the next evidence, from a fresh session (section 6).

**Draft PR #1299 disposition: reviewed, not integrated.** (1) Its decision was taken at `66a92800`, and its disposition ("refresh warranted, not performed") is now superseded by the refresh above. (2) Its evidence bundle is pre-refresh dry-run and probe output. (3) Its substantive observations are already ingested in section 7. (4) Privacy: its home paths are redacted to `~`, but several evidence files also record machine-local checkout paths. A wholesale merge would commit those without incremental need. Its branch stays unmerged. Closing it as superseded is the owner's decision.

**Reassessment after this step.** R1: the installed host copy now matches the committed source; practical receipt by a fresh session is pending. B1: still partial until a fresh session shows the refreshed entrypoint loaded and used on real work. B2, B3 and B4: unchanged. Independent qualification (#872, #873, #874) and release qualification (RC5): unchanged and not claimed. The #860 amendment and the #872 Q-2 disposition are preserved.

## 9. Ingested result: fresh session on the refreshed entrypoint (2026-12-05)

**Run.** A genuinely fresh session (`fresh-entrypoint-run`) started from `origin/main` `49dd30a2` in its own worktree. Its brief named the repository, the consolidation record sections to read, and the boundaries. It named no finding. The session reports that it invoked the public `using-sensemaking` entrypoint through the Skill tool. This ingestion did not re-check that call in the transcript; it verified the file identity below.

**Loaded entrypoint identity.** The session reports that the loaded `~/.claude/skills/using-sensemaking/SKILL.md` is 142 lines, 18935 bytes, SHA-256 `a9d812b4...51fd1b`, byte-identical to `skills/using-sensemaking/SKILL.md` at `origin/main` `49dd30a2`, and that its reference directory has 46 entries. This ingestion independently confirms the same hash for the installed copy after the refresh in section 8. The identity recorded in section 7 (`4fc3c63e...`) was the pre-refresh copy and is superseded.

**Use.** The session selected the `--refresh` cache publication failure on redirected storage (WinError 17), which section 5 lists as the remaining bounded software defect. It delivered one change, in `src/sensemaking_skills/workspace_knowledge.py`, as draft PR [#1302](https://github.com/ThorStarlord/sensemaking-skills/pull/1302) (`claude/fresh-entrypoint-20261205`, head `f830ca1e`). On a cross-device rename failure only, the verified staged bytes are copied beside the cache file, compared byte-for-byte, verified through the existing read scope and then renamed over the old name. Every other failure keeps the original refusal. The session's receipt is `.sensemaking/receipts/2026-12-05-refresh-cross-device-publish.session.yaml`.

**Verification, as checked in this ingestion.**
- `ruff check --select E4,E7,E9,F`: one F401 (`verified_tracked_sources`) on both `origin/main` and the PR head. The change adds no finding.
- The session reports compile and import smoke PASS. Unit and synthetic tests: NOT_RUN per the construction policy in CLAUDE.md. At check time, hosted CI showed 8 checks SUCCESS and one not yet reported.
- The root cause on the owner's redirected profile is a hypothesis (the receipt's F-3). Nothing here shows that `--refresh` now succeeds there. Running `--refresh` on that storage is the next evidence step. PR #1302 is a draft and is not merged.

**Classification.** Practical evidence, **not independent qualification**. The run inherited the harness configuration (CLAUDE.md, the user's memory index, SessionStart context and the installed Skill set). One session on one host does not establish cross-host receipt or independence.

**Reassessment after this ingestion (superseded by section 10).**
- R1 (accessible repertoire): the host copy matches the committed source (section 8), and a fresh session received and used it once. Established for this host for one run. Cross-host and sustained receipt are not shown.
- R2 and R3: one bounded software responsibility with a decision note was selected and delivered. Its practical effect is not yet verified, so the evidence is partial.
- B1 (usable integrated repertoire): practically established once on this host. Sustained use and independent evidence are not claimed.
- B2 (realized product vertical): not advanced by a draft change. It stays open until a change is merged and verified in use.
- B3 (sustained development and intellectual return): open. Two practical returns (sections 7 and 9), neither independent nor sustained.
- B4: not reached.
- Independent qualification (#872, #873, #874) and release qualification (RC5): unchanged and not claimed. The #860 amendment and the #872 Q-2 disposition are preserved.

**Reviewed knowledge.** No reviewed-knowledge edit is made here. A single hypothesis-driven change does not yet warrant a retained lesson.

## 10. Reconciliation: fresh run, PR #1302 test and reassessment (2026-12-05)

**Correction.** Section 9 and the STATUS paragraph called B1 "practically established once on this host". That overstated R2 and R3, which section 9 itself listed as partial. This section supersedes that standing.

**Closed PR #1299.** Closed as superseded on the owner's authority, with a comment that preserves its findings and evidence. Its branch `claude/awesome-blackwell-a1bc66` is preserved.

**Hosted verification of PR #1301.** The merge commit `e4f9b5ef` shows SUCCESS for Product Validation (repository and Skill contracts, full test suite, installed core wheel, filesystem security on Linux and Windows, and campaign product on Python 3.11 and 3.12) and for Release Candidate Distribution. The merge was made before these checks reported; they now report success.

**Loaded identity of the fresh run.** The fresh session's transcript contains the harness line `Launching skill: using-sensemaking`, so the public entrypoint was launched through the Skill tool. The session reports the loaded copy as 142 lines, 18935 bytes, SHA-256 `a9d812b4...51fd1b`, identical to `skills/using-sensemaking/SKILL.md` at `origin/main` `49dd30a2`. The installed copy has the same hash after the refresh (section 8).

**Intellectual activity of the fresh run.** The session chose the `--refresh` publish defect from the record, compared it with the other open items, and stated four findings. Two were observed: the loaded identity and a pre-existing lint finding. One was labelled a hypothesis: that the WinError 17 failure comes from a rename across a device boundary between the staging directory and the cache. Its change rested on that hypothesis, and its receipt left verification open.

**Retained product outcome.** Draft PR #1302 changes `src/sensemaking_skills/workspace_knowledge.py`. On a cross-device rename failure, it copies the verified staged file beside the cache file and renames it into place. It is not merged.

**Test of PR #1302 on this host.** This reconciliation ran `semantic workspace-query --operation search --query-text "setup-skills" --refresh --json` against the default cache, once on `origin/main` `3b905f33` and once on the PR head `f830ca1e`.
- `origin/main`: exit 1, `[WinError 17]` on the final rename into the cache directory.
- PR #1302: exit 1, `[WinError 17]` on the same final rename. The sibling file the change creates was produced, and its rename into the final name failed. The fallback ran and did not succeed.
- A probe then renamed a freshly created, unrelated file within one directory. The rename failed with `[WinError 17]` in `%LOCALAPPDATA%`, in `%LOCALAPPDATA%\sensemaking-skills`, and in the repository's index directory. The same probe succeeded under `%TEMP%`. The probe left no file behind.
- Neither failing run left a partial cache file: the cache listing afterwards has no entry for either commit.

**Conclusion.** The failure is not a cross-device problem between staging and cache. Renames fail inside the cache's directory tree on this host, so copying beside the cache cannot succeed here. PR #1302 does not fix the observed failure and should not be merged as a fix on this evidence. Its decision note's "verified" claim is not supported by the failing command. The refusal text "close other cache users and retry" is also misleading for this case. Section 5 keeps `--refresh` on redirected storage as a limitation; that classification stands.

**Reassessment against the realization model (2026-12-05).**
- **R1 (accessible repertoire).** C: established (installer refresh with zero refusals; read-only probe at 64 synchronized, 0 drift, 0 missing; installed tree identical to the committed tree). U: established for this host, once. The public entrypoint was launched through the Skill tool, its loaded identity matches origin/main, and the run used it on a software object. Cross-host and sustained receipt are not claimed.
- **R2 (understanding and prospective judgment).** C: established (controller and specialist guidance). U: partial. The selection was grounded in the record and compared with the other open items. The causal judgment was not tested before a change was written, and the test refuted it.
- **R3 (integrated intellectual accomplishment).** C: established. U: not yet. The one software result does not work where it was meant to.
- **R4 (semantic continuity).** C: established (recall, currentness and review exist). U: partial. The run reached and used the realization record. No retained knowledge has yet reached a later decision beyond that.
- **R5 (sustained strategic realization).** C: established. U: partial. One mandate advanced through several responsibilities and returns (refresh, verification, fresh run, ingestion, reconciliation). The remaining difference to B2 through B4 is unchanged.
- **R6 (learning continuity).** C: established in principle (claim ceilings and reviewed lessons). U: not established. No lesson from this episode has yet informed a later consequential decision. "Test a causal hypothesis cheaply before writing a fix" is a candidate lesson. It is not retained, and no reviewed-knowledge edit was made.
- **R7 (operational coherence).** C: established for the installed repertoire (refresh, validators, packaging). U: partial. The host copy drift is resolved. The `--refresh` limitation on this host is now diagnosed, and its refusal text is misleading.
- **B1 (usable integrated repertoire).** Partially established. The method was reached and used once, but R2 and R3 practical evidence is incomplete.
- **B2 (realized product vertical).** Open. No product change is realized: PR #1302 does not work here, and no other change is merged for this vertical.
- **B3 (sustained development and intellectual return).** Open. The returns (sections 7, 9 and 10) are practical, not independent, and do not yet show sustained development or retained learning.
- **B4 (bounded coherent realization).** Not reached.
- **Independent qualification (#872, #873, #874) and RC5.** Unchanged and not claimed. The #860 amendment and the #872 Q-2 disposition are preserved. No comparative study is required for bounded practical realization.

**Epic closeout.** Not warranted. R2, R3 and R6 are not established, and B2 through B4 are open. Closing the epic now would claim more than the evidence supports, so the epic stays open.

**Remaining warranted responsibilities.**
1. Owner decision on draft PR #1302: close it, or replace it with a change that starts from the rename probe above. Such a change would either fail early with accurate guidance, or document `--index-dir` as the route on hosts where the default cache directory cannot rename.
2. The next essential practical responsibility for R2, R3 and B2: a consequential, verified software result in a real product vertical, selected from the remaining gaps, with causal claims tested before implementation. It is larger than a record update and belongs in its own session.
3. R6: retain the verification lesson only when a later consequential decision uses it.

**Claim ceiling.** One host and one fresh session. The rename diagnosis describes this host. It is not a general claim about Windows or about redirected storage elsewhere. Nothing here establishes independent qualification.

## 11. Continuation: refusal correction, R2/R3 vertical and reassessment (2026-12-05)

**Owner authorization (epic #1285).** Draft PR #1302 is closed without merging; its branch `claude/fresh-entrypoint-20261205` and receipt are preserved. The closure comment states that the observed same-directory rename failure invalidates the proposed repair on the intended host. A wording error in that comment was corrected in place. The stale proposed session card `task_8da67f3d` is withdrawn, since its vertical was run here.

**Refusal correction ([PR #1305](https://github.com/ThorStarlord/sensemaking-skills/pull/1305), merged `46728afb`).** The publish step no longer gives "close other cache users" for every rename failure. Sharing or lock violations (WinError 32/33, `EBUSY`) keep that advice. A rename refused by the operating system is named as a filesystem rename failure, with three facts: repeating `--refresh` on the default location is expected to fail the same way, the previous cache file was not replaced, and a separate `--index-dir` outside the checkout on a filesystem where rename succeeds is the working alternative. Atomic publication, staged verification, filesystem security and the single `os.replace` are unchanged.
- End-to-end on `origin/main` plus the change: default-cache `--refresh` exits 1 with the new text; `--index-dir` under `%TEMP%` (outside the checkout) exits 0 with a verified result.

**Default-cache refresh limitation (unresolved, non-blocking).** On this host `--refresh` on the default cache location still fails. The same-directory rename probe fails in `%LOCALAPPDATA%`, in its `sensemaking-skills` subdirectories and in the index directory, and succeeds in `%TEMP%`. The cause is not determined here. No host security setting, default cache location or publication fallback was changed. The `--index-dir` alternative is sufficient, so the limitation is recorded and does not block.

**Methodological lesson (no new guidance added).** The principle "obtain a cheap observation of a causal mechanism before a dependent build" is already expressed in the reviewed reference `skills/using-sensemaking/references/experiment-economy-v1.md`, whose avoid-list names "treating reversible build as a universal default even when READ/VERIFY is cheaper or a causal claim requires isolation". The failure in PR #1302 was application at the decision point, not missing guidance. The concrete instance is retained here and in the closure record of #1302; a duplicate guidance entry is not warranted. Learning is not claimed as improved: the principle was applied once in this session, which is same-agent use, not a later-context return.

**R2/R3 product vertical ([PR #1306](https://github.com/ThorStarlord/sensemaking-skills/pull/1306), merged `a9575ba2`).**
- *Selection.* The open GitHub issues are owner-reserved qualification or spec items, not product defects, so the candidates came from the record. The consolidation named the `product-outline` envelope caps. A lexical-search probe (`realization`, `refresh`) showed that the top hits were the intended claims, so no ranking change was warranted.
- *Hypothesis tested before implementation.* The default outline (limit 50) hides the goal-to-route bridge. Observed against limit 250 on this repository: the flat envelope omits 49 claims and 78 relations at the default, and this is disclosed (`truncated: true`, omission counts, explicit limits saying missing records are NOT ASSESSED). Per-goal `implementation_routes` are complete at the default, with 0 omitted. **The hypothesis is refuted.** The narrower gap is that the coverage note named no remedy.
- *Change.* When records are omitted, the note now says they are NOT ASSESSED, not absent, and that a larger `--limit` (the CLI maximum is 250) includes them. The untruncated note is unchanged.
- *Alternatives.* Raising the default was rejected: full output is 664 KB at 250 against 415 KB at 50. Paging was rejected as a new output surface for a case a larger limit resolves.
- *Verification.* End-to-end: the default note names the remedy; `--limit 250` shows 0 omitted and the original note. No test in the tree asserts the note text. Unit tests NOT_RUN, per the construction-phase rule in `CLAUDE.md`.
- *Observed but not examined.* At limit 250 the outline still reports `coverage_complete: false` although nothing is omitted. This is an existing semantic and is not changed here.

**Subagents.** None were spawned. Both changes are small, and the cheap observations were decisive, so an adversarial review would add little beyond the source and diff inspection recorded in each PR.

**Reassessment against the realization model (accumulated evidence, 2026-12-05).**
- **R1 (accessible repertoire).** C established. U established for this host once (section 9). No new cross-host or sustained receipt.
- **R2 (understanding and prospective judgment).** C established. U partial, improved. This window chose among alternatives with a cheap observation that refuted a hypothesis, and chose the smallest change. Decision-time coverage under relevant variation is still not assessed: one repository, one host, one agent. Q not established.
- **R3 (integrated intellectual accomplishment).** C established. U partial. Two merged software results each came from an actual observation and were verified end-to-end. Both are small, and the work is same-agent. Fresh use on a beneficiary product change is open. Not established.
- **R4 (semantic continuity).** Unchanged: partial.
- **R5 (sustained strategic realization).** U partial. The mandate advanced through the refusal correction, the observation, the vertical and this reassessment.
- **R6 (learning continuity).** U not established. The principle was applied once in-session, to a decision in this session. No later-context decision has used a retained lesson.
- **R7 (operational coherence).** U partial. The misleading refusal text is corrected, and the default-cache limitation is recorded. The default cache still cannot be refreshed on this host.
- **B1 (usable integrated repertoire).** Partially established, unchanged.
- **B2 (realized product vertical).** Partially established. Two derived product changes are merged (#1305 for R7 and #1306 for R2 decision-time output). The repair in #1302 is closed as failed and does not count.
- **B3 (sustained development and intellectual return).** Open.
- **B4 (bounded coherent realization).** Not reached.
- **Independent qualification (#872, #873, #874) and RC5.** Unchanged and not claimed. No comparative study is required for bounded practical realization.

**Epic closeout.** Not warranted. R2 (decision-time coverage), R3 (fresh use), R6 (later-context use) are not established, and B2 through B4 are not reached. The epic stays open.

**Remaining warranted responsibilities.**
1. R3 and R6 need a later, fresh-context consequential use: the next genuine beneficiary product change, where a retained lesson or product result must inform a decision. This is not achievable in this session.
2. The default-cache refresh limitation stays open and non-blocking. Revisit it only if new evidence changes the `--index-dir` route.
3. The `coverage_complete: false` semantic at limit 250 is unexamined. Examine it only if a consequential decision depends on it.

**Claim ceiling.** One host, one repository, one agent. Two small changes, both merged after source and diff review, with unit tests NOT_RUN and end-to-end runs only. Nothing here establishes independent qualification, learning improvement or release status.


## 12. Later source clarification: product-outline coverage (2026-12-06)

Section 11 correctly records the historical observation that coverage_complete remained false at limit 250 and was not examined in that episode. At main e830f35b, direct inspection of [product_outline](https://github.com/ThorStarlord/sensemaking-skills/blob/e830f35bebbbb0d3433edde0f8be05f3e6a99572/src/sensemaking_skills/semantic_architecture/knowledge_architecture.py#L1609-L1640), [the bounded envelope](https://github.com/ThorStarlord/sensemaking-skills/blob/e830f35bebbbb0d3433edde0f8be05f3e6a99572/src/sensemaking_skills/semantic_architecture/knowledge_store.py#L445-L490) and [the CLI contract](https://github.com/ThorStarlord/sensemaking-skills/blob/e830f35bebbbb0d3433edde0f8be05f3e6a99572/docs/semantic-architecture/persistent-knowledge-cli.md#product-level-goal-orientation-product-outline) establishes why: coverage_complete is deliberately always false because full delivery of selected authored records cannot establish semantic coverage of the actual product. Separate category omissions, envelope omissions and semantic coverage. The prior historical observation stands; its intentional meaning is now source-checked. #1313 already corrected max-limit recovery guidance. No runtime or interface change, new host observation, product realization, independent review or qualification follows from this source check. See the [actual decision workpiece](../research/developmental-tensions-and-intellectual-instruments.md#3-constructed-instrument-b-source-to-decision-contract-workpiece).

## 13. Integrated continuity vertical — bounded realization (2026-12-09)

**Standing and scope:** actual #1285 continuation at `be88b389393cc0a5f9354c228428b7994fa8587b`. The earlier reports in this record remain historical. The [target model](../sensemaking-product-realization-model.md) and [roadmap](../sensemaking-product-realization-roadmap.md) govern the distinction between construction, practical use and independent qualification. The owner has delegated ordinary repository-answerable work, not host installation, other-repository writes, Level-4 revision or release. The selected beneficiary outcome is a usable, decision-bearing portable continuation of this actual realization mandate; not another projection or an artificial separate product.

### Integrated accomplishment

| Previously integrated responsibility | Contribution to the receiving journey |
| --- | --- |
| [#1358](https://github.com/ThorStarlord/sensemaking-skills/pull/1358), `e64e1c29` | Preserve the last valid bundle during failed publication. |
| [#1360](https://github.com/ThorStarlord/sensemaking-skills/pull/1360), `88ef2cab` | Consume the same checked archive; bind materialized bytes to the retained manifest. |
| [#1361](https://github.com/ThorStarlord/sensemaking-skills/pull/1361), `1bfbf319` | Preserve expressly nominated explanatory knowledge without inferring a method; actual earlier indexed recall and conditional application. |
| [#1363](https://github.com/ThorStarlord/sensemaking-skills/pull/1363), `a4d7e56d` | Recover full authored primary responsibility and uncertainty for working/audit, preserve orientation-only minimal. |
| [#1364](https://github.com/ThorStarlord/sensemaking-skills/pull/1364), `be88b389` | Preserve selected same-pack authored relationship rows alongside the carried claims. |

All five are confirmed merged. Existing automatic [Product Validation](https://github.com/ThorStarlord/sensemaking-skills/actions/runs/48239495463) passed all seven jobs (including full suite, Windows/Linux filesystem security, Campaign 3.11/3.12, installed wheel and contracts). [Distribution](https://github.com/ThorStarlord/sensemaking-skills/actions/runs/48239495556) passed; recovered artifact [16254166065](https://github.com/ThorStarlord/sensemaking-skills/actions/runs/48239495556/artifacts/16254166065), both recorded SHA-256 distribution checksums verified. No manual CI. Extracted and exercised the unmodified current wheel under Python 3.13.5 through its actual Click entrypoint. Direct original Git checkout remains unavailable (DNS).

**Source and application:** compared six executing module blobs (bundle, resume capsule, method adaptation, reentry context, first use and workflow navigation) and two selected Skill documents with canonical current GitHub blob identities: eight of eight exact. Reconstructed the complete original 9,015-byte knowledge pack, blob `991be70c2f134a7694f8ca737f0f983670ecb8c2`, in a disposable single-pack Git target `01b629f2f4e460e293858710a5da79bcbe2b109f`, not the canonical product HEAD or a complete knowledge graph. Actual package-source handoff carries the entrypoint and coherent-realization method (20,153 and 9,395 bytes respectively), three selected original claims and two exact authored outgoing rows (`rel:pinned-proposal-retained-lesson` and `rel:source-identity-lesson-return`). Compared carried text byte-for-byte with the matching canonical files, claims and relation rows with the original pack. Embedded expected-source-ref witness remains NOT_ESTABLISHED; do not replace that status with a full-package equivalence claim. Native Skill loading not observed.

The recovered method differentiates bounded realization from qualification. The recovered lesson's single-source countercase and the distinction between originating observation and later application constrain the actual design judgment: retain the existing mechanisms rather than build a new validation, snapshot, planner or generic projection. A direct original-source read is a strong alternative when the receiver already has access. The portable path earns its cost under actual continuation constraints. This uses the knowledge to decide what **not** to build; a mechanically verified bundle is not semantic adequacy or an independent learning result.

### Actual Campaign exercise and delivered artifact

Created an unbound Campaign `CMP-1285-REALIZATION-RETURN` for the real scoped mandate, not a synthetic target execution and not a replacement for #1285. Retained raw source/mandate/handoff evidence, recorded an explicit `R-RECONCILE` responsibility with scope, three success conditions and cited trigger evidence; the Campaign decision service binds its raw evidence through existing lineage. Exported, verified, inspected, previewed working context before import, imported to a different directory, validated and resumed. All 13 files (179,551 bytes) matched exactly. Preview and imported working context agreed on mission, authority, full active primary responsibility, uncertainty, transitions and evidence references. Then actually reconciled the realization criteria and authored a terminal decision for the scoped handoff mission. The completion receipt was generated and validated. Exported the completed Campaign, verified 20 members, previewed terminal state, re-imported to a fresh directory, verified all 20 original file bytes and the completion receipt there.

The conversation deliverable `sensemaking-realization-handoff.zip` (72,982 bytes) has SHA-256 `050d4f8ba3184668981875c695207a21ca0c589fe818899f0a45c8850d7be4da`; completion receipt SHA-256 `232264319ab8aaff123dc446e08eff4bec143525ad1788a0bc8d1828bec7303f`. The earlier active checkpoint hash is `0a2111c493f3b1ff476cd84c3415b9445ded4bb0e320af69d328daf62bf77aac`. The archives are conversation artifacts, not committed repository assets. The completed bundle contains the first-use handoff, exact original pack, source and transfer receipts, mandate and R1–R7 reconciliation under evidence/, plus native Campaign state/transition/lineage/receipt files. To consume it using a compatible source-verified CLI, run `campaign advanced bundle-verify --bundle PATH --json`, then optionally `campaign advanced bundle-import --bundle PATH --workspace NEW_PATH --json` and `campaign advanced completion-receipt --workspace NEW_PATH --json`. Use a new destination. The terminal GOAL_ACHIEVED concerns only the bounded handoff; the receipt explicitly does not establish semantic success. The actual target must be resolved separately; the reconstructed single-pack locator and producer paths in the handoff are not authority to operate on a live target.

### Reconciled realization standing

| Criterion | Scoped current accomplishment | Remaining limitation |
| --- | --- | --- |
| R1 | Actual explicit source fallback, two verified current Skill documents used. | Native current host and full repertoire access unassessed; package embedded witness absent. |
| R2 | Source-grounded judgment between retention/direct work and another mechanism, with scope and counterevidence. | No comprehensive cross-problem or independent comparison. |
| R3 | Integrated, meaningful software continuity vertical: source, selected knowledge and decision-bearing transfer operate together; earlier complementary construction retained. | Other integrated intellectual experiences not established by this vertical. |
| R4 | Actual verified transfer, authored relations, operative responsibility and evidence lineage recovered. | Receiver judgment remains essential; scoped pack, not whole graph. |
| R5 | Actual successive product responsibilities and transported return, explicit scoped completion. | Same active model context; no separate fresh-agent intervention. |
| R6 | Earlier lesson actually recalled and conditionally applied, including the countercase and distinct origin/application roles. | No independent cognitive improvement or dependable fresh-context appropriation established. |
| R7 | Canonical hosted validation/distribution and actual unmodified-wheel transfer/recovery/closeout succeed. | No release, current native installation, complete local checkout or general field validation. |

**Milestone A** integrated. **B1:** scoped explicit-source practical use established; overall repertoire still partial. **B2:** bounded continuity vertical realized at the declared conditions, rather than merely a list of improvements; broader B2 scope remains partial. **B3:** actual same-context returning work and knowledge application established for this episode; fresh receiving context still open. **B4:** not established for the broader intended product; do not infer closure of all essential accomplishments from a single vertical. No newly identified essential source-level gap on this selected path. Preserve #1285/P8, PATH-1, S5/S6, #872/#874, #917 and RC5 conditions. Do not use independent qualification as an automatic requirement for further ordinary construction.

**Review/disposition:** current Development Strategy Review v6, same-context broad and capability-realization pass: retain, close only this local Campaign. The strong counterexample is a byte-correct handoff which does not inform a later judgment. That limits this result to actual software exercise and this same-context decision. No new executable implementation, additional retrieval mechanism, durable schema, or semantic admission was warranted. The next decision-changing observation for the integrated product is a distinct actual receiving context making a consequential beneficiary decision with the current repertoire and retained knowledge, not a fabricated fresh-context result or more generic continuity machinery. No independent actor or user's local host is available here. A genuinely new in-scope product need may proceed independently; do not manufacture another construction cycle merely because P8 remains open.


## 14. Task-first receiving experience — cognitive economy (2026-12-09)

**Standing:** owner-delegated continuation after [#1368](https://github.com/ThorStarlord/sensemaking-skills/pull/1368) and [#1369](https://github.com/ThorStarlord/sensemaking-skills/pull/1369), BASE `843003ebbc132bb53b55bd67340e81a66bc233e3`. Preserve Conception C, PATH-1, ADR 0038 and #1285. #1369 already developed a concrete complementary Superagent recovery patch using existing intervention composition. Do not repeat that construction or treat detached patch acceptance as authorized. Here the intended beneficiary is the human/agent receiving a bounded software-development responsibility with relevant retained knowledge.

**Design decision:** the existing first-use experience serves an explicitly supplied question and detailed scoped evidence. The copyable prompt was rendered after the target, Skill observations, continuity inventory, selected original documents, and captured portable Skill source. The generated prompt also placed the question after source metadata, and told agents to start with the entry-document list even where the operator had explicitly selected more relevant continuation evidence. This is a concrete navigation and orientation issue, not evidence that an agent actually read every listed file or failed to complete a task.

Compare (A) retaining the full evidence and moving the task/prompt forward, with question-relative intake guidance; (B) creating a second compact handoff artifact or profile; (C) automatically truncating or summarizing evidence; and (D) direct agent use of the JSON or original source. Select A, preserve D. B/C would introduce an additional choice or risk losing decisive evidence; no demonstrated consumer need warrants that. Realize task-first layout and guidance within [first_use.py](../../src/sensemaking_skills/first_use.py); retain all existing fields, identity checks, currentness boundaries, source-selection operations and authority. A selected receipt, claim or document is a starting evidence nomination, not a decision, instruction, proof of adequacy or permission. Broad orientation remains appropriate if the supplied evidence does not cover a consequential uncertainty. Explicit captured package text remains distinct from installed/native-loaded Skill identity. Use a code fence longer than any run of backticks in the prompt, so a question containing fenced code does not break the copyable unit. Align [the human entry guide](../../GETTING_STARTED.md#prepare-a-first-use-handoff).

**Actual scoped exercise:** use the previously recovered checksum-verified #1367 distribution (artifact 16257689325; both SHA-256 checks pass). #1368 changed prospective analysis and #1369 changed workpiece and domain guidance, with no first-use or affected test overlap. Current BASE's prior automatic [Product Validation](https://github.com/ThorStarlord/sensemaking-skills/actions/runs/48292440995) and [Distribution](https://github.com/ThorStarlord/sensemaking-skills/actions/runs/48292441105) succeeded. Exact original first-use/test blobs match BASE (323a20a014c8a070237a6f8da299ac116084fbb6, 1e14448f52db277e3436daf3241a3d61d231c04d); literal reentry test d29990fe85858bf66f39ff5d6219fd461236ea3b. Reuse the actual selected original lesson in the previously reconstructed target; add two exact current source documents, README.md (516f48bbb1d4b9a16d485c2981629d86bf6d4107) and integrated-capability-experiences-v1.md (ff538d4b73ac5b0e6da393df4763b705c3fb4a6c). Scratch commit 8d70c2ba9a7acb54f49ab37b3b987d23d81aab6f, not the canonical repository HEAD or full graph. Handoff question: continue authorized product development from retained knowledge and the current workpiece without repeating orientation. Carry the nominated lesson, exact 17,363-byte original integrated-capability reference, and two selected package Skill documents (20,153 and 9,395 bytes). Actual Click CLI before and after, same target/selection/question, different output destinations:

| Observation | Before | After |
| --- | --- | --- |
| Copyable Markdown prompt heading line | 639 | 5 |
| UTF-8 bytes preceding heading | 51,489 | 71 |
| Question line within prompt | 6 | 1 |
| Prompt whitespace-delimited words | 700 | 701 |
| Markdown bytes | 59,116 | 59,118 |

The complete continuity, portable_skill_source, target, source_expectation, limits, analysis_performed, semantic_truth_established and action_authorized fields compare equal. Captured documents are unchanged; target data unchanged. This is **navigation economy and task focus**, not a claim of shorter total context, token/cost/elapsed-time reduction, better independent reasoning or measured user satisfaction. The explicitly selected evidence is the entry into relevant work, not a mandatory new process.

**Verification:** 27 focused tests PASS on scoped source overlay, including first-use (ordinary, fenced question and two portable/local selected-document cases), literal knowledge reentry, selected claim relations, setup error boundaries, contextual search and nominated lesson context. Compileall PASS. Final tested first-use and test blobs cff539308d95ec885510700c0501193baa9bb0e3 and 35f6c003061fa92bfbaa48570dd7c5ad037ac925. Three additional cases plus strengthened existing first-use assertions. Full current checkout/full new suite, native host and independent recipient behavior not exercised. No manual CI or installation/release.

**Review and reconciliation:** same-context current Development Strategy Review v6, broad and capability-realization pass. Retain. Fidelity: improve the actual receiving surface, not another retrieval mode. Evidence/alternative: reproduced actual placement and preserved structured evidence; direct reading remains valid; don't hide evidence behind unrequested profiles. Construction: preserve source and receiving authority, distinguish unavailable evidence, preserve the complete user question with safe fencing, and keep selected evidence conditional on relevance. Trajectory: bounded R1/R7 usability and R4 continuity presentation improvement; R2/R3/R5/R6 actual independent intellectual accomplishment not established by the layout. No further task-specific UI/projection gap established here; use this improved entrypoint in subsequent substantive development, without another presentation-improvement loop. Keep B1/B2 partial, B3 open, B4 not reached. The product-level mandate remains #1285; do not infer its closure from a usability improvement.


## 15. Knowledge-bearing product standing — consequential reconciliation (2026-12-09)

**Standing:** owner-delegated ordinary development after #1370 and [#1371](https://github.com/ThorStarlord/sensemaking-skills/pull/1371), exact BASE `e8d5693533cbe801f8ba41e5196f0616bd00ce20`. Preserve ADR 0038, Conception C, PATH-1, #1285/P8, separate independent qualification and release. The intended accomplishment is to make the accumulated product development usable in a subsequent *decision about the whole product*, rather than to add another retrieval, handoff or prospective-analysis feature.

### Actual source-grounded selection

The active [product knowledge pack](../../.sensemaking/knowledge/product.json), blob `f1200663fcdcdfc5cbd3872cbfc4aa60ad7b8294`, contains 38 claims and 72 relations. Its own direct observation links to the realization criteria are still the earlier records: R1=1, R2=1, R3=0, R4=2, R5=0, R6=1, R7=1; B1–B4 and the coherent-realization goal have zero direct observation links **in this pack**. Other packs may contribute additional links; no complete graph scan or absence claim. Sections 13–14, the [actual prospective contract work](2026-12-09-integrated-knowledge-based-product-development.md#5-returning-knowledge-into-architectural-judgment--default-bearing-query-contracts) and the [Superagent candidate and return](2026-12-09-superagent-decision-ready-recovery.md#5-authorized-target-integration-return--stronger-candidate-pre-push-boundary) contain substantially more recent, source-located knowledge. A goal query should be able to recover those observations in their proper epistemic roles without inferring achievement.

Compare ordinary direct source reading (retain; sufficient if the receiver already knows the documents), automatic aggregation of success reports (reject: transport, candidate construction, actual integration and qualified use are different), editing the goals or adding a standing engine (unwarranted), and a bounded authored observation pack linked to the unchanged existing criteria. Select the last as a **detached candidate**, following the [existing knowledge contract](../../skills/repository-semantic-steward/references/knowledge-contract.md). This is concrete semantic stewardship and practical composition of the existing inquiry, proposal, intervention and outline capabilities. Do not treat new record counts as capability accomplishment, and do not promote the draft into reviewed knowledge merely because the tools return valid.

### Constructed result

Retain the [exact detached draft](../../artifacts/history/2026-12-09-realization-standing-draft.json), proposed logical destination `.sensemaking/knowledge/realization-standing-20261209.json`. Five observations and eighteen directed `references` relations; all twelve existing goal statements are preserved. Attribute the observations to the retained source reports, distinguish the revision of this reconciliation from the recorded exercise bases, keep the source and claim ceilings, and use the existing `partiallyEvidences` and `evidencesGapIn` conceptual relation distinctions.

| Evidence object | Direct candidate links | Discriminating contribution |
| --- | --- | --- |
| #1366 integrated continuity return | R1, R3, R4, R5, R6, R7 | Scoped actual delivery, transfer and closure, plus recorded same-context application; not independent return. |
| #1368 condition-led contract judgment | R2, R3, R6 | Actual architectural discrimination and bounded construction; specific rejected counterfactual, not every possible design. |
| #1369/#1371 Superagent candidate | R2, R3 | Concrete complementary design and strengthened detached candidate; target integration blocked and not counted as achieved. |
| #1370 task-first navigation | R1, R7 | Navigation economy with retained evidence and authority; no demonstrated reasoning-cost reduction. |
| Reconciled milestone standing | B1, B2, B3, B4, governing realization goal | Partial progress and remaining fresh-context/whole-realization boundary; B4 and governing target links are gaps in established realization, not diagnosed software defects. |

### Actual bounded exercise

Recovered the exact BASE [distribution artifact](https://github.com/ThorStarlord/sensemaking-skills/actions/runs/48297619572/artifacts/16281411202) (wheel and sdist SHA-256 checks PASS). Existing automatic [Product Validation](https://github.com/ThorStarlord/sensemaking-skills/actions/runs/48297619655) and [Distribution](https://github.com/ThorStarlord/sensemaking-skills/actions/runs/48297619572) completed successfully at BASE. Direct original checkout unavailable (GitHub DNS). Materialized a **selected, excerpt-only reconstruction**, not the original graph or full evidence documents: twelve original goal records and twenty-eight selected goal relations from the canonical pack, six source documents represented by selected inspected passages with an explicit scratch-excerpt header. Historical observations and all other packs were deliberately excluded from this local query exercise. The original canonical documents and their cited sections were inspected directly through the connector. The scratch BASE is `e11930e3b1ea4c07cb607fcfc7db9fc73915e4aa`; selected goal pack Git blob `0e9a30f02f0560e2f4a77e1ad78799e2ecec4dca`. Do not interpret mechanical checks of excerpt paths as full original evidence-byte verification.

Use actual current distribution CLI: `semantic knowledge-proposal-check` with explicit destination, `semantic knowledge-intervention-draft` on the same nominated bytes, then `semantic workspace-query --operation product-outline --limit 100 --json` on the unchanged selected BASE and a separate disposable applied candidate commit `cfdedb7b9575ae8f4669125eaafb02626925472f`. Preflight checked **5 claims, 18 relations, 12 existing endpoints and 4 cited local paths**. Intervention returned MECHANICALLY_VALID; both apply and apply-check PASS, exact candidate bytes compared equal, no active checkout application or authorization. The separate clean candidate query returned all eighteen observation links across all twelve goals, all original goal statements unchanged. The exact B4-focused query returned the explicit gap relation and the full attributed claim ceiling. The original selected BASE query returned zero observation links by construction; this is **not** a before/after measurement of canonical full-graph coverage. The first local comparison script used the wrong projection key (id); corrected to claim_id and assertions passed without changing the draft or CLI. The draft SHA-256 is `58058eafe767bd0a72a8c68c5d2a20ead1faa1c0fb95e0d5b30092f85bcec632`, Git blob `672664467b6641437619f3fd086c7cdb889e0479`, 16,730 bytes. The generated 17,406-byte scratch intervention patch SHA-256 was `5bd7de5cb0d33636a7acb6d34c26a6b89f9bba7f9359b8567737d807e16af5d6`; retain the portable draft rather than the scratch-specific patch. No runtime implementation changed; no artificial new regression suite or manual CI.

### Review and next warranted work

Same-context current Development Strategy Review v6: retain the bounded draft and the existing source-reading alternative. Fidelity: return integrated accomplishments to the next product decision rather than accumulate features. Correctness: scope the canonical observation counts to the product pack, distinguish reported earlier use from this local exercise, preserve the detached target and fresh-context limitations; no implied full evidence-byte or graph validation. Method: existing instruments suffice, no new standing engine. Trajectory: useful candidate for the PATH-1 knowledge-bearing return, not evidence of active indexed admission or independent cognitive benefit. Authority: ordinary draft retention and this report only, no active graph mutation or target branch update. Verification: selected-scope preflight, actual prospective patch and query succeeded; full canonical cross-pack checks, exact original-source preflight and reviewed admission remain open. In a compatible current full checkout, recheck source and destination, validate this exact draft using the existing proposal-check (or regenerate the candidate if the evidence changed); obtain separate knowledge-edit authority, preserve the exact committed-build requirement, and only then use the admitted evidence in the normal query. No inference of a new essential source-level defect from B4's standing. B1/B2 partial, B3 fresh return open, B4 not reached. The next decision-changing practical responsibility is a distinct actual receiving context exercising a meaningful authorized software-product decision, or a separately warranted beneficiary need; neither automatic further supporting machinery nor another synthetic completion exercise is justified by this return.
