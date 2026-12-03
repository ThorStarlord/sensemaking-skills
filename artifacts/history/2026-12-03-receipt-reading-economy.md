# Receipt reading economy — fresh receiving runs (2026-12-03)

**Source:** PR #1234 (merged as f8dd4afc) split the receipt reference's lifecycle table and minimal example into `skills/using-sensemaking/references/session-receipt-template-v1.md`. The owner-ratified obligation (`[owner: 2026-10-27]`) and all validator rules are unchanged.

**Task used for every run:** one narrow README edit in a scratch repository, then open and finalize a session receipt and validate it with `scripts/validate-receipt.py`. Scratch repositories were outside any checkout; no receipt is committed in this repository.

## Measured reads (self-reported by the receiving agents, approximate bytes)

| Run | Condition | Controller | Receipt material read | Total |
| --- | --- | --- | --- | --- |
| A1 | Baseline main (27582f89) | 16,074 whole | reference whole, 22,045 | ~38.1 KB |
| B1 | Pointer only | 16,354 whole | reference whole, 22,045 | ~38.4 KB |
| C1 | Split (template) | ~16,400 whole | template 3,350 + reference ranges ~8,700 (grep first) | ~28.5 KB |
| C2 | Split (template) | 16,416 whole | template 3,346 + reference ranges 4,322 + 2,873 | ~27.0 KB |

The two pointer-only observations show that a section pointer alone did not reduce the read: the file-read tool returned the whole reference unless a range was requested. The split file is short enough to read whole and removes the need to search the 22 KB reference for the common case.

## Validity observations (one run each; not a comparison)

- A1: valid after one correction. Its first attempt used the task's wording ("fixture-readme") as `target_repository`, which the validator rejects. Confound: the receiving task supplied that string.
- B1: first attempt failed with a YAML parse error from an unquoted colon inside `responsibility`. Second attempt failed the same `target_repository` rule. Not corrected further.
- C1, C2: both failed the same `target_repository` rule first, then passed after one correction. Neither hit the colon error, but the template now states the quoting rule, so this is not evidence that it caused the difference.
- C1 and C2 both observed that `end_ref` needs the work commit before the receipt commit. The template now states that order.

## Not established

- Whether agents open the receipt at session start. Two of four runs wrote it once, at the end.
- Whether the byte counts reflect tool telemetry. They are the agents' own reports.
- Any effect of the reasoning-check paragraph in the same controller on intellectual outcome. No comparison was run.
- The section 3 sentence "commit the receipt with (or as) the session's last change" is not fully consistent with the reference's commit-order rule. The template follows the reference. Not changed here.

## Claim ceiling

Measured: bytes read in four runs on one narrow task. Not measured: cognitive quality, time, or cost in tokens. The validator result is a shape check only.
