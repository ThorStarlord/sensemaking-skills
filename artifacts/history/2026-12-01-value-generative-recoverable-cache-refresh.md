# Epic IV — Mission II: recoverable derived-cache refresh

Source 5731633e03f4e9a93477642560c1e7ada4633f09. PATH-1 and ADR 0038 unchanged. Actual recoverable
installation evidence [46698981429](https://github.com/ThorStarlord/sensemaking-skills/actions/runs/46698981429)
shows why a failed replacement should not erase a previously usable
product object. The related workspace query implementation currently
unlinks the selected exact-commit derived SQLite file before explicit
--refresh rebuild. Rebuild error leaves no previously usable index
at that path. A cache can be recreated, but a returning query may
have to repeat the build. Source-grounded hypothesis, not a user incident.

The objects differ: installation may contain valuable prior bytes;
derived cache is disposable and never authority. A: keep existing
rebuild and advise another private cache (viable, but discards prior
usable derived work). B: stage and verify one-file cache replacement
before publish, reuse verified snapshot admission; selected bounded
construction. C: locking/registry or automatic cross-cache repair,
unwarranted. Preserve ordinary warm/cold/refusal path and cache keys.
Additional checked read only on explicit refresh is intentional
integrity cost; canonical path still separately admitted. Refuse
SQLite sidecars and nonregular/linked destinations; no concurrency
or power-loss guarantee, private cache remains viable.

Actual discriminator: use actual old/new CLI against same clean
committed target and isolated cache roots. Warm a valid cache, invoke
--refresh under OS write limit (disable bytecode writes per actual
installation execution); verify old cache bytes or loss, warm query
behavior, ordinary successful retry and scoped payload equality with
only execution-specific cache paths excluded. Verify ordinary warm
path, isolated corrupted-cache refresh and refusal while an actual
SQLite sidecar is present. No shared or authoritative knowledge
mutation. No timing, Windows, concurrency or independent cognition
claim. Local unit/synthetic tests NOT_RUN.
