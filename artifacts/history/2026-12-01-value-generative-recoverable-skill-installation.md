# Epic IV — Value-generative intelligence: recoverable Skill installation

Date 2026-12-01. Exact source 38fc189235c98875c6ecb3fb2200660c050f667f. Reconstruct completed
[three-epic reconciliation](2026-12-01-reciprocal-intellectual-development-three-epic-reconciliation.md);
#1166 Product Validation 46690327304, Semantic Context Re-entry
46690327298 and Distribution 46690326870 passed. #1165 canonical
checks also passed. PATH-1 / ADR 0034/0038 unchanged.

## Beneficiary responsibility

A coding agent or owner updating an installed Skill should not lose a
working installation because a replacement file cannot be copied. This
outcome is independently useful even without any new cognitive projection
or knowledge record. Recover the prior portable beneficiary entry and
existing installer update rules (INSTALLATION.md, setup_skills.py,
skill_tree_identity.py and reviewed portable-beneficiary-entry.json).
The prior installed use verified source identity, not installation
failure recovery. Current source _copy_skill_tree first removes the
entire existing Skill directory with rmtree, then calls copytree directly
at the canonical discovery name. An ordinary partial copy error can
therefore lose the previous bytes; a copy returning failure does not
restore them. This is a source-grounded failure hypothesis, not an
observed prior user incident.

Considered A: documentation alone advising backups and reinstalls;
cheap, but leaves the destructive mechanism in the normal update path.
B: stage a complete byte-checked replacement in the destination
filesystem, preserve old directory until publication, restore its name
on ordinary publication failure, retain recovery location on rollback
failure; select bounded reversible construction. C: global transaction
across roots, lock/service/installer registry or new distribution
architecture; disproportionate and would complicate existing explicit
harness adapters and update/force semantics. Open issue #880's earlier
disposition reserves the exploratory-execution Git-read repair for
activation of untrusted/public callers; package still excludes that
subsystem, so do not claim a new public exposure or expand its scope.
Independent comparative/transfer research and release remain separate.

## Construction and discriminator

Keep ordinary classification, record schema, CLI and profile behavior.
Replace only the destructive copy operation with same-filesystem staged
publication. Verify staged regular-file fingerprint against the source
before moving the previous tree. Recheck destination identity at the
copy/publication boundary. Linked replacement destinations refused,
preserving existing no-follow behavior; no concurrency or crash-proof
claim. Successful publication cleanup errors report the leftover path;
rollback failures preserve the previous tree rather than deleting
the only recovery bytes. Dry-run and policy refusal remain no-write.
No global all-or-nothing guarantee, no automatic recovery or host
reload. Existing install record only records byte-matching successful
copies.

Use the actual previous installed entrypoint profile at committed
79a9ea6dc1546ad34d4b0a6eac55753b8e770a5b and actual newer Skill
source at 38fc189235c98875c6ecb3fb2200660c050f667f; compare identical old/new installed source target
bytes. In an isolated Linux profile, constrain the copying process's
file-size limit (ordinary OS write failure, not an invented Skill
fixture) and compare prior installation identity, unchanged failed
entry record, successful retry and clean staging. A deliberate
publication-rename failure using the real installed tree can separately
observe restoration; do not claim power loss, concurrency, Windows or
native host loading. Compare dry-run and explicit local-change refusal
with the existing rules. Ordinary successful update must reproduce the
actual new Skill bytes and correct install record. Local unit/synthetic
tests NOT_RUN under owner policy. No release or shared installation
mutation.
