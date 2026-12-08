# Situated Generative Resource Development — verified portable archive construction

**Standing:** 2026-12-08, owner-delegated bounded construction following [GRD](../generative-resource-development.md) and [GRI](../../skills/using-sensemaking/references/generative-resource-intelligence-v1.md) ([#1350](https://github.com/ThorStarlord/sensemaking-skills/pull/1350), [#1351](https://github.com/ThorStarlord/sensemaking-skills/pull/1351)). This is actual source-grounded cross-product candidate construction and bounded local exercise, not a qualified ecosystem or a Level-4 decision. Preserve ADRs 0029/0037/0038, PATH-1, R1–R7 and independent target governance. No release or new shared knowledge-pack admission.

## 1. Situated opportunity selection

The owner asked to discover and construct an independently valuable software resource through a genuine product need, rather than develop another abstract concept. Read the actual portfolio README sources (Sensemaking, Auteur, Atlas, Metamorfose, DeepSeek Harness, Astrofinancial Sensemaking) and investigated selected mechanisms. This is a bounded opportunity search, not a full portfolio audit.

| Candidate | Concrete standing and discriminating decision |
| --- | --- |
| Shared RPG/educational gameplay or narrative/learning mechanisms | Plausible domain opportunities, but the initial sources do not establish common runtime semantics or a shared receiving need. Do not extract by analogy. |
| Universal dependency or evidence graph | Sensemaking already has bounded package-route/source-access operations. The DSH workpiece distinguishes dependency declaration, binding, invocation and observed execution. A common graph is not a justified substitute for those meanings. |
| Shared archive construction | Actual Astrofinancial and Auteur scripts produce portable Skill ZIPs with different source selection and layout. Archive production and verification can be separated from consumer semantics. Actual source inspection revealed direct publication and potential destructive/self-inclusion or symlink paths; select this bounded construction. |
| Direct local repair in each producer | Credible lower-coordination alternative. Preserve local adapters and limit the common module to a small dependency-free operation; do not introduce a shared service or published package dependency merely to demonstrate reuse. |

Source identities: [Astrofinancial base dcabbeae](https://github.com/ThorStarlord/astrofinancial-sensemaking/tree/dcabbeaea8e4d1393a6b17d67d1251ffd709e0d5), [original tracked-file producer](https://github.com/ThorStarlord/astrofinancial-sensemaking/blob/dcabbeaea8e4d1393a6b17d67d1251ffd709e0d5/tools/package_skill.py) blob `d358712e0407c435a4e8d2cbf26f089b0d4ed9f0`; [Auteur base 005e8edc](https://github.com/ThorStarlord/auteur/tree/005e8edc132a70408d1cb81759a9ca1e3c50072a), [original directory producer](https://github.com/ThorStarlord/auteur/blob/005e8edc132a70408d1cb81759a9ca1e3c50072a/scripts/package_skill.py) blob `ea05b96defbbb8b93b407449c7643a0691223d3b`. Both repositories require Python >=3.11. Astrofinancial is MIT licensed; Auteur is AGPL; the new independent core is contributed under the source repository's MIT notice and the exact notice is retained in its receiving copy.

## 2. Construct the transferable mechanism and its receiving variations

[Astrofinancial #56](https://github.com/ThorStarlord/astrofinancial-sensemaking/pull/56) integrates the source resource at `ac64b1e0669e732388c2e9be099eaca896e9ab16`. [Auteur #704](https://github.com/ThorStarlord/auteur/pull/704) contains a receiving candidate. The two files are identical Git blob `4f9fee6cab6d8e1c3a9733d6318a6fd7fe94b06e`:

- [Canonical resource](https://github.com/ThorStarlord/astrofinancial-sensemaking/blob/ac64b1e0669e732388c2e9be099eaca896e9ab16/tools/portable_skill_archive.py)
- [Pinned vendored receiving copy](https://github.com/ThorStarlord/auteur/blob/7ebfe0dfcef4cd691afa4f8379515880ecb10e00/scripts/portable_skill_archive.py)

The callable `write_verified_zip(output, members, compression=ZIP_STORED, modes=None)` accepts explicit named bytes, validates basic lexical paths and conflicting names, sorts entries, fixes timestamps and regular-file metadata, writes a sibling temporary archive, reopens it to verify exact ordered membership and bytes, computes SHA-256 and replaces the destination only after verification. This is not a filesystem scanner, arbitrary untrusted ZIP extractor, universal Windows filename validator, authorization engine, crash-durable protocol, or defense against concurrent source/writer changes. The caller supplies trusted source and authorized destination. Memory use is appropriate for these bounded Skill archives; do not assume it fits arbitrary datasets.

| Relationship | Astrofinancial | Auteur |
| --- | --- | --- |
| Product-specific input | Explicit Git-tracked Skill paths, reject nonportable tracked artifacts and symlink ancestors | Skill directory with validated frontmatter and agent metadata, exclude caches and default output; reject symlink/nonregular sources |
| Archive member names | `astrofinancial-sensemaking/SKILL.md` and prefixed files | `SKILL.md`, `agents/openai.yaml`, other eligible root-relative files |
| Compression and permissions | STORED, fixed regular 0644 | DEFLATED, regular permissions from local selected files |
| Destination | Outside Skill source; reject symlink output | Default `skill.zip` allowed and excluded; reject alternative output inside source or symlink output |
| Shared operation | Same exact named-byte ZIP construction and verification | Same core, no network/runtime dependency on the source repository |

The Astrofinancial existing writer already supplied deterministic fixed metadata; this is an evolutionary resource, not a claim of novel ZIP technology. The new contribution is independent verified publication and the explicit separation of source selection, compression/permissions and layout. The independent resource is source-vendored with provenance, not published as a new dependency package. Maintenance must be deliberate: compare the source version, license, tests and receiving contract before updating. No automatic synchronization.

## 3. Actual execution and evidence ceiling

Direct clone from the execution container failed DNS resolution for GitHub. Connector reads/writes were available. Locally reconstructed the original Auteur script, all six candidate code/test files (including both identical core copies) and two original metadata blobs. Git blob identities of the tested candidate files match the remote PRs exactly:

| Repository | Artifact | Git blob |
| --- | --- | --- |
| Astrofinancial | Writer | `4f9fee6cab6d8e1c3a9733d6318a6fd7fe94b06e` |
| Astrofinancial | Adapter | `2b843afe090c2bb1a1abdeefbf0228295f076556` |
| Astrofinancial | Tests | `9cc2051070c09a238a20e3cc1239854f2353b046` |
| Auteur | Writer | `4f9fee6cab6d8e1c3a9733d6318a6fd7fe94b06e` |
| Auteur | Adapter | `fe39b80a3d8b255eadc67a470c56bc540cb93daf` |
| Auteur | Tests | `38bc77ccb5aeb5ac08fb1dc33b13fc3c08c9bd06` |

Python 3.13.5; local pytest 9.0.2 (not Auteur's declared development version range); PyYAML 6.0.3. Scratch Skill entrypoint content is explicitly synthetic. Actual original metadata bytes match Astrofinancial `7348421f40d359fd52a472169fcaae75a3362f74`, Auteur `5ad17cec8bc66510a20d0541625f22075fe40bf7`. This is not a full original repository checkout, complete original Skill archive or native host loading.

- Reproduced the exact Auteur baseline script's external symlink byte inclusion and pre-existing custom output being included as a member of its own replacement ZIP (scratch fixtures, not an observed production incident).
- Astrofinancial: five focused unittest cases PASS, including old stored-format byte equivalence for the same eligible members, alternate root layout/deflated permission handling, invalid member refusal and preserved previous output, injected replacement failure/cleanup, and the actual tracked-source CLI adapter excluding an untracked file and refusing an external symlink ancestor.
- Auteur: five focused pytest cases PASS (two retained tests exercised on the reconstructed sample, three added repeatability, custom-output refusal and symlink refusal checks). The actual script preserves previous output on these boundary cases.
- Actual Astrofinancial CLI invoked twice on the two-member reconstructed Git sample: byte-identical ZIPs, SHA-256 `ae4a5b7fed6ef0915e0c8bbb2580fbbf1127c5cc610ba601586b5bc5e5957303`, exact prefixed layout. Actual Auteur CLI built root-relative two-member ZIP with SHA-256 `5907a26eb977c21df7ceac533d2d875538554c676dd065055196ad06bf9c27c1` at the pre-comment candidate; subsequent final adapter change was provenance comment only and the focused checks passed again. Digests refer to scratch artifacts, not releases.

These local observations establish actual shared executable construction and receiving-candidate exercise with distinct contracts, and a bounded corrected failure case. They do not alone establish full original archive qualification, cross-platform equivalence, independent cognitive improvement, net reuse economics or ecosystem effectiveness.

### Returned full-target evidence — Astrofinancial

The existing automatic [Foundation validation run 48076381001](https://github.com/ThorStarlord/astrofinancial-sensemaking/actions/runs/48076381001) completed SUCCESS for PR #56. The portable-skill job `147512384051` log directly shows checkout of merge ref `e3c109b2846767ff6bf397648c653caa6a7608ad` (candidate `955994b7` into base `dcabbeae`). It built the actual 58 tracked Skill files twice with identical SHA-256 `710b83cb6520960e8c665e5905440f0faa9814e90db85497f17078577e92adcd`; byte comparison, extraction, the extracted standalone compose plan and artifact upload (ID `16173478603`) all succeeded. Four offline-probe jobs (Ubuntu/Windows × Python 3.11/3.12) completed successfully, including unittest discovery and offline CLI exercises. This is direct observed hosted evidence, not a new manually invoked qualification campaign. It does not prove native agent loading, release, cross-platform identity of archive bytes, or financial validity.

Rechecked PR head and unchanged base, then merged #56 through ordinary GitHub merge (no protection change) to `ac64b1e0669e732388c2e9be099eaca896e9ab16`. All three merged changed file blobs exactly match the locally tested candidate; compare against the same base shows the same three changed paths and line counts as the tested merge ref. No claim of identical whole Git tree ID or completed post-merge workflow is made. The first resource now has one canonical product integration and one distinct exercised receiving candidate.

## 4. Governance is part of the receiving relation

A second consequential discriminator emerged during review: an executable resource may fit a receiving product technically while not yet fitting its source/provenance evolution.

Auteur's [current manifest](https://github.com/ThorStarlord/auteur/blob/005e8edc132a70408d1cb81759a9ca1e3c50072a/skills/VENDORED.yaml) records `scripts/package_skill.py` as a retained legacy deviation. Pending [#699](https://github.com/ThorStarlord/auteur/pull/699) strengthens the vendored content contract with an exact normalized digest for this script (upstream-absent at the pin); [#700](https://github.com/ThorStarlord/auteur/pull/700) and [#702](https://github.com/ThorStarlord/auteur/pull/702) also alter the same manifest. The candidate works on current source but would change the digest used by the proposed stronger contract. It is incorrect to merge over that relationship, alter the comparison pin, or weaken verification to preserve green checks. The new core is not a Sensemaking-upstream file.

Retain Auteur #704 as a draft with the conflict explicitly identified. Reconcile the script's ownership/disposition and digest against the actually integrated vendor contract, then exercise the contemporary candidate. This is a concrete external integration dependency, not a need to ask the owner to select low-level architecture. Continue independent work; do not assume authority to rewrite parallel branches. Astrofinancial #56 proceeded independently through its own existing automated validation and was merged after the returned evidence above. No manually triggered CI or changed CI settings.

**Developmental insight:** a receiving relation includes governance and changing upstream contracts, not merely interface compatibility and licensing. The decisive transferable object can be exact code while adoption remains a separate product decision. Add the conditional discriminator to the existing GRI reference, not a new ontology or automatic package lifecycle.

## 5. Review and disposition

Same-context Development Strategy Review v6, broad pass plus capability-realization judgment. Intent: a useful resource constructed for actual receiving needs, not another catalogue. Correctness: exact source comparison and reproduced failure cases support the bounded changes; full original integration not established. Method: direct local fixes are credible rivals, but a narrow reusable writer with independent local adapters is a reasonable small construction; no platform or new cross-product dependency. Trajectory: one canonical integration and one exercised draft receiving candidate; retain actual improvement and learning, do not mistake two PRs for two merged product adoptions. Authority: scoped candidate branches and PRs, plus ordinary validated Astrofinancial integration under delegated construction; preserve target release/merge gates and concurrent work. Verification: ten focused cases across two reconstructed contexts, exact candidate blobs, actual partial CLI use. Returned full Astrofinancial PR-merge-ref packaging and matrix verification observed; full Auteur target verification, canonical post-merge workflow, and independent receiving-agent or comparative benefit NOT_ASSESSED.

Disposition: retain the canonical independent resource and the Auteur candidate integration; the broader cross-product realization remains partial. Follow the actual target integration evidence rather than inventing more framework, extraction, qualification or documentation tasks. The immediate owner-delegated bounded responsibility has advanced from conceptual inquiry to executable resource construction and candidate receiving exercise; no Level-3 or Level-4 strategic reopening is warranted by these results.
