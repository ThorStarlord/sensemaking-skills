# Auteur live Forward/Adaptive cycles - evidence excerpt (2026-12-19)

Source: merged pull requests in ThorStarlord/auteur, read with `gh pr view` on 2026-12-19.

Auteur PR #864 merged as 667572b734353dc288d954b0b3cc78f5ba614b91: Forward/Adaptive Cycle 1 recorded Stages 1-5 and three fresh-context reviews, with Adaptive execute/construction for the Studio-to-Project Chapter 1 bridge.

Auteur PR #865 merged as 96b8ec46211d5d658fde9af37175cbb7550d2c9c: Cycle 2 implemented the bridge with provenance and acceptance freshness; an independent review blocked it, the repair passed a second review, and Adaptive #2 selected execute/verification.

The Auteur CI baseline at merge had five pre-existing issues: two known baseline test failures (test_beginner_premise_to_chapter2_simulation.py, test_beginner_synthetic_walkthrough_claims.py) and three tests that import playwright at collection while the optional L1 job does not install it, so hosted L1 failed at collection. These are not green-CI evidence.

Friction items reported by the cycles and addressed in sensemaking-skills: pack bloat (forward-stages.json 486,544 bytes for 38 claims), downstream development-state blocking Forward handoff, sticky adaptive selection identity, ambient CLI versus installed Skill skew (ed7deba5 versus 82ee4b92), broken installed relative links, adaptive-context discoverability and projection label churn.
