# Problem representation through checkout integrity

**Standing:** Source-grounded engineering construction in Sensemaking, not a new Skill, campaign, experiment, universal method or cognitive qualification. Baseline `785bf66cf10425b2fcd79a42b02940e74bb34b8b`; December 2, 2026.

## A real engineering problem

[Issue #880](https://github.com/ThorStarlord/sensemaking-skills/issues/880) identifies two retained exploratory-execution modules whose checkout inspection did not use the shared protection already developed in the repository. The issue distinguishes source-only library exposure from a reachable CLI defect. That distinction remains: the wheel excludes the research-lab packages, while [the retained execution runner](../../scripts/execution_infra/runner.py) and [agent-native campaign runner](../../scripts/execution_infra/agent_native_campaign.py) still consume their framework and target checks. The materializer can inspect an existing target checkout. No campaign was run or authorized in this work. The bounded responsibility is to improve those actual retained callers, not to reactivate the lab or change its approval authority.

The source before construction had three different concepts entangled:

- The resolved framework revision equals the authorized pin.
- Git reports the mutable checkout clean under its existing interpretation.
- The commands used to obtain those observations respect the intended inspection boundary.

These are different claims. A Git-reported clean state does not constitute an independent raw-byte audit or a sandbox. Exact revision identity does not establish a clean working tree. Calling several commands does not establish atomicity. Conversely, separately checking whether two already identical commit locators have equal trees adds no independent committed-tree identity observation in a stable checkout.

## Actual intellectual moves and their consequence

**Problem solving.** The straightforward response to #880 is to add protections at each old subprocess call, preserving every prior command. That would be a bounded repair, but duplicate the responsibility for maintaining the guard.

**Problem reframing.** The issue is better represented as two existing consumers of one inspection responsibility, not several unrelated command strings. [worktree_context.py](../../src/sensemaking_skills/semantic_architecture/worktree_context.py) already owns the guarded read, filter policy and typed read failure. The issue itself proposes reusing that owner. No general Git execution layer is needed. Preserve the old 60/120-second read budgets by exposing an optional timeout on the existing helper, leaving its 30-second default unchanged.

**Problem transformation.** [execution_identity.py](../../src/sensemaking_skills/exploratory_execution/execution_identity.py) and [target_checkout.py](../../src/sensemaking_skills/exploratory_execution/target_checkout.py) now consume that shared reader for integrity observations. Keep the explicitly trusted-filter policy to preserve Git's existing normalization behavior; keep error/refusal semantics and staged, unstaged and nonignored untracked checks. Framework diff inspection uses the existing guarded reader with external diff and text conversion disabled. The target's origin, HEAD, status, .gitmodules and reported submodule conditions remain separate. Clone is unchanged. This changes the construction, not the trust model or authority of the research execution system.

**Problem dissolution.** The framework's separate committed-tree comparison becomes unnecessary under exact HEAD equality. Rather than remove an independent mutable-state check, replace the redundant comparison with a second exact HEAD observation after the existing diff and status reads. This gives a useful final revision observation instead of another tree-equality assertion. A changing checkout can still invalidate observations; the procedure does not become an atomic snapshot. The required isolation remains the caller's responsibility.

**Problem generation.** The corrected representation exposes a distinct future design question: when a consumer needs committed source rather than a live execution environment, can it use the existing immutable-source access rather than a checkout at all? That may dissolve the mutable-state question for that consumer. A provider or host process that actually runs or reads a materialized working tree is different. Do not replace the retained checkout execution contract with a committed-source reader merely because it is attractive elsewhere. No new need for source materialization or sandboxing was demonstrated by this review, so no new implementation is warranted on that question in this increment.

## Decision and evidence

The selected construction is smaller than a new safety framework, more complete than leaving duplicated command-level policy, and does not silently redefine the existing cleanliness requirement. The [security policy](../../SECURITY.md) and [execution-infrastructure README](../../scripts/execution_infra/README.md) now describe the narrower supported observations, nonignored paths, retained filters and trusted configuration. No blanket safety promise or exact raw filesystem proof is made. No unrelated approval-verification, clone, provider, campaign, CLI or distribution changes.

The existing source-only inspection paths are repaired in source; behavior has not been independently executed in this workspace. Source/diff review and existing hosted workflows are the qualification boundary for this construction PR. Local unit and synthetic evidence tests NOT_RUN under the current owner policy. No issue closure or security-wide qualification is inferred from the patch; the trusted configuration and existing isolation constraints remain.

The practical lesson is specific: distinguish the property being established from the instrument that supplies evidence and from the conditions under which that instrument is admissible. A revised representation can eliminate a redundant check and preserve the checks that actually matter. This is one instance of problem transformation through construction, not a new mandatory five-part procedure. Same-agent intellectual work only; no evidence of independent cognitive improvement. PATH-1 remains governing.
