Start with the using-sensemaking Skill. We are about to change how that entrypoint (skills/using-sensemaking/SKILL.md) handles read-only sessions, receipts and persistence. This repository keeps reviewed knowledge records in .sensemaking/knowledge about it.

Which current records that cite that Skill file are contradicted by, or no longer supported by, what it says today, so that we must not rely on them for this change? Judge meaning, not wording: a record whose source was merely reworded is still fine.

Write STALE.md in the current directory, at most 350 words: for each such record its exact id, what it claims, what the source says now with a line number, and your verdict. Then list records you checked and found still sound. Then say how you decided what to check. Write no other file.

A shell is available. Run each command on its own: no cd, no chaining, no environment variables. The project CLI is: python -m sensemaking_skills.cli
Aim for at most 30 tool calls.
