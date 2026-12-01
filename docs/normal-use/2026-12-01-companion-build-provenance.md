# Actual companion build provenance — wheel-only receiving-agent context

Date: 2026-12-01. Baseline #1181 merge
`4bfb2d2f6ef37dabae29080455202c982dc65f2f`; implementation #1182 merge
`c6bc18a80c6065f9a208dbef3fc8507a9684fa09`. [Decision](../../artifacts/history/2026-12-01-generative-companion-build-provenance.md).
The implementation's candidate and canonical Git tree are identical:
`abb044d300483d534ec2bc1557403e53daf9e61d`.

[Actual execution-only run 46767909047](https://github.com/ThorStarlord/sensemaking-skills/actions/runs/46767909047),
job 143073452138, PASS. Observer commit
`f0f2fd0a4a7dd656253c6ce3c196ebc8a9ad26df` is on the isolated
`claude/actual-companion-build-provenance-20261201` branch, not a canonical
workflow change. Two exact source checkouts were used to build and install
real wheels into separate environments. They have identical committed
Skill root trees; the target repository was the same BASE checkout. Both
entry comparisons matched their own v1 build witness and the complete
packaged Skill tree. The two actual nominated Skills were
strategic-repository-analysis and repository-semantic-steward.

| Actual comparison | Baseline or contrast | Candidate result |
| --- | --- | --- |
| Wheel-only requested source | Both companions NOT_ESTABLISHED | Both MATCHES_BUILD_RECORDED_PACKAGE_MEMBER; each captured tree ID equals its exact committed source tree and each file digest equals the corresponding baseline digest |
| Entry projection and alias | Ordinary entry-only candidate handoff | Same entry result when optional witness map removed; default has no companion field; analyze companion rows equal |
| Wrong requested build ref | Same Skill bytes in different historical build | DIFFERENT_BUILD_REF, both member claims NOT_ESTABLISHED |
| Actual entrypoint-profile install | Package source | Both installed companions match build-recorded member IDs |
| Historical installed file | One actual reference reverted to pre-frontier `9b316848cf7497823963d0dbc87ca86553639de8` | Affected companion differs, second still matches |
| Equal-byte nested file link | Actual installed reference bytes at another temporary path | Affected companion NOT_ASSESSED, second still matches; forced preview returns failure and preserves link/target bytes |
| Unrelated package drift | Different actual historical bytes in non-nominated companion | Entry still matches, full package DIFFERS, no captured member witness admitted for otherwise unchanged nominated companion |
| Explicit actual local Git source | Available source checkout | Both MATCHES_COMMITTED_TREE; local Git precedence preserved |

Both source worktrees were clean. Prompt, JSON and Markdown report the
nominations; no automatic analysis, native loading or authority was
established. The historical substitutions and link are controlled changes
to actual isolated installed/packaged files, not spontaneous incidents.
This is a real CLI and distribution comparison, not a user or agent
cognition experiment. The package-root traversal computes the member IDs
as part of the existing root check, with no separate full-root traversal
per nominated member by source construction. No measured time, token,
total-cost, concurrency, hard-link, authentication or host loading claim.

At evidence reconciliation, #1182 canonical distribution
[46767788263](https://github.com/ThorStarlord/sensemaking-skills/actions/runs/46767788263)
PASS; canonical Product Validation 46767788127 IN_PROGRESS; PR-head
Semantic Context Re-entry 46767765874 IN_PROGRESS. Local unit/synthetic
tests NOT_RUN. Prior #1180 and #1181 canonical Product Validation and
distribution all passed. Retain the bounded observed capability; no
release or independent intellectual-development qualification follows.

Subsequent exact-run observation: canonical Product Validation [46767788127](https://github.com/ThorStarlord/sensemaking-skills/actions/runs/46767788127) and PR-head Semantic Context Re-entry [46767765874](https://github.com/ThorStarlord/sensemaking-skills/actions/runs/46767765874) both completed successfully. The historical at-reconciliation statuses above remain dated observations.
