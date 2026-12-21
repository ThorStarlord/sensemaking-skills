# Records about `skills/using-sensemaking/SKILL.md` (checked at cd4bcedb)

## Do not rely on

**`conseq:persistence-requires-write-authority`** (hypothesis)
- **Claims:** "Under default read-only discovery, neither repository-local records nor extended receipts persist anything."
- **Source now:** line 140: "Create a session receipt for every session using this Skill" under `.sensemaking/receipts/`; line 48 opens it at the start. Only an unwritable location is excepted; uncommitted receipts are `working_tree_only`. Line 61 still says "stay read-only unless authorized".
- **Verdict:** contradicted for receipts: they are written, and line 68 has later sessions read them. They are not durable if uncommitted (`session-receipt-v1.md` lines 126-128). The records half still holds (`portable-construction-loop-v1.md` lines 111-113).

**For your change:** lines 61 and 140 never say whether the receipt is an exception to read-only. Settle that explicitly.

## Checked, still sound

- `observation:discovery-read-only-by-default`: line 61 (reworded). It does not mean "no writes".
- `hyp:discovery-sessions-can-persist-candidates`: still an unproven hypothesis; receipts grant no knowledge-edit authority.
- `hyp:target-sessions-consult-retained-candidates`, `conseq:candidate-recall-in-later-discovery`: hypotheses, not contradicted (lines 68, 70).
- `observation:consequence-assessment-persistence-authority-20261028`: holds for records only, not receipts.
- `cap:repository-only-discovery` (line 61)
- `component:using-sensemaking-skill` (lines 8, 21)
- `bounded_context:workflow-control`, `domain_concept:skill-responsibility` (line 101)
- `layer:skills`, `lesson:installed-skill-currency-includes-references`, `observation:installation-availability-not-graph-use` (lines 67, 148; runtime and probe claims not re-tested)
- `devstate:916049fe3ccbb920b1bdf5e1`, `devstate:9df7ba4f32c5b4e140df71bb`, and `stage:` `0040a69c580c299d4f6b0689`, `1fb2fc3037f3c4e895cd02b6`, `1fd707e49cb2ab5dfad9ab0c`, `5d265ba215f7dedac6cca5d8`, `8fdc561ba8f3d09b808cefb1`, `bddb12bf366b1ab9805cdf46`, `cfc758118da710bdfcec5c53`: cited text intact; no contradiction seen.

## How I decided

`semantic knowledge-recheck --path` listed 22 records (6 anchor lost, 7 source changed, 9 intact). Those statuses compare bytes, so I judged claims against today's file. For the 9 intact ones I read only the CLI's truncated statements (a few in fuller form), so that check is shallower.

I also searched for relations (`rel:`), which that list did not include. None I found needs rejecting, though `rel:repository-only-discovery-serves-cognitive-goal` gets little support from this file. The search could miss some, and I judged them from their endpoints.

No session receipt was written, despite line 140, because you asked for no other file.
