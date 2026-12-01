# Actual recoverable derived-cache refresh

[Actual run 46699683224](https://github.com/ThorStarlord/sensemaking-skills/actions/runs/46699683224),
job 142829394659, PASS. Implementation 26d926ead113eb31164efa1d51d233dcd402dc2d;
fixed actual source and target 5731633e03f4e9a93477642560c1e7ada4633f09.
The public workspace-query explanation of cap:semantic-queries used
isolated actual 3,960,832-byte caches. An OS write limit during explicit
refresh left the legacy cache without its previous bytes and forced
the next query to build; the new cache preserved its exact old bytes
and the next complete warm payload was unchanged. Both original cold
and warm results and successful refresh results matched across
implementations except the isolated cache path. Explicit corruption
of a disposable derived cache was repaired by a successful refresh;
a real SQLite rollback journal caused refusal without changing the
journal or database bytes. Staging cleaned and three source/target
checkouts remained clean. #1168 all canonical workflows passed:
46699547713, 46699548420, 46699547827.

Retain the scoped operational capability, not persistent trust, a
concurrency or durability claim, or independent cognitive improvement.
Local unit/synthetic tests NOT_RUN; no release. The separately merged
#1169 owner-endorsed Skill System intellectual-development documentation
is retained without modification.
