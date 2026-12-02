# scripts/execution_infra — governed campaign execution (Phase 6 correction)

**Approach B.** The first Phase 6 attempt treated the production verifier,
provider adapter, and runner as "external infrastructure" versioned
separately from the campaign configuration, with digests recorded only
*after* execution. An independent exact-head review (PR #129,
`PR_129_REQUEST_CHANGES`) showed that was wrong: those modules decide the
prompt, the provider, target access, tools, settings, the validator, and
output interpretation — every one of them an execution-relevant input.
Per ADR 0023 §5, a configuration is *the frozen, hashable set of every
execution-relevant input*; recording a digest after the run is
auditability, not prior human authorization.

The correction moves the real execution path INTO the pinned framework:

| Concern | Resolution |
|---|---|
| Provider call gated | `campaign_accounting.permit.ProviderPermit` — a one-shot, registry-backed permit issued by the Phase 4 durable boundary **after** the durable `INVOKED` transition and consumed atomically before provider entry. `exploratory_execution.ClaudeProvider.__call__` refuses — **before importing `claude_agent_sdk`** — any call without a genuine, consumed, attempt-bound permit. |
| Approval provenance | `exploratory_execution.ProductionSignedCommitVerifier` binds: trusted repository (normalized origin), governed protected branch (`refs/remotes/origin/main`), `git verify-commit`, signer fingerprint registered in the **framework-governed** approver registry (`approver-registry.yaml`, part of the pinned tree) mapped to `claimed_approver_identity`, the signed commit's `approval.yaml` blob byte-identical to the operative approval, and signed-document `campaign_id`/`policy_digest`/identity/statement agreement. |
| Configuration binding | The runner constructs the verifier, provider, and validator from the pinned framework + validated configuration; the real campaign **rejects any injected component**. `ClaudeProvider` additionally verifies its own model/target/SHA/framework/artifact against the invocation context at call time. |
| Target integrity | `exploratory_execution.TargetCheckout` materializes the approved repository at the exact SHA, verified origin, Git-reported clean index/worktree, no nonignored untracked files, no declared or reported active submodules; re-verified before every attempt; the provider's `cwd` is the target checkout. |
| Filesystem contract | The provider has **no Write tool** (Read/Glob/Grep only), no ambient settings (`setting_sources=[]`), performs no artifact persistence, and creates no output paths. It returns `ProviderResponse(raw bytes, tokens, cost)`; the Phase 4 recorder preserves the raw request, raw output, artifact, and validation result. |
| Framework drift | `framework_tree_unchanged` checks exact pinned HEAD before and after guarded pin-to-worktree diff and clean porcelain status (including nonignored untracked files), with no path carve-out; checked pre-run and after every attempt. It is not an atomic raw-byte filesystem audit; the trusted Git configuration boundary remains. |
| Lifecycle | Clock re-read before every attempt; window re-checked per attempt; remaining slots derived from the ledger (resume-safe); mint failure after reservation → durable `ABORTED_BEFORE_INVOCATION` + stop. |
| Report | `build_execution_report` emits every Issue #122 field: authorized/reserved/invocation counts, every attempt ID and state, structural and substantive pass rates (pinned validator classification), failure categories, interrupted/aborted attempts, drift status, cost/token totals, per-attempt artifact paths, no-omission statement, and `EXPLORATORY_NOT_CANONICAL_EVIDENCE`. |

## Files

- `runner.py` — `GovernedCampaignRunner` (thin orchestrator) +
  `build_execution_report`. Refuses the real campaign on any injected
  component, any unpinned/unclean framework checkout, any unverified
  target, a closed window, or a missing approval file.
- The execution machinery itself lives in
  `src/sensemaking_skills/exploratory_execution/` and is bound by
  `framework_sha` (a normative configuration field and a policy allowlist
  member) **before** execution.

## Operational sequence

Two approval mechanisms exist; the validated approval's provenance
`mechanism` selects the verifier (ADR 0023 §12/§21/§21e).

### Coding-agent-native campaigns (EXP-0002): conversation approval

1. The agent presents the full campaign envelope (campaign id, digest,
   limits, prohibitions, window) in the active conversation; there must
   be exactly one pending campaign with an unchanged digest.
2. The human replies with a standalone `approve`. Nothing else counts.
3. The agent records `approval.md` in the package directory (the exact
   receipt contract; `approval_source: active_human_conversation`). The
   conversation is the authority; the file is an audit receipt, not
   independent proof of identity.
4. `prepare`/`finalize` validate the receipt against the exact campaign
   id, policy digest, attempt limit, concurrency, no-auto-merge rule,
   external-provider prohibition, classification, and window before
   every step. No GitHub comment, capture script, API token, or live
   comment revalidation is involved.
5. The complete execution report is delivered as a results PR and
   independently audited (Issue #122).

### Legacy (retained for historical campaigns only): GitHub issue-comment approval

1. The human posts ONE approval comment on the campaign's GitHub issue
   (exact grammar, see `capture_github_approval.py --help`); the agent
   never posts it.
2. The operator runs `capture_github_approval.py`, which transcribes the
   verified comment into the operative `approval.yaml`.
3. The runner corroborates the snapshot against the live GitHub API
   before the run and before every attempt.

### High-assurance legacy: signed-commit approval

1. The human approver supplies their real OpenPGP fingerprint (never
   invented by an agent; e.g. `gpg --fingerprint <key-id>` on the machine
   holding the signing key).
2. A framework governance PR registers
   `fingerprint -> claimed_approver_identity` in
   `src/sensemaking_skills/exploratory_execution/approver-registry.yaml`,
   is independently reviewed at its exact head, and is merged. The merge
   produces a NEW framework SHA.
3. The campaign package is re-pinned to that new SHA in a separate
   preparation revision, independently reviewed, and merged.
4. Only then does the human sign the operative `approval.yaml` against
   the new exact `policy_digest`: a signed commit on the governed
   protected ancestry whose signer fingerprint is the one registered in
   step 2, and whose `claimed_approver_identity` matches the registry
   mapping for that fingerprint.
5. An operator runs the campaign inside the new window:
   `GovernedCampaignRunner` with the real package, the pinned framework
   checkout, and the genuine `allowed_approver_identities`.

The registry cannot be updated "after pinning" and the old pin reused:
`framework_tree_unchanged` requires the pinned HEAD and Git-reported
clean index/worktree, including nonignored untracked paths. An ordinary
tracked registry edit changes the tree or the reported working state. Registration
must precede the final repin; approval must follow it.

No human approval, no provider call, and no campaign reservation are
created by this repository's code, CI, or tests.
