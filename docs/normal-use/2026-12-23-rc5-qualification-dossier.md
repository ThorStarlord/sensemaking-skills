# 1.0.0-rc.5 Pre-Freeze Qualification Dossier (`HIST-002`)

- **Date:** 2026-12-23
- **Source baseline:** `sensemaking-skills` `main` at `cb5f7ed` (`1.0.0rc5.dev0`, status `development`)
- **Predecessor provenance:** Integrated RC4 `9ab42ee1248358bc9bf04d9f68fb49bbf1b2d776` (immutable; no RC4 qualification transfers to post-RC4 bytes)
- **Qualification status:** **Pre-freeze dossier complete; exact-head freeze and publication await owner release authorization, wheel/sdist SHA-256 digests, and hosted exact-head CI.**

---

## 1. Executive Summary

Between PR #1450 (`ec7de9d`) and PR #1463 (`cb5f7ed`), the `1.0.0rc5.dev0` development line delivered and evaluated three connected capabilities:

1. **Living Developmental Responsibility Register (`GDA-001`, `GDA-002`):** First-class durable store (`.sensemaking/register/developmental-responsibilities.json`), `semantic responsibility-render` and `semantic responsibility-query`, unified 3-surface drift checking in `development_brief.py` (covering `.sensemaking/knowledge/`, `.sensemaking/register/`, `docs/development-brief.md`, and all four `docs/forward/*.md` views), and integration with the Build Loop and Development Strategy Review.
2. **Closed Backward Nested Feedback Loop (`GDA-003`, `GDA-009`):** `semantic responsibility-impact` traces realized construction/verification outcomes back to upstream Forward stages and open responsibilities without automatic mutation. Verified via a 3-case fresh-agent behavioral test (3/3 PASS, 0 false reopenings) in `docs/normal-use/2026-12-23-backward-feedback-behavioral-test.md`.
3. **Two-Repository Multi-Cycle External Evidence (`GDA-004`, `GDA-005`, `GDA-011`, `GDA-013`, `GDA-014`, `GDA-015`):** Three paired Sensemaking-vs-Ordinary two-cycle trials across two unrelated external repositories (`ThorStarlord/ohmygame` at `ee6753bc` and `ThorStarlord/deepseek-harness` at `db0821af`), including an **Open-Outcome + Contradiction-and-Pivot** trial that directly exercised the nested backward feedback loop.

---

## 2. Synthesized External Trial Evidence (Two Independent Repositories)

| Trial | Target Repository & Revision | Protocol Type | Sensemaking Arm | Ordinary Practice Arm | Primary Lesson |
| --- | --- | --- | --- | --- | --- |
| **Horizon 2 Repo #1** ([results](2026-12-23-horizon2-ohmygame-results.md)) | `ThorStarlord/ohmygame` (`ee6753bc`) | 2-cycle additive feature + continuation | `exp/h2-sensemaking` (~48 tool calls, tests green) | `exp/h2-ordinary` (~41 tool calls, tests green) | Functional tie; Ordinary slightly leaner on additive work in a well-structured repo. |
| **Horizon 2 Repo #2** ([results](2026-12-23-horizon2-dsh-results.md)) | `ThorStarlord/deepseek-harness` (`db0821af`) | 2-cycle + cross-project pattern transfer | `exp/h2-dsh-sensemaking` (95/95 pytest, ~34 tool calls) | `exp/h2-dsh-ordinary` (tests green, ~46 tool calls) | Concrete cross-project transfer (`GDA-013`: OhMyGame compatibility-safe checkpoint + offline recovery → DSH Python SDK `continuity.py`) with ~26% fewer tool calls. |
| **Contradiction & Pivot** ([results](2026-12-23-ohmygame-contradiction-pivot-results.md)) | `ThorStarlord/ohmygame` (`ee6753bc`) | Open Cycle 1 outcome + contradictory Cycle 2 signal | `exp/pivot-sensemaking` (12/12 vitest, ~40 calls, +1110 LOC, explicit falsification/rival continuity) | `exp/pivot-ordinary` (25/25 vitest, ~47 calls, +261/-7 LOC, retired Cycle 1 code, live `PlaytestOverlay` UI wiring) | Functional tie with distinct tradeoffs: Sensemaking won on tool-call economy and falsification/rival continuity; Ordinary won on retiring obsolete code, diff minimalism, and live UI wiring. |

