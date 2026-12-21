# Records citing `skills/using-sensemaking/SKILL.md` (at cd4bcedb)

## Do not rely on

**`conseq:persistence-requires-write-authority`** (hypothetical)

- **Claims:** "Under default read-only discovery, neither repository-local records nor extended receipts persist anything."
- **Source now:** line 61 says "stay read-only unless authorized", but line 140 says "Create a session receipt for every session" under `.sensemaking/receipts/`; uncommitted ones are `working_tree_only`. Line 68 has later sessions read them.
- **Verdict:** **receipt half no longer supported as worded.** Do not read it as "read-only sessions write or retain no receipt". The records half holds. If "persist" means surviving the checkout, `references/session-receipt-v1.md:126-128` still supports it for receipts neither committed nor uploaded.

For your change: lines 61 and 140 do not say how receipt writing fits a read-only session.

## Checked, still sound (as to this file)

- `observation:discovery-read-only-by-default` (line 61; same meaning)
- `cap:repository-only-discovery` (lines 61, 144)
- `conseq:candidate-recall-in-later-discovery`, `hyp:target-sessions-consult-retained-candidates` (line 70; recall detail now in `portable-construction-loop-v1.md:93-95`; both remain untested)
- `hyp:discovery-sessions-can-persist-candidates`: an open assumption, not established; line 61 grants no such authority
- `observation:consequence-assessment-persistence-authority-20261028` (retention condition is at `portable-construction-loop-v1.md:110-113`)
- `component:using-sensemaking-skill`, `bounded_context:workflow-control`, `domain_concept:skill-responsibility`, `layer:skills`
- `lesson:installed-skill-currency-includes-references`, `observation:installation-availability-not-graph-use` (other cited files not assessed)
- `devstate:916049fe…`, `devstate:9df7ba4f…`, `stage:0040…`, `1fb2…`, `1fd7…`, `5d26…`, `8fdc…`, `bddb…`, `cfc7…` (judged from truncated text; several read as alternatives, not assertions)
- Links: `rel:adaptive-metareasoning-implemented-by-entrypoint`, `rel:repository-only-discovery-implemented-by-entrypoint`, `rel:repository-only-discovery-serves-cognitive-goal`

## How I decided what to check

`semantic knowledge-recheck --path` listed 22 current citing records: 6 lost anchors, 7 changed source, 9 intact. I compared their claims with today's file, since byte status says nothing about truth. The tool's list is my boundary: other relation links citing the file were not individually checked, and I did not independently verify the list is complete.
