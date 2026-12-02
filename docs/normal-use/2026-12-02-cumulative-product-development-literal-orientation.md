# Cumulative product development — source discovery without materialization

December 2, 2026. BASE `67026d768ebfffb2adcd04a4d2ae1fa35252daba`. Ordinary construction under ADR 0038 and PATH-1; no product thesis change or additional intellectual Skill.

## Recover the actual development trajectory

[Demand-driven knowledge activation](2026-12-02-generative-architectural-development-demand-activation.md)
eliminated unnecessary initialization for selected source-only commands.
Its fixed-target comparison passed, but the canonical Semantic Context
Re-entry check failed because a retained assertion required the old
CLI-to-builder helper import. PR #1226 repaired that assertion against
the actual new and remaining legacy routes without disabling the lane.
Its exact-head Product Validation (46850067766), Semantic Context
Re-entry (46850067694), and Distribution (46850067814) all passed.

The remaining user task is first-visit source discovery. The existing
workspace-orient command only projects tracked names, but imports the
index implementation and materializes a temporary checkout on dirty or
off-ref workspaces. Both choices were useful for its original
checkout-backed evidence contract. Neither is necessary for a narrower
literal committed-name inquiry.

Three alternatives were considered: retain manual Git inspection and
the existing command unchanged; silently replace the default checkout
contract; or separate orientation from index ownership and let the
agent explicitly choose the evidence needed. Select the third. An
agent who needs checked-out source or dirty-state disclosure should
retain the existing default. An agent who needs committed names alone
should not be forced to acquire those stronger operands.

## Retained implementation

- Move the existing orientation operation into workspace_orientation,
  preserving the old workspace_knowledge import as a compatibility
  alias. Both ordinary and literal modes now invoke orientation
  without activating the index implementation.
- Reuse the same repository label derivation and source-access
  helpers; move the label helpers to source_access and preserve the
  previous workspace import names. Labels remain unverified.
- Add explicit --literal-tree to workspace-orient. Resolve the
  revision without Git replace objects, enumerate literal commit leaf
  names, and feed the existing bounded orientation projection. No
  file contents, working-tree status or checkout are required.
  Disclose literal_commit_tree and NOT_ASSESSED workspace status.
- Keep existing checkout-backed behavior, name projection, snapshot
  schema and index build/verification contracts unchanged. This is
  an opt-in alternative to acquisition, not a new source authority.

## Actual fixed-target comparison

[Corrected hosted inquiry 46850505472](https://github.com/ThorStarlord/sensemaking-skills/actions/runs/46850505472),
[job 143353682235](https://github.com/ThorStarlord/sensemaking-skills/actions/runs/46850505472/job/143353682235)
completed successfully. Exact candidate `226f3ebbb97d578ae0d921d7168bb64e310f97d1`.
Execution-only workflow commit `5527b3b7dcf5309a76db784b610129c38def11de`.
The initial run 46850437669 also reported success, but its baseline
code and disposable target shared a checkout. A deliberate historical
source overlay could change the baseline code. Do not treat that
initial run as an exact-baseline comparison. The corrected run used
separate clean baseline and candidate source trees and a disposable
target, pinned Python 3.11 with Click 8.5.1 and PyYAML 6.0.4.

Actual clean target: BASE. Historical target:
`584e883a2b22556edb66c32499942b1ffcb73277`, requested while the
disposable target remained at BASE with the actual historical
semantic_cli.py overlaid. All runs used the same explicit repository
label and default inventory/sample bounds. Each invocation used a
fresh Python process through the registered CLI.

| Inquiry | Source acquisition | Package module names | Tracked names | Inspected |
| --- | --- | ---: | ---: | ---: |
| Clean baseline | active checkout | 103 | 5844 | 5000 |
| Clean candidate default | active checkout | 91 | 5844 | 5000 |
| Clean candidate literal | literal commit tree | 91 | 5844 | 5000 |
| Historical baseline | temporary worktree | 103 | 5843 | 5000 |
| Historical candidate default | temporary worktree | 91 | 5843 | 5000 |
| Historical candidate literal | literal commit tree | 91 | 5843 | 5000 |

Complete stdout of the old and new default modes was byte-identical
for each operand. Literal mode returned identical name projections
after excluding the four deliberately different source_scope, limits,
source_checkout and workspace_context fields. Tracked name totals
matched independent literal Git tree enumeration. Both projections
were truncated at the existing 5000-name inspected bound; no complete
architecture or exhaustive example inventory is claimed.

The ordinary candidate modes loaded no knowledge_sources, knowledge_store,
knowledge_retrieval or workspace_knowledge modules. Neither literal
mode loaded them. Git Trace2 start-event records for both literal
invocations contained cat-file and ls-tree among the selected acquisition
verbs; no worktree, status, ls-files or diff. The clean default used
status twice and ls-files; historical default used status, cat-file,
worktree add, ls-files, status, ls-files and worktree removal. The
disposable target's status and worktree inventory remained unchanged
after the inquiry, and both implementation checkouts remained clean.
This demonstrates the selected operation boundary, not latency,
memory, offline behavior, security-sandbox isolation or a promise that
no other Git commands ran. The workflow is execution-only and unmerged.

## Practical consequence and limits

A returning agent can recover a prior revision's source-name inventory
without reconstructing its working checkout or initializing its index.
It can then choose literal blob/scene/route inspection, the ordinary
workspace orientation, or actual reviewed knowledge according to the
question. For file contents, regular-file identity, current working
availability or dirty-state disclosure, literal names are insufficient.
Symlink and gitlink entries are only names; submodule contents are
not inspected. Git tree enumeration remains whole-tree metadata
acquisition before the existing bounded name projection.

This increment realizes the existing distinction between necessary
evidence and convenient acquisition; no automated selector, new
methodology, universal dependency model or semantic standing follows.
It is useful without any further governance. No Atlas mutation or
execution, independent-agent trial, wheel-level runtime qualification
or cross-platform comparison is claimed.

Source/diff reviewed. Local unit/synthetic evidence tests NOT_RUN
under the existing owner policy. Ordinary hosted gates retained.
Strategic disposition REAFFIRM. Bounded responsibility complete on
integration; future work should be chosen for actual product value,
not a requirement to extend this surface indefinitely.
