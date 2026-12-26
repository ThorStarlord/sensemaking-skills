# Sensemaking development

<!-- sensemaking:continuation -->
## Resume development

Working assessment. No new authority.

**Governing intent and limits.** Execute GDA-007 Living Knowledge compression cycle (supersede 5 lessons, revise 2) and fix developmental_knowledge.py:247 so compression_advised counts non-superseded lessons.

**Previously expected.** Living Knowledge had 14 lessons (13 non-superseded) with compression_advised permanently stuck at true because len(lessons) counted superseded lessons.

**Evidence and limits.** Independent DSR v7 reviewer (5f10c709d4bdedf22ff3f46afd4d40ac) identified the developmental_knowledge.py:247 bug and proposed superseding Lessons 5, 8, 9, 10, 12 and revising Lessons 13, 14.

**What changed and why.** Fixed developmental_knowledge.py:247 (+ unit test), superseded Lessons 5, 8, 9, 10, 12, revised Lessons 13, 14, updated docs/subsystems/README.md for PR #1502, and refreshed docs/development-brief.md.

**Alternative and reopening condition.** Keeping all 14 lessons active/revised was rejected to prevent signal dilution and fulfill GDA-007 compression cycle.

**Next use and recovery.** Merge PR #1503 once CI is green; run Pre-1.0.0 GA Qualification & Release-Readiness Audit next.

**Prediction, comparison and reversal.** semantic continuity-status --repo . --json (overall_clean=True, compression_advised=False) and pytest tests/test_developmental_knowledge.py tests/test_continuity_status.py.

### Recheck before continuing

- [docs/adaptive-stage-selection.md](adaptive-stage-selection.md) · `adaptive:63966f741cc0bf3f9ea8f6aa` <!-- sha256 914edb6d8086643fa81ddde020428e1d2d7057987d8ae0ddd4bbca1cf7bec7f5 -->
- [docs/developmental-history.md](developmental-history.md) <!-- sha256 2739b19b9d6f258dc6417d33de043da2b359201bf0044f67ccb3a573984f45bc -->
- [docs/developmental-knowledge.md](developmental-knowledge.md) <!-- sha256 1181e446bf016e37fab14231e31f799b702cb2ea539cbba8908243410fd65849 -->
- [docs/developmental-responsibilities.md](developmental-responsibilities.md) <!-- sha256 c390bb656e44d65281feb853fcb7f767dc40296c45ee484c24a66019e73a977f -->
- [docs/forward/development-roadmap.md](forward/development-roadmap.md) · `stage:dd004e6097dc814dcc6686ca` <!-- sha256 4d1694e38f9cc2ab8ef98b225fe2956b8ed2812bb1d791c2b088166d07e228d2 -->
- [docs/forward/product-architecture.md](forward/product-architecture.md) · `stage:11c85485d166897a789baeb2` <!-- sha256 28570184596c4dc4b42d103c8e6eedfe7b981c10620dbc79611cdbd36a22e292 -->
- [docs/forward/product-definition.md](forward/product-definition.md) · `stage:f6f9d383846a5efdbab900c4` <!-- sha256 07cb4b807781b1742d70940ca4ff1205ba0d19857d76d55532e25880a9134ee5 -->
- [docs/forward/product-design.md](forward/product-design.md) · `stage:707f23b5ebadeb8565f08c5f` <!-- sha256 d7a066549fde09c63e9ad16a8feb6e824be982eb71632c32a8dbbe9e63ec768d -->
- [docs/owner-decision-brief.md](owner-decision-brief.md) <!-- sha256 890187ccd0ff4ef273355e953da3b140061adede71eda8e6cda5e13149507dee -->
- [docs/subsystems/README.md](subsystems/README.md) <!-- sha256 5263677d9b9cd19d6d3e950482b3b847692ca94e1788004013a35e619b8a840e -->
- [src/sensemaking_skills/semantic_architecture/developmental_knowledge.py](../src/sensemaking_skills/semantic_architecture/developmental_knowledge.py) <!-- sha256 07edeebc72628371338a49674e2d9aaa71e4362730b2b1ae097d545cc689c012 -->
<!-- evidence-index cb49b0af6c00139a99a0a9c30554f8292a65d01d68c4c22d9e0e23dc9e805fac -->
<!-- /sensemaking:continuation -->

## Historical archive

The December 22, 2026 Auteur-era brief (283 lines) is preserved verbatim in [2026-12-22-auteur-era-development-brief-archive.md](normal-use/2026-12-22-auteur-era-development-brief-archive.md).
