# Auteur live validation: two Forward/Adaptive cycles (2026-12-19)

**Standing:** agent-authored validation note on external target repository #2.
Its typed counterpart is the developmental state `auteur-forward-adaptive-live-cycles`.
The note cites merged Auteur commits. It is not independent beneficiary evidence.

## What ran

- [Auteur PR #864](https://github.com/ThorStarlord/auteur/pull/864), merged as
  `667572b734353dc288d954b0b3cc78f5ba614b91`. Cycle 1 ran the packaged
  Forward chain (Stages 1-5), three fresh-context reviews and an owner
  resolution, then Adaptive selection `execute / construction` for a bounded
  Studio-to-Project Chapter 1 bridge.
- [Auteur PR #865](https://github.com/ThorStarlord/auteur/pull/865), merged as
  `96b8ec46211d5d658fde9af37175cbb7550d2c9c`. Cycle 2 built that bridge with
  provenance and acceptance freshness. The first independent review blocked it
  on a High and a Medium defect. The repair passed a second review. Adaptive #2
  selected `execute / verification`.

These are the first real product/feature validation cycles that the current
Forward roadmap named as the next milestone. They show that the chain and the
selector can drive two bounded cycles on another repository, and that review
catches real defects there. They do not show comparative benefit, transfer to
other repositories or owner experience quality.

## Honest CI baseline

Auteur hosted CI was **not green** at merge. Five pre-existing issues were reported:
two known baseline test failures
(`tests/test_beginner_premise_to_chapter2_simulation.py`,
`tests/test_beginner_synthetic_walkthrough_claims.py`) and three tests that import
Playwright at collection while the optional L1 job does not install it, so L1
failed during collection. Auteur merged under its known-baseline policy.

## Friction log dispositions (fixed in sensemaking-skills)

| Item | Disposition |
| --- | --- |
| #10 pack bloat | Relations no longer copy the subject's full evidence list; `semantic continuity-compact` migrates packs. Auteur's packs at `96b8ec46`, measured read-only: forward-stages 486,544 -> 304,208 bytes, 12,803 -> 8,005 B/claim. |
| #11 downstream devstate blocks handoff | `forward-render` ignores `build`/`verification` records when it checks what a later stage must consume. |
| #7 sticky Adaptive identity | A superseding `adaptive_selection` may take a new `object_id`; lineage is kept. |
| #1-#3 CLI/Skill skew, shared global root | `sensemaking-skills skill-compat` fails loudly with reinstall/upgrade commands; README explains user versus project roots. |
| #4 broken installed links | Skill links resolve inside `entrypoint` and `full` installs; a test installs both profiles externally. |
| #5 `adaptive-context` discoverability | Running it as a command prints the `knowledge-query --operation adaptive-context --complete` form. |
| #6 projection label churn | CHANGELOG explains `Pinned original sources` -> `Pinned sources` and related format changes. |

`ThorStarlord/auteur` was not modified by this work.
