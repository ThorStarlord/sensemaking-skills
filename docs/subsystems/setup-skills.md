# Subsystem: `setup-skills` & Install Profiles

## Purpose & Scope
Copies packaged Skill trees into a target coding-agent harness root (`--profile entrypoint|full`, optional `--include product-management`) while enforcing link resolution and the M3 distribution-profile contract.

## Owning Files & CLI Entrypoints
- `src/sensemaking_skills/setup_skills.py`
- `src/sensemaking_skills/defaults/install-profiles.yaml`
- `docs/product-management/distribution-profile-contract.md`
- `tests/test_installed_skill_links.py`
- CLI: `sensemaking-skills setup-skills --target <harness> --profile <entrypoint|full>`

## Last Probed & Current Standing
- **Last probed:** `f6f73e1` (PR #1476)
- **Standing:** Healthy *(M4 `entrypoint` profile expansion decision remains open)*

## Observed Findings & Known Invariants
- `--profile entrypoint` installs the original **31-Skill repository-understanding subset** and **omits all 5 Forward specialist Skills plus `development-strategy-review`** (which require the default `full` profile).
- Any file inside `skills/using-sensemaking/references/` must **not** use relative `../../<other-skill>/SKILL.md` links to Skills outside `entrypoint`, or `test_installed_skill_tree_links_resolve[entrypoint]` fails.
- Documented the `full`-profile requirement in `skills/using-sensemaking/references/core-loop-map.md` without violating the owner-ratified M3 contract.

## Open Questions & Linked Lessons / PRs
- **Open question:** For M4 (when `entrypoint` is reconsidered as the default install profile), should `entrypoint` expand to include the 5 Forward specialist Skills and `development-strategy-review`?
- **Links:** Lesson 8 (`docs/developmental-knowledge.md`), PR #1476.
