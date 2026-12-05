# Receiving route decision: which Sensemaking repertoire this Windows host receives (2026-12-05)

**Disposition:** A refresh of the installed `using-sensemaking` tree is the warranted route. **It was not performed in this episode** (write boundary). Until an operator runs it, an agent that needs origin/main's repertoire uses an explicit source fallback and says so. "Leave as is" is rejected. The receiving identity below is a fact about the copy this session loaded, not a claim about other sessions or hosts.

**Source commit used:** `66a928009bf562db7ab358502d021b0351024dba` (origin/main; merge of PR #1297). Worktree `.claude/worktrees/cross-session-fresh-b-0f261e`, branch `claude/awesome-blackwell-a1bc66`, clean at start, HEAD equal to origin/main. `git merge-base --is-ancestor 66a92800 origin/main` returned yes.

**Episode type:** fresh-context normal use. This episode had no history from the originating agent. It inherited the harness configuration: the repository `CLAUDE.md`, the user's memory index (including the 2026-11-18 note that user-level Skill refreshes were non-forced, and the 2026-10-21 note about stale PATH CLI and Skill copies), the SessionStart superpowers context, and the installed Skill set. That inheritance is part of what this record measures.

**Boundaries held:** no write to any installed Skill copy; no `setup-skills` write; no `--sync`; no merge, release, reviewed-knowledge change or ADR change; unit and synthetic tests **NOT_RUN** (construction policy). Only read-only modes were run: `--dry-run`, `--no-write` without `--sync`, `--help`, and read-only queries (one derived-cache write by the query CLI, item 15).

**Evidence bundle:** `docs/normal-use/2026-12-05-receiving-route-decision-evidence/` holds redacted copies of the dry-run plans, the probe output and the knowledge-query payload cited below. Home-directory paths are written as `~`.

---

## 1. Answer

- The public entrypoint `using-sensemaking` loaded from the **installed copy**, not from the repository. That copy is byte-identical to the entrypoint at commit `3a6d54bf` (an ancestor of origin/main). origin/main's entrypoint is a different, restructured 142-line core.
- The installed copy is **outdated, not changed**. Its tree digest still equals the digest setup-skills recorded, so no local edit is involved. A non-forced `setup-skills --update` replaces it. `--force` is not needed.
- Warranted route: **refresh** (non-forced `--update`, full profile, run by an operator from the pinned source after a dry-run review). Rejected: explicit source fallback as the delivery route, and leaving things as they are.

## 2. (a) Entrypoint actually loaded

| Item | Value |
| --- | --- |
| Entry | `using-sensemaking` through the Skill tool (`Launching skill: using-sensemaking`) |
| Base directory reported by the Skill tool | `~/.claude/skills/using-sensemaking` |
| File loaded | `~/.claude/skills/using-sensemaking/SKILL.md` |
| Lines (`wc -l`) | **813** |
| Bytes | 56,282 |
| SHA-256 | **`4fc3c63e40c32ab63d5bd7a0ae2b5cf32cae095a8c471e6eb4744c2e3ce897ce`** |
| Frontmatter description (as listed to this agent) | "Use when someone wants to understand a repository (what the product is, its domain and architecture)..." This is the installed text. The repository text begins "Use to understand a repository (product, domain, architecture)...". |

**Identity evidence.** I did not hash the text the host injected into this session. Identity rests on three comparisons:

1. The installed file's SHA-256 equals the SHA-256 of `skills/using-sensemaking/SKILL.md` at commit `3a6d54bf28d44e5b313d2d665f921eafae5a85fd` (813 lines).
2. The loaded text contains the landmarks `### Which entry` (installed line 55) and `### Broad delegated repository missions` (installed line 193), and no `## Core rules` or `## Five engagement modes`. The repository copy has the reverse: `## Core rules` (line 12) and `## Five engagement modes` (line 20), and neither of the installed landmarks.
3. The Skill listing's description matches the installed frontmatter, not the repository frontmatter.

**Install record.** `~/.claude/skills/.sensemaking-skills-install.json` (schema 1, 52 entries, package `1.0.0rc5.dev0`). Its `using-sensemaking` entry: action `replaced`, `recorded_at` 2026-11-25T20:20:33Z, `source_commit` `3a6d54bf28d44e5b313d2d665f921eafae5a85fd`, `tree_sha256` `c00a9766e7245ecb622abf10c66a7f8cbda7f7a55946508e134d3fda46dcf1b5`. The digest recomputed from the installed tree with the package's read-only helper is the same value, so the installed tree is unchanged since it was recorded.

**Repository copy at the source commit (not loaded):** `skills/using-sensemaking/SKILL.md`, 142 lines, 18,935 bytes, SHA-256 `a9d812b49b8309aef0a44a1db1739445ef70a549512928bc3872e68ee451fd1b`.

**Other copies on disk (not loaded, not hashed):** `~/.claude/skill-backups/2026-10-31-pre-sync-39718ecb/using-sensemaking/SKILL.md` and `~/.claude/skill-backups/2026-11-07-pre-qualification-swap/using-sensemaking/SKILL.md`, found by Glob.

## 3. Installed repertoire compared with origin/main

**Entrypoint.** The installed core is 813 lines with long sections such as `### Which entry`. The repository core is 142 lines and is organized around `## Core rules` and `## Five engagement modes`. The repository copy moves much of the detail into references.

**References under `using-sensemaking/references/`.** The installed copy has 25 files; origin/main has 46. All 25 installed names exist in origin/main, and 14 of them differ. The other 21 exist only in origin/main, for example `coherent-product-realization-v1.md`, `long-horizon-strategic-development-v1.md`, `generative-understanding-v1.md` and `strategic-imagination-v1.md`. No installed reference is absent from origin/main.

**Skill-tree drift** (read-only probe, `--no-write`, `--installed-dir ~/.claude/skills`): 64 checked, **45 synchronized, 7 content drift, 12 missing**.

- Content drift: `using-sensemaking` (SKILL.md and 14 references differ, plus 21 references missing); `repository-semantic-steward` (SKILL.md and 3 references); `strategic-repository-analysis` (SKILL.md and 6 references, plus 4 missing); `strategic-sensemaking-loop` (2 files); `discovery` (`references/methodology.md`); `opportunity-tree` (SKILL.md and `references/methodology.md`); `workflow-planner` (`references/skill-registry.yaml` only; SKILL.md matches).
- Missing: `adversarial-review`, `architecture-synthesis`, `convergent-evaluation`, `depth-exploration`, `divergent-exploration`, `failure-mode-review`, `generative-understanding`, `implementation-planning`, `possibility-consolidation`, `priority-framing`, `reflective-learning`, `situational-diagnosis`.

**What a refresh would change (dry-runs, no writes):**

| Plan | Current | Would replace (outdated) | Would copy (missing) | Refused |
| --- | --- | --- | --- | --- |
| Full profile, `setup-skills --target claude --scope user --update --dry-run` | 45 | 7: `using-sensemaking`, `repository-semantic-steward`, `strategic-repository-analysis`, `strategic-sensemaking-loop`, `workflow-planner`, `discovery`, `opportunity-tree` | 12 | **0** |
| Entrypoint profile (31 skills), same with `--profile entrypoint` | 14 | 5: `using-sensemaking`, `repository-semantic-steward`, `strategic-repository-analysis`, `strategic-sensemaking-loop`, `workflow-planner` | 12 | **0** |

No copy was reported as `changed` or `unrecorded`, so no `--force` is needed. The entrypoint profile's 31-skill count matches the realization model's "31 entrypoint".

## 4. (b) Evidence for the route decision

**E1. The normal entrypoint carries an ancestor copy.** The loaded entrypoint (`3a6d54bf`) and origin/main (`66a92800`) differ in structure, length and reference set. The host's public path therefore does not carry origin/main's repertoire. This is the R1 counterexample "current package label with stale references; unseen host loading" in `docs/sensemaking-product-realization-model.md` (line 23).

**E2. The stale copy is outdated, not hand-edited.** The recorded digest equals the installed digest. In the code, `install_state` returns `outdated` only when the tree equals its record, and `changed` when a valid record exists but does not match (no valid record gives `unrecorded`; `src/sensemaking_skills/setup_skills.py` lines 326–338). A non-forced `--update` replaces `outdated` copies (lines 661–709). The dry-runs show zero refusals, so nothing hand-edited would be overwritten.

**E3. The plain run keeps the copy.** A plain run without `--update` reports `outdated` copies as "use --update to replace it" and keeps them (lines 665–670). Without the flag the stale entrypoint would stay, so the plain run does not deliver origin/main's repertoire.

**E4. Stale references change behaviour.** Reviewed knowledge `lesson:installed-skill-currency-includes-references` (stewardship.json, `observed`) says a matching entrypoint with stale references changes agent behaviour, because the compact core loads load-bearing rules from references on demand. Here both the entrypoint and 14 references differ, and 21 references are absent. The lesson's applicability to this question is "NOT_ESTABLISHED" in its own record, so I used it as a pointer, not as proof. The mechanism is visible in this episode's own text: the loaded core points to references such as `references/ontology-first-entry-v1.md`.

**E5. The fallback does not trigger on staleness.** The repository `CLAUDE.md` says to read `skills/using-sensemaking/SKILL.md` directly "if the Skill tool does not list it". The Skill tool did list it. The fallback is triggered by absence, so a stale but listed copy is loaded silently.

**E6. The documented route is dry-run then `--update`.** `INSTALLATION.md` (around lines 109–139) documents `setup-skills --target claude --scope user --dry-run --update` followed by `--update`. It says `--force` is for explicit replacement of a divergent tree, and that a copy "unchanged since setup-skills recorded it" is replaced by `--update`. It also says `--sync` writes.

**E7. The owner's test is receiving identity.** `docs/sensemaking-product-realization-model.md` line 39 records R1 as "Actual present host tree/load NOT_ASSESSED. Check receiving identity, not another installer." Section 2 is that check for the entrypoint on this host, for this session.

**Routes considered:**

| Route | Verdict | Why |
| --- | --- | --- |
| **Refresh: non-forced `setup-skills --target claude --scope user --update`, full profile** | **Chosen as the warranted route. Not performed here.** | Replaces the 7 outdated trees and copies the 12 missing ones in one publish. Zero refusals in the dry-run. Matches the host's existing full install (52 records) and the documented route. Updates the install record to the source commit. The user's 2026-11-18 memory note also records non-forced refreshes as the practice. |
| Refresh with `--profile entrypoint --update` | Considered; not the default | Covers the entrypoint closure (31 skills) and leaves `discovery` and `opportunity-tree` stale. Acceptable only if the owner wants the minimal set. The host already carries the full set. |
| Refresh with `--force` | Rejected | No changed or unrecorded copy exists, so `--force` adds risk with no benefit. |
| Probe `--sync` (`scripts/probe_skill_distribution.py --sync`) | Rejected | It writes copies. Reviewed knowledge `decision:install-record-classifies-divergent-skill-copies` records that a synced copy does not update the install record. It is also outside this episode's boundary. |
| Plain `setup-skills` without `--update` | Rejected | Keeps the 7 outdated copies (E3). |
| **Explicit source fallback** (read `skills/using-sensemaking/SKILL.md` and its references from the pinned checkout) | **Accepted as an interim; rejected as the delivery route** | R1 names "explicit source fallback" as a supported route, so it counts. But (i) the Skill tool keeps loading the stale copy, and the documented fallback is triggered by absence (E5); (ii) it relies on each session remembering to bypass the Skill mechanism and then reading about 46 references on demand; (iii) outside this checkout it needs a host-specific path; (iv) the stale description still appears in the Skill listing that every session sees. |
| Leave as is | Rejected | Leaves the normal entrypoint on an ancestor copy with 21 missing references, 7 outdated trees and 12 missing skills. This is the state R1 names as a counterexample. |

**Command-source note.** Run the write from the pinned checkout's own source (`PYTHONPATH=src python -m sensemaking_skills.cli …`), so the CLI and the Skills come from one commit. The dry-run output says Skill helper commands need a CLI from the same source. I did not establish which code the PATH CLI runs outside this checkout (see section 7).

## 5. (c) Knowledge and guidance consulted, and when

| # | Source | Point in the work | What it contributed | Changed the choice? |
| --- | --- | --- | --- | --- |
| 1 | `using-sensemaking` Skill (loaded) | After the base check, before any inventory | Rules: "installed is not loaded"; report a loaded revision only from host evidence or comparable content; receiving identity by comparison, not parity alone | Yes. Identity was established by landmark and hash comparison (section 2). |
| 2 | Repository `CLAUDE.md` (SessionStart and fallback sentence) | Before the inventory | Fallback to `skills/using-sensemaking/SKILL.md` when the Skill tool does not list it; `setup-skills` as the other route | Yes. The fallback is triggered by absence, so it was not treated as a delivery route (E5). |
| 3 | `semantic workspace-query --operation search` (8 claims; target `66a92800`; clean worktree; index reused from per-user cache) | After the inventory, before weighing routes | R1 goal `goal:r1-accessible-repertoire`; lesson `lesson:installed-skill-currency-includes-references`; decisions `decision:install-record-classifies-divergent-skill-copies` and `decision:committed-history-identifies-unrecorded-skill-copies`; deferred alternative `alternative:replace-outdated-skill-copies-by-default` (the plain run keeps copies; `--update` was chosen). Known limit: the record "is not evidence of what a host loaded". | Yes. It confirmed `--update` (non-forced) over `--force`, plain runs and `--sync`, and reinforced that loaded identity needs its own evidence. |
| 4 | `INSTALLATION.md` (lines ~105–140, ~214–250, ~303) | After the dry-runs | Documented route; status table; probe covers `SKILL.md` and `references/`; `--sync` writes | Yes. I chose the documented route and confirmed the probe's coverage. |
| 5 | `docs/sensemaking-product-realization-model.md` (lines 23, 39) | After the knowledge query | R1 definition, counterexample, and "check receiving identity, not another installer" | Yes. It set the test: identity of the loaded entrypoint, not just the installed tree. |
| 6 | `src/sensemaking_skills/setup_skills.py` (read-only: `install_state`, `_classify_install`, dry-run branch, lines 320–350 and 655–730) | Before reading the dry-run output | Classification rules; dry-run path writes nothing | Confirmed the reading of the dry-run output. |
| 7 | Shared notes folder | At the start | Empty; no sibling notes to read | No |

## 6. (d) Every command run, with outcome

Paths are shown relative to the worktree or with `~`. "Read-only" means no write to a repository path or an installed copy. Derived caches are noted where they were written.

1. `git rev-parse HEAD`, `git rev-parse --abbrev-ref HEAD`, `git status --short`, `git fetch origin main`, `git rev-parse origin/main`, `git merge-base --is-ancestor 66a92800 origin/main`, `git log --oneline -1 origin/main`. **Outcome:** HEAD `66a92800`; branch `claude/awesome-blackwell-a1bc66`; status clean; fetch succeeded (updates remote-tracking ref only); origin/main `66a92800`; ancestor check yes.
2. `git worktree list`, `git log --oneline -3`, listing of the shared notes folder and of `docs/normal-use`. **Outcome:** worktree listed at `66a92800`; notes folder empty; `docs/normal-use` present.
3. An accidental call to an artifact tool (`get_artifact`) with a placeholder slug. **Outcome:** rejected with "invalid slug". No effect. Disclosed for completeness.
4. `Skill` `using-sensemaking`. **Outcome:** loaded from `~/.claude/skills/using-sensemaking` (813 lines, section 2).
5. `Glob` `**/using-sensemaking/SKILL.md` under `~/.claude`. **Outcome:** three matches: the installed copy and two backups.
6. `wc -l` and `sha256sum` on the installed SKILL.md, the worktree SKILL.md and the origin/main blob (`git show origin/main:…`); listing of the installed directory and skills root. **Outcome:** 813 / `4fc3c63e…`; 142 / `a9d812b4…`; origin/main blob `a9d812b4…`; installed directory has SKILL.md, SKILL.md.template and references/ (25 files).
7. Python read of the install record. **Outcome:** 52 entries; 51 `verified`, 1 `replaced`; source commits 33 at `45cae4d8…` and 19 at `3a6d54bf…` (including `using-sensemaking`).
8. `grep` of headings in both SKILL.md files; `git log -- skills/using-sensemaking/SKILL.md`; ancestor check of `3a6d54bf`; hash of that commit's SKILL.md. **Outcome:** landmarks as in section 2; `3a6d54bf` is an ancestor of origin/main; its SKILL.md hash `4fc3c63e…` and 813 lines equal the installed copy.
9. `grep` of frontmatter; file-name diff of the references directories; resolution of named references. **Outcome:** reference name diff as in section 3. Some first-pass "MISSING" lines were path-resolution artefacts for sibling-skill references. Re-checked in items 10 and 28.
10. Second resolution pass, resolving paths against each SKILL.md directory. **Outcome:** only sibling-skill and repository-root-relative paths were unresolved, which the check did not follow.
11. Python per-skill tree comparison of `~/.claude/skills/<name>` against `skills/<name>` for the 52 install-record names. **Outcome:** 45 identical; 7 differ; none missing from the repository; 12 repository skills not in the install record.
12. `PYTHONPATH=src python -m sensemaking_skills.cli --version`. **Outcome:** `1.0.0rc5.dev0`; code commit `66a92800`; "Git checkout, package directory unchanged".
13. `… semantic workspace-query --help`; `… setup-skills --help`. **Outcome:** help text read.
14. `grep` in `src/` for setup-skills terms (`tree_sha256`, `source_commit`, `force`, `--sync`). **Outcome:** hits in `setup_skills.py`, `cli.py` and `first_use.py`; read in items 16 and 17.
15. `PYTHONPATH=src python -m sensemaking_skills.cli semantic workspace-query --operation search --term setup-skills --term "installed skill" --term "source fallback" --term "stale installed" --limit 25 --json`. **Outcome:** exit 0; 8 claims; `target_ref` `66a92800`; `workspace_context` clean, `head_matches_indexed_ref` true; index reused from the per-user cache (`%LOCALAPPDATA%\sensemaking-skills\index\…`, a derived cache by design, outside the checkout).
16. Python summary and full print of the 8 claims. **Outcome:** claims as cited in section 5 (row 3).
17. `Read` of `setup_skills.py` lines 320–350 and 655–730. **Outcome:** classification and dry-run branch as cited.
18. `PYTHONPATH=src python -m sensemaking_skills.cli setup-skills --target claude --scope user --update --dry-run` (output redirected to a temporary file, copied to the evidence bundle). **Outcome:** exit 0; Current 45, Would replace 7, Would copy 12; refusals 0; "[DRY-RUN MODE] No files were actually installed."
19. `diff -rq` of installed and repository `using-sensemaking`; landmark `grep` on both files. **Outcome:** SKILL.md and 14 references differ; 21 repository-only; none installed-only; landmarks as in section 2.
20. `PYTHONPATH=src python scripts/probe_skill_distribution.py --help`. **Outcome:** help read; `--sync` is documented as a write.
21. `PYTHONPATH=src python scripts/probe_skill_distribution.py --repo-root . --installed-dir "~/.claude/skills" --no-write` (no `--sync`). **Outcome:** exit 0; 64 checked, 45 synchronized, 7 content drift, 12 missing; `using-sensemaking` `content_drift` with `references_match=False`.
22. `sensemaking-skills --version` from the PATH install (`~/.local/bin/sensemaking-skills`), run from the worktree and then from the home directory. **Outcome:** version `1.0.0rc5.dev0` both times. Only the worktree run printed a code commit line (`66a92800`); the home-directory run printed none. Which code the PATH CLI runs outside a checkout is not established.
23. `grep` of `INSTALLATION.md` for update, fallback, stale, `--force`, dry-run; `grep` of the realization model for R1 and fallback; `grep` of `CLAUDE.md` for the Skill-listing fallback sentence; `sed` of `INSTALLATION.md` lines 214–250 and the realization model lines 36–40. **Outcome:** text as cited in sections 4 and 5.
24. `PYTHONPATH=src python -m sensemaking_skills.cli setup-skills --target claude --scope user --profile entrypoint --update --dry-run`. **Outcome:** exit 0; Current 14, Would replace 5, Would copy 12; refusals 0.
25. Python check, using package read-only helpers `_skill_tree_fingerprint` and `_tree_digest` on the installed `using-sensemaking` tree, compared with the recorded `tree_sha256`. **Outcome:** both `c00a9766e7245ecb622abf10c66a7f8cbda7f7a55946508e134d3fda46dcf1b5`; equal, so the installed tree is unchanged since recorded.
26. Creation of `docs/normal-use/2026-12-05-receiving-route-decision-evidence/` and redacted copies of the dry-run, probe and query outputs (home paths replaced with `~`). **Outcome:** four files written; a grep for the home-directory user segment found none. A first redaction attempt failed on a Python string-escape error and wrote nothing; the retry succeeded.
27. Removal of my own scratch outputs from the Windows temp directory (outside the worktree; the redacted copies above are the kept evidence). **Outcome:** removed. No other session's files were touched.
28. `ls` and `wc -c` for final size checks, and a check that the named sibling references exist in both copies. **Outcome:** `recall.md`, `relational-reconciliation.md` and `autonomous-terminal-mission-v1.md` exist in the repository and in the installed tree.

**Not run:** unit tests, synthetic evidence tests, the repository validators, the full suite, and any `setup-skills` write or `--sync`. Per the construction policy, these are **NOT_RUN**. The evidence is source/diff inspection plus the read-only checks above.

## 7. (e) What I did not establish

- **Text identity by hash.** I did not hash the text the host injected into this session. Identity rests on the installed path, the matching SHA-256 at `3a6d54bf`, and the landmark comparison.
- **Loaded revision in other sessions or hosts.** Only this session was observed. Other sessions may have loaded a different copy. The record is not evidence of the revision any other session loaded.
- **The refresh itself.** No write was made, so the refreshed state is unverified. The dry-runs predict the outcome; they do not prove it.
- **Behavioural effect.** I did not run a real repository decision with the stale and current repertoires, so the claim that stale references change behaviour is a source claim (E4), not something I re-tested.
- **Other harness surfaces.** Codex, opencode and other roots were not probed, and the probe covers only the root I named. The probe's default root (`~/.agents/skills`) was not checked.
- **Hosted or remote Skill surfaces.** The probe cannot see them, and `INSTALLATION.md` says so.
- **PATH CLI source.** Not established outside the checkout (item 22).
- **Whether the 12 newly installed names belong at user scope.** That is an owner or profile choice. This record does not settle it.
- **`workflow-planner` registry drift** (`references/skill-registry.yaml`) was noticed by the probe but not analysed.
- **Relational claims** (whether one skill depends on another) were not checked.
- **Changes before the operator runs the refresh.** The dry-runs reflect the trees as they stood when they ran in this episode. If the installed tree changes first, re-run the dry-run before the write.

## 8. Recommended next actions (operator; not performed here)

1. Review `docs/normal-use/2026-12-05-receiving-route-decision-evidence/dryrun-setup-skills-full-update.txt`. For the entrypoint-only alternative, see `dryrun-setup-skills-entrypoint-update.txt`.
2. From the pinned checkout, run the non-forced refresh. Do not add `--force` or `--sync`:

```powershell
$env:PYTHONPATH = "src"
python -m sensemaking_skills.cli setup-skills --target claude --scope user --dry-run --update
python -m sensemaking_skills.cli setup-skills --target claude --scope user --update
```

3. Re-run the probe, expecting `synchronized: 64`:

```powershell
python scripts/probe_skill_distribution.py --repo-root . --installed-dir "$HOME\.claude\skills" --no-write
```

4. In a new session, confirm the listed description now begins "Use to understand a repository (product, domain, architecture)", and that the loaded entrypoint contains `## Core rules`. Only that fresh-session check establishes the loaded identity after the refresh.
5. Until the refresh is run, a session on this host that needs origin/main's repertoire should read the pinned checkout's `skills/using-sensemaking/SKILL.md` and its references, and should state which copy it loaded, as this record does.

## 9. Pull request

A draft PR is opened from this worktree branch with this record and its evidence bundle. The PR URL and status are reported in the closing message. No merge was made. Tests are NOT_RUN as stated in section 6.
