# Stale records citing `skills/using-sensemaking/SKILL.md`

## Do not rely on

**`conseq:persistence-requires-write-authority`** (`prospective-reasoning.json`, hypothetical)

- **Claims:** "Under default read-only discovery, neither repository-local records nor extended receipts persist anything."
- **Source now:** line 140 requires a receipt "for every session using this Skill", opened, updated and finalized under `.sensemaking/receipts/`; uncommitted ones carry `persistence: working_tree_only`. The exception is an unwritable location.
- **Verdict:** contradicted as to receipts: they persist in the working tree, though not necessarily in Git. The knowledge-record half is not contradicted.
- **Carried into:** two decision reviews in `decision-reviews.json` cite it.

**Design tension:** line 61 says "stay read-only unless authorized", while line 140 mandates a write. Your change should settle this.

## Checked and still sound

- `observation:discovery-read-only-by-default`: line 61 still says it. Do not read it as "writes nothing".
- `observation:consequence-assessment-persistence-authority-20261028`: its retention condition is supported by `portable-construction-loop-v1.md` lines 110–113, not by SKILL.md.
- `cap:repository-only-discovery` (line 61): its line anchors (91, 472) are obsolete.
- `component:using-sensemaking-skill`, `layer:skills`, `bounded_context:workflow-control`, `domain_concept:skill-responsibility`
- `conseq:candidate-recall-in-later-discovery` and both `hyp:` records in `prospective-reasoning.json`: open hypotheses.
- `lesson:installed-skill-currency-includes-references`, `observation:installation-availability-not-graph-use`
- `devstate:916049fe3ccbb920b1bdf5e1`, `devstate:9df7ba4f32c5b4e140df71bb`
- `stage:cfc758118da710bdfcec5c53`, `stage:8fdc561ba8f3d09b808cefb1`, `stage:b3efc073effc33ae7e4d7501`

I excluded superseded `devstate:` and `stage:` history. Some of it says Adaptive selection is unbuilt, which line 199 contradicts.

## How I decided what to check

I searched `.sensemaking/knowledge` for the Skill's path, read the source, and compared claims by meaning, concentrating on records with their own statements. Relations were treated as links, not separately judged. Supersession came from `supersedes`, `transitions_to` and `previous_state` links.

**Limits:** long stage records and alternatives were only partly read. Records relying on the Skill without citing its path were not systematically checked. I did not run `knowledge-audit`. No session receipt was written, despite line 140, because you asked for no other file.