### Methodological Lesson Captured
Additive, pre-scoped Cycle 2 prompts under-test the nested feedback loop. Genuine evaluation of developmental continuity requires **open beneficiary outcomes** in Cycle 1 paired with **contradictory reality signals** in Cycle 2 (recorded in `skills/using-sensemaking/references/developmental-feedback.md`, PR #1462).

### Product Design Implication
Across all three external trials, Ordinary Practice proved to be a strong, leaner rival on well-structured repositories with clear `AGENTS.md` rules. **Sensemaking continuity must therefore remain lightweight and opt-in**—never mandatory ceremony—earning its keep where cross-cycle falsification, rival-hypothesis preservation, or cross-project pattern transfer actually matter.

---

## 3. Honest Claim Boundaries (What Is and Is Not Claimed)

| Claim Area | Status | Evidence & Explicit Ceiling |
| --- | --- | --- |
| **Responsibility Register & 3-Surface Sync (`GDA-001`, `GDA-002`)** | **Demonstrated** | Shipped in PRs #1450–#1456; `development_brief.py` unifies all 3 surfaces and 4 Forward views (`BRIEF_EXIT=0`, `responsibility-render --check` PASS). |
| **Backward Nested Feedback Loop (`GDA-003`, `GDA-009`)** | **Demonstrated** | Shipped in PR #1457; 3/3 fresh-agent behavioral test PASS with 0 false reopenings (PR #1458); exercised under real contradiction in PR #1463. |
| **Cross-Project Transfer (`GDA-013`)** | **Exercised** | Concrete transfer from OhMyGame to DeepSeek Harness (`exp/h2-dsh-sensemaking`). Held below `fulfilled` pending uncoached transfer outside a trial protocol. |
| **Independent Adoption (`GDA-014`)** | **Exercised** | Exercised on two independent external repositories (`ohmygame`, `deepseek-harness`). Held below `fulfilled` pending fully uncoached cold-start setup without protocol prompts. |
| **Cumulative Developmental Agency (`GDA-015`)** | **Exercised** | Multi-cycle evidence across two independent repos including contradiction-and-pivot. Held below `fulfilled` pending longitudinal uncoached real-world cycles. |
| **Human / Creative Receiving Preference (`GDA-012`)** | **Blocked / Not Claimed** | Zero human/author observations recorded; agent trials never substitute for human preference. |
| **Final `1.0.0rc5` Candidate Freeze & Publication** | **Pending Owner Authorization** | `validate-release-readiness.py` currently returns `BLOCKED` by design until exact-head freeze, wheel/sdist SHA-256 digests, and owner release sign-off. |

---

## 4. Owner Freeze & Release Cut Procedure (When Ready)

When the release owner decides to freeze and cut `1.0.0rc5` from `main`:

1. **Bump version & changelog date:**
   - Update `pyproject.toml`: `version = "1.0.0rc5"` (from `1.0.0rc5.dev0`).
   - Update `CHANGELOG.md`: replace `## [1.0.0-rc.5] - UNRELEASED` with the release date.
   - Update `docs/release-v1.0-checklist.md` with the exact freeze commit SHA, tree SHA, and hosted CI run IDs.
2. **Build & hash distributions from the exact release head:**
   ```bash
   python3 -m build
   twine check dist/*
   sha256sum dist/*
   ```
3. **Run the authoritative readiness gate:**
   ```bash
   PYTHONPATH=src python3 scripts/validate-release-readiness.py --repo-root .
   ```
4. **Tag & publish (only with explicit owner release authorization):**
   ```bash
   git tag -a v1.0.0rc5 -m "Release 1.0.0rc5"
   git push origin v1.0.0rc5
   ```
