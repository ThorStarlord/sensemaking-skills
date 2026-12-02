# Generative architectural development — demand-driven knowledge activation

December 2, 2026. BASE `584e883a2b22556edb66c32499942b1ffcb73277`, PR #1224 all three
canonical workflows passed. ADR 0038 and PATH-1 remain governing.
Continue the actual product construction, not another methodological
category or Level-3 strategy reopening.

## The receiving architecture

The [December 1 architectural development](2026-12-01-generative-architectural-development.md)
separated shared source-access ownership from the knowledge builder and
discovered that an unrelated eager Campaign bridge import defeated an
initial runtime prediction. That construction deferred workspace query
activation; its result does not establish independence from every
knowledge component. The new [Godot scene composition](2026-12-02-integrated-intellectual-practice-godot-scene-composition.md)
is another real source-only consumer. It and the Python source-route
command need exact committed source access, not index construction,
retrieval or proposal validation.

Actual startup had independent reasons to import those implementations:
semantic_cli imported knowledge_sources, knowledge_store, repository_bootstrap
and stewardship_validation at module scope, campaign_knowledge_context
imported knowledge_store even for callers only needing Campaign target
selection, and continuity_revision imported knowledge_architecture
for a path validation function. Moving only one import would not
establish the desired demand boundary.

Considered:
- Keep eager imports: simplest existing arrangement but all startup
  paths incur unrelated implementation activation.
- Introduce a lazy command registry, proxies or another package
  activation framework: could separate more code but would enlarge
  command-registration and compatibility responsibility.
- Move actual imports to their existing demand sites, retaining the
  shared source-access definitions and existing registration,
  arguments, operations, payloads, validation and authority: selected.

The candidate `6bc444e7f0ea2a4f19d1f9d4e19e8673664d849a` directly uses the existing
source_access helpers in semantic_cli instead of obtaining them via
the builder's compatibility imports. Knowledge build, indexed query,
optional indexed orientation, graph export, audit and proposal
inspection activate their own existing implementations where needed.
Campaign target selection remains independently importable; the
existing _query_paths consumer imports the store when it actually
queries. Continuity's literal-reference consumer imports the existing
path predicate when used. No implementation is copied, no source or
index guarantee relaxed, no import proxy, schema, public command,
Skill, engine or controller introduced. Internal incidental imported
names are not asserted as supported external API; implementation
owners and CLI contract are unchanged.

## Actual fixed-target use

[Hosted inquiry 46847441271](https://github.com/ThorStarlord/sensemaking-skills/actions/runs/46847441271),
[job 143343226910](https://github.com/ThorStarlord/sensemaking-skills/actions/runs/46847441271/job/143343226910):
SUCCESS. Execution-only commit
`83db70d7f1a76d2c0e5a85368c0d57cff38d9c40`.
The workflow used Python 3.11, Click 8.5.1, PyYAML 6.0.4.
Both versions ran from their exact source trees with the same target
checkout at BASE, same command arguments and the same external
scratch index location; each version built its own fresh index before
querying it. Each command ran in a fresh Python process through the
registered Click CLI, using the same program name. Module counts are
names in sys.modules beginning with sensemaking_skills, not total
Python imports, memory, latency or throughput. Counts were recorded
immediately after CLI registration and after the command. The two
checkouts remained clean. The execution branch workflow is not
integrated.

| Command | BASE modules after command | Candidate modules after command | Complete stdout |
| --- | ---: | ---: | --- |
| Root help | 98 | 88 | Byte-identical |
| Semantic help | 98 | 88 | Byte-identical |
| Source route, preview to source_access | 101 | 91 | Byte-identical |
| Knowledge orientation, no index | 98 | 90 | Byte-identical |
| Knowledge build | 98 | 96 | Byte-identical |
| Indexed context-for, one path | 98 | 94 | Byte-identical |
| Indexed context-for, two paths | 98 | 94 | Byte-identical |
| Knowledge orientation, with index | 98 | 95 | Byte-identical |
| Knowledge audit | 98 | 94 | Byte-identical |

Before every command, BASE loaded 98 and candidate loaded 88 package
module names. The six tracked modules knowledge_sources,
knowledge_store, knowledge_retrieval, knowledge_architecture,
repository_bootstrap and stewardship_validation were all present
in BASE startup and absent from candidate startup. None was loaded
by the candidate source-route or help calls. Unindexed orientation
loaded repository_bootstrap only among those six. Build loaded
the builder, store, retrieval and knowledge architecture;
queries and audit loaded store, retrieval and knowledge architecture
without the builder. Indexed orientation loaded its bootstrap
and the three query-side modules. workspace_knowledge was not
loaded by these selected commands on either side. The existing
actual-demand consumer remains the positive control against an
apparently successful absence caused by disabling useful work.

The complete stdout comparison includes the built snapshot digest,
counts, full returned context, audit and source-route evidence, not
just exit code. The run retains the actual outputs and module-name
inventories as a time-limited artifact. No isolated package-removal
or cross-platform/runtime-latency claim follows from it.

## Reconciliation

Demand-driven activation is a concrete architectural change: the
same CLI retains distinct useful capabilities without requiring
all their implementation modules at startup. This is not a claim
of total subsystem independence; shared infrastructure and other
CLI subsystems still load, and the Campaign and continuity behavior
were source-reviewed rather than separately exercised by this
actual inquiry. No general Python import-time speedup, independently
measured cognitive improvement or stronger release qualification
is established. The pure Godot source consumer remains an example of
the boundary, not a newly executed Atlas checkout inquiry.

Source/diff reviewed. Local unit/synthetic tests NOT_RUN under the
owner construction policy. Ordinary hosted checks remain unchanged.
No external repository mutation. Retain the product construction
and source-grounded observation; no separate intellectual-method
artifact or mandatory activation policy is warranted. Strategic
disposition REAFFIRM; bounded responsibility complete on integration.

### Post-merge evidence reconciliation

#1225 Product Validation (46847649284) and Release Candidate
Distribution (46847649273) passed. Semantic Context Re-entry
[46847649259](https://github.com/ThorStarlord/sensemaking-skills/actions/runs/46847649259)
failed at the source-relationship consumer, job 143343933889,
Python here-document line 52. That assertion required a direct
semantic_cli reference to temporary_commit_checkout through
knowledge_sources, the very import route intentionally removed.
The actual fixed-target output comparison did not qualify this
different, evolving self-repository operand.

The correction retains the legacy alias's no-local-definition,
no-test-candidate and direct-reference checks, positively identifies
the remaining workspace_knowledge consumer of that alias, and
requires the CLI's direct reference at the source_access owner.
It also asserts that the old CLI-to-alias route is absent in the
returned direct reference set. No source-relationship mechanism,
workflow trigger, command coverage, or required check is disabled.
The corrected exact-head hosted result must be observed separately.

The corrected PR #1226 exact-head runs passed: Product Validation
46850067766, Semantic Context Re-entry 46850067694 and Release
Candidate Distribution 46850067814. The stale witness is reconciled.
The next [literal orientation increment](2026-12-02-cumulative-product-development-literal-orientation.md)
retains the source-access boundary and further removes unnecessary
index activation from workspace-orient.
