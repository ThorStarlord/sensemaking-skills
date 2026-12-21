# Stale records citing `skills/using-sensemaking/SKILL.md`

## Do not rely

**`conseq:persistence-requires-write-authority`** (hypothesis)
- Claims: "Under default read-only discovery, neither repository-local records nor extended receipts persist anything."
- Source now: line 140 requires a receipt for **every** session, finalized under `.sensemaking/receipts/`; uncommitted ones stay as `working_tree_only`. Line 61 still says read-only unless authorized.
- Verdict: **no longer supported as written.** Read-only sessions do leave a receipt. The narrower point survives: no Git-durable persistence without authority.

**`observation:consequence-assessment-persistence-authority-20261028`**
- Claims: candidate retention is conditioned on knowledge-edit and commit authority. Its `claim_ceiling` adds that the rules "constrain read-only discovery to persist nothing".
- Source now: line 140, as above.
- Verdict: **partly stale.** Reject the "persist nothing" wording; the statement itself stands.

`rel:persistence-premise-read-only`, `rel:persistence-challenges-assumption` and the `references` links to these two records are links only; don't use them to carry "persist nothing" forward.

## Checked, still sound

- `observation:discovery-read-only-by-default` (line 61; not "writes nothing", given line 140)
- `hyp:discovery-sessions-can-persist-candidates`, `hyp:target-sessions-consult-retained-candidates`, `conseq:candidate-recall-in-later-discovery` (open hypotheses)
- `observation:consequence-assessment-candidate-recall-20261028`
- `cap:repository-only-discovery` and its `rel:` links
- `component:using-sensemaking-skill`, `layer:skills`, `bounded_context:workflow-control`
- `domain_concept:skill-responsibility`, `rel:skill-not-responsibility`, `rel:responsibility-context`
- `rel:adaptive-metareasoning-implemented-by-entrypoint`
- `lesson:installed-skill-currency-includes-references`, `observation:installation-availability-not-graph-use`
- `devstate:916049fe3ccbb920b1bdf5e1`, `devstate:9df7ba4f32c5b4e140df71bb`
- `stage:cfc758118da710bdfcec5c53`, `stage:8fdc561ba8f3d09b808cefb1`, `stage:bddb12bf366b1ab9805cdf46`, `stage:5d265ba215f7dedac6cca5d8`, `stage:1fb2fc3037f3c4e895cd02b6` (quoted sentences remain, lines 8 and 175)

Several line pins (76, 87, 151, 472) no longer point at the relevant text; that alone isn't staleness.

## How I decided

I searched `.sensemaking/knowledge` for the path (107 occurrences, 10 files), read the Skill, and compared meaning, concentrating on read-only, receipts and persistence. Superseded developmental and stage records were excluded as not current.

Limits: long records were partly read through excerpts; supersession was traced by search, not an index query; quote hashes and `knowledge-audit` were not run; most other cited sources were not rechecked.
