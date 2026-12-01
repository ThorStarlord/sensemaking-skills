# Actual recoverable Skill installation — beneficiary outcome

[Corrected actual run 46698981429](https://github.com/ThorStarlord/sensemaking-skills/actions/runs/46698981429),
job 142826839269, PASS. Implementation 5731633e03f4e9a93477642560c1e7ada4633f09; baseline
38fc189235c98875c6ecb3fb2200660c050f667f; installed historical
79a9ea6dc1546ad34d4b0a6eac55753b8e770a5b. Real entrypoint profile,
actual changed Skill file references/developmental-trajectory-reasoning-v1.md,
30 entry files on both versions. Baseline and candidate intended Skill
source trees exactly match. Historical digest
4de2e35aafe200b95de302285725ae8583755dd03f6f3bf98e53f129585f7143,
replacement digest
7e46a07842ac5275619175651bde424fa7ffe82f5f362a253164b78d354a80a7.

Both real setup CLI processes used OS RLIMIT_FSIZE 4096 with SIGXFSZ
ignored, so an actual copy returned an ordinary error. Old installation
failed and retained only four matching historical files; new failure
preserved all 30, the exact failed entry record, and removed staging.
Initial run 46698844283 witnessed the same copy result but later retry
failed importing truncated Python bytecode written under the limit.
Execution-only correction 6fb6824b disabled bytecode writes for child
calls, preserving the actual source operands, file limit and assertions.

Corrected run also passed normal --update retry and new source digest/commit,
dry-run no write, deliberate local modification refused by --update and
then replaced with --force, controlled publication rename failure with
all old bytes restored, controlled rollback failure with old/new bytes
preserved at the reported path, manual restoration followed by successful
retry, and divergent linked replacement refusal with its external
target unchanged. Three source worktrees clean. Rename errors were
deliberately injected at the filesystem API boundary on actual installed
files; not spontaneous user incidents. #1167 Product Validation
46698666000 and Distribution 46698665868 passed. Local unit/synthetic
tests NOT_RUN. No profile transaction, concurrent-writer, power-loss,
native harness loading, Windows behavior or independent cognitive or
total-cost claim. Earlier partial provenance claims retain their ceiling.
