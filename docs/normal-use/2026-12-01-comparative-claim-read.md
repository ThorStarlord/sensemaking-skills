# Use-driven integrated intellectual development — Mission II returned evidence

Date: 2026-12-01. [Preconstruction decision](../../artifacts/history/2026-12-01-use-driven-comparative-claim-read.md).
BASE bfe4d7879bd2e93faa43d4204a05fc7e79e3c9a5. #1159 merged at
bbe05925a87af1e3c8b180aca9c5e7f4377c206b.

[Actual execution 46594305494](https://github.com/ThorStarlord/sensemaking-skills/actions/runs/46594305494)
passed (job 142459499489). Exact candidate A f2df721ee165b58daa30bf49ea59faa6a678c1bc,
candidate B 33df81c0c08d0d5d88a27576e6909250f973f586.
Five actual patch/case combinations across all three implementations,
ten equal complete candidate-to-baseline payload comparisons, four exact
candidate source pairs, syntax checks, and clean fixed target. Two claims:
3/2/1 full snapshot reads, 4023/2682/1341 processed rows for baseline/A/B.
Default: 1/1/1. Single claim: 2/2/2. An unavailable claim in the nominated
set preserved the complete prior payload and 3/2/1 counts. This measures
successful persisted snapshot verification, not total latency, cost or I/O.

Retain A. B is a real alternative with observed additional reduction, but
introduces rehearsal-specific coordination into ordinary review. Reconsider
if the remaining read is shown materially costly or an independently earned
shared consumer contract changes the tradeoff. No new method or strategy.

[Product Validation 46594534270](https://github.com/ThorStarlord/sensemaking-skills/actions/runs/46594534270)
and [Distribution 46594534288](https://github.com/ThorStarlord/sensemaking-skills/actions/runs/46594534288)
passed. [Semantic Context Re-entry 46594534282](https://github.com/ThorStarlord/sensemaking-skills/actions/runs/46594534282)
failed in Build and inspect the real committed graph (job 142460258549):
the exact enriched snapshot built and repeat digest matched (1034 claims,
1365 relations); the context query for knowledge_retrieval.py returned
truncated at its default 50-record bound. Earlier selected owner/decision/
history assertions passed before the completeness assertion. The failing
route is explicit-index context-for, not the modified patch-rehearsal path.
This failure does not establish the precise omitted envelope/category
counts, or prove that the same failure predates #1159.

The existing hosted complete-context check now explicitly requests the
maximum supported bound of 250 for its nominated paths, preserving ALL
owner, history, alternative, contract and nontruncation assertions. For
knowledge_retrieval.py and knowledge_store.py it also runs the original
default request and records actual envelope counts, enforcing default
limits and disclosed envelope omissions. No product default, index
integrity, verification job or release gate weakened. Re-entry correction
awaits actual hosted execution; if still incomplete, retain the failure
and diagnose it rather than suppressing the check.

Local unit/synthetic tests NOT_RUN. No independent cognitive benefit,
concurrent-writer, timing or release qualification. Mission III can
independently pursue prospective possibility realization at the existing
verified patch boundary without assuming re-entry qualification.
