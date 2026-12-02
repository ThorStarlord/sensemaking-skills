# Productive intellectual development — understanding verification obligations

December 2, 2026. BASE `e36e3d53253b2dd072b60bb5c1ff9d0b44c96466`.
PR #1227 passed Product Validation 46850740049, Semantic Context
Re-entry 46850740092 and Release Candidate Distribution 46850740210.
PATH-1 and ADR 0038 remain governing.

## A real consequential question

The [demand activation episode](2026-12-02-generative-architectural-development-demand-activation.md)
produced byte-identical outputs for nine fixed-target commands, yet a
different actual operand exposed a stale architectural expectation:
Semantic Context Re-entry at the changed self-repository revision
still required a CLI consumer of the removed compatibility route.
#1226 corrected the expectation, preserved the positive legacy and
implementation-owner witnesses, and passed all canonical workflows.

The original [fixed-target comparison lesson](../../.sensemaking/knowledge/fixed-target-comparison-method.json)
is useful but conditional. Compatibility with an unchanged operand
does not resolve the obligations imposed by a development environment
that observes the implementation's evolving architecture. A real
architectural transformation may require both preserved external
behavior and deliberate change to a source-level observation contract.

Existing verification plans combine authored verification references,
Python test candidates and guard scenarios, with workflow file
pointers. None of those by themselves points out the actual lines in
a workflow's embedded run block. A generic source search can find a
symbol but need not find an assertion about the result of querying
that symbol. The failing assertion used an alias result variable and
a consumer filename, not the definition's name.

Considered: direct reading of a known workflow (adequate for a small
known file); expanding Python symbol analysis into a full cross-language
workflow execution and coverage graph (unwarranted); or returning
source-attributed workflow inspection candidates inside the existing
verification-plan result. Select the third. The question is what
verification expectation a design must preserve or explicitly reconcile,
not which test should automatically run.

## Retained product construction

Opt in to `semantic verification-plan --include-workflow-expectations`.
The new view independently reads bounded literal committed Git blobs for
local .github/workflows YAML files at the selected revision. It finds a
recognized literal run block containing both the nominated Python filename
and symbol, then returns physical source lines carrying either anchor,
assertion-shaped text, or up to four additional literal terms. This
step-level co-occurrence preserves a useful context even where the
actual assertion does not repeat the symbol. The report carries the
exact workflow Git object, SHA-256, job, step, physical line and bounds.

It does not interpret shell or Python programs, resolve Actions
expressions, infer that each assertion tests the selected symbol,
select a sufficient verification set, run any workflow, or authorize
changes. Folded or inline runs and other unsupported forms are
disclosed rather than treated as absence. A later agent must read
the step and judge whether its expectation is valid. Existing plans,
workflow pointers, test/guard semantics and inspection-focus behavior
remain available. The new module is opt-in and reuses source access
rather than adding an index or another command.

## Actual historical source inquiry

[Hosted run 46852071287](https://github.com/ThorStarlord/sensemaking-skills/actions/runs/46852071287),
[job 143359059025](https://github.com/ThorStarlord/sensemaking-skills/actions/runs/46852071287/job/143359059025)
completed successfully. Exact implementation
`8ae818037db697ca400f2eba5386f23e776ab2b7`; execution-only workflow commit
`2952a1500b2b5619cc9f5c84e0e49bb1cd6b14cf`. Python 3.11,
Click 8.5.1 and PyYAML 6.0.4, clean fixed target, external scratch
index. Baseline and candidate returned equal complete parsed default
verification-plan payloads for the same source_access.py /
temporary_commit_checkout inquiry. The actual historical operands
then varied explicitly with the candidate implementation fixed.
The workflow was not integrated.

```bash
sensemaking-skills semantic verification-plan --repo . \
  --ref 584e883a2b22556edb66c32499942b1ffcb73277 \
  --path src/sensemaking_skills/semantic_architecture/knowledge_sources.py \
  --symbol temporary_commit_checkout --include-workflow-expectations \
  --workflow-term semantic_cli.py --workflow-term workspace_knowledge.py \
  --limit 250 --json
```

| Actual committed target | Workflow files inspected | Matching steps | Reported lines |
| --- | ---: | ---: | ---: |
| Before #1225, 584e883a | 6 | 1 | 50 |
| Failed #1225, 4b872541 | 6 | 1 | 50 |
| Corrected #1226, 67026d76 | 6 | 1 | 52 |
| Corrected implementation-owner focus, 67026d76 | 6 | 1 | 52 |

Every reported source line and workflow blob SHA-256 was checked
against the selected Git revision. Each view was partial, despite
returning all its matching lines: unsupported workflow forms remain
outside the selected recognition boundary. The selected step in
semantic-context-reentry.yml is "Read committed source relationships
for a path (mechanics only)".

Before #1225 and in the failed revision, the report returns actual
line 1823, asserting that semantic_cli.py occurs in
alias["direct_references"]. In the corrected revision it returns
line 1826, requiring workspace_knowledge.py at the alias; line
1827, requiring that semantic_cli.py not be reported there; and
line 1853, requiring semantic_cli.py at defined["direct_references"].
Other returned assertions preserve the alias's no-local-definition
and no-test-candidate distinctions and the existing direct owner
consumers. The owner-focused inspection view preserves the new
evidence independently of test invocation candidates.

These are real historical source witnesses, not another run of the
selected historical workflows, and not independent agent cognition.
The original failure and subsequent passing correction remain
separately attributed to their actual hosted runs.

## Product consequence

The receiving agent can now pose a materially different question
during architecture design: which existing verification steps observe
the source relationship I propose to change, and which conditions
within those steps need preserving or reconsidering? The answer can
change the actual change scope. In the recovered case, merely
preserving CLI outputs would not be sufficient; retaining the old
implementation edge would defeat the intended architecture, while
deleting the old verification would lose a useful compatibility
observation. The actual correction demonstrates a third arrangement:
preserve the verification responsibility while making its source
expectations fit the intended structure.

The capability is useful for such concrete work without prescribing
mandatory review or a new method. No claim that the tool would have
prevented the historical failure, exhaustive verification discovery,
coverage, measured time saving, general correctness, or independent
benefit follows. Only the demonstrated bounded source inquiry is
established. Source/diff reviewed; local unit and synthetic evidence
tests NOT_RUN under owner policy. Existing hosted gates retained.
No new Skill, controller, or external repository mutation.
Strategic disposition REAFFIRM.
