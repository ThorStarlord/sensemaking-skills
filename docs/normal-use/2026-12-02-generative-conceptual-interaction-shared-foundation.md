# Generative conceptual interaction — a shared foundation for further construction

**Standing:** Source-bound product construction in Sensemaking. Baseline `1881c39c98a4ccfd93df3377a98ab56f4f2c0394` (#1203); December 2, 2026. No new Skill, conceptual ontology, strategic frontier or independent cognitive qualification.

## A real activity becomes possible

The [earlier generative abstraction](2026-12-02-generative-abstraction-changing-relationships.md) separated a preserved fact or accomplishment from its earlier role. [Earned dispensability](2026-12-02-cumulative-invention-earned-dispensability.md) asks whether a completed contribution can remove a continuing dependency. [Biographical progression and agency](2026-12-02-atlas-causeway-preparation-options.md) distinguish a valuable accomplishment from the future choices it makes possible. The [problem transformation](2026-12-02-generative-problem-transformation.md) showed that a common committed BASE does not require a pre-recorded strategic premise.

The immediate real engineering activity arises from the [completed developmental composition work](2026-12-02-complementary-intervention-construction.md). Its hosted actual replay [46817550263](https://github.com/ThorStarlord/sensemaking-skills/actions/runs/46817550263), followed by the origin projection replay [46817878056](https://github.com/ThorStarlord/sensemaking-skills/actions/runs/46817878056), reconstructed PR #1011 from BASE `c1f95ed50a0791a57faa4e96bba2e6415df446e8` to TARGET `ddccfe08d9c4b7fca64730cae9821772cd9eeed9`. The historical contribution has one implementation change, four supporting evidence/document changes, and one new knowledge pack. The two actual detached configurations are:

- A: implementation + four supporting paths (five paths, preflight NOT_REQUESTED).
- B: the same four supporting paths + new pack (five paths, mechanically valid knowledge preflight).

Both are useful intermediate material; neither is the complete six-path configuration. Their shared four-file foundation is already developed. Yet `intervention-compose` previously refused even exact matching overlap. An agent had to manually recover the original disjoint pieces, or author the full patch again. That is not a barrier to all construction: ordinary Git and manual rehearsal are serious simpler alternatives, especially when provenance is irrelevant. It is a specific gap in cumulative reuse of independently prepared candidates.

A shared common file is not a common design commitment. Identical bytes also do not constitute independent evidence. However, the agent can explicitly identify an already completed foundation and retain its exact material contribution once, while independently considering and using the new contributions from both sides. This is the product opportunity created by the interaction of the prior concepts.

## Realize the opportunity without a new system

Extend the [existing construction owner](../../src/sensemaking_skills/knowledge_intervention.py) and [public CLI](../semantic-architecture/persistent-knowledge-cli.md#construct-a-complementary-intervention-from-two-detached-patches). Disjoint composition stays the default.

The new opt-in route requires the agent to name the **entire exact overlap** through repeated `--shared-path` nominations. Both captured patches are independently admitted at the same exact committed BASE. Shared paths must be literal, case-unambiguous non-knowledge files with matching before/after SHA-256 fingerprints and change kind. Each side must still contribute at least one exclusive file. A different overlapping source version or undeclared overlap is refused, as are duplicate knowledge pack nominations; do not infer an automatic merge, pick one side or synthesize a compromise.

The existing disposable source/admission/index machinery re-materializes the captured B operand, verifies its admitted paths and exact source versions, and obtains B's exclusive partition through literal Git diff. The new candidate retains A's original patch with the verified B-only partition. Independently rehearse that union against BASE; confirm that each path, before/after fingerprint and change kind matches its component evidence. Reuse the existing exclusive output writer, joint preflight, syntax and scope gates. The shared paths have one resulting source version and two immediate component origins, reported as SHARED. Checked local evidence has A, B, SHARED or UNCHANGED_BASE origins. This is provenance, not agreement about meaning, sufficient support or a compatibility assessment.

The union itself is still a draft outside the active checkout. No candidate code/tests execute, no knowledge is accepted or indexed, and no target file is changed. Extra Git objects can remain in the shared store. Shared mode incurs a fourth disposable materialization for the B-only partition; keep direct/manual composition where that is cheaper. Each input and output remains subject to the established bounds, and the new union has at most eight paths and 256 KiB. No new registry, scheduler, automatic dependency analysis, overlap-resolution engine or semantic acceptance gate.

## Concrete receiving construction

Use actual historical files, not invented fixture content. The prior five-path intermediate draft and five-path evidence-only draft both reconstruct identifiable subsets of PR #1011. The following POSIX example reconstructs their exact semantic material from Git history (the generated patch bytes need not equal earlier reports' byte layout). An actual execution-only replay uses these operands and the new command.

```bash
base=c1f95ed50a0791a57faa4e96bba2e6415df446e8
target=ddccfe08d9c4b7fca64730cae9821772cd9eeed9
code=src/sensemaking_skills/patch_rehearsal.py
pack=.sensemaking/knowledge/comparative-prospective-construction.json
scratch=$(mktemp -d)
git diff --no-ext-diff --no-textconv --no-renames "$base" "$target" -- . ":(exclude)$pack" > "$scratch/a.patch"
git diff --no-ext-diff --no-textconv --no-renames "$base" "$target" -- . ":(exclude)$code" > "$scratch/b.patch"
sensemaking-skills semantic intervention-compose --repo . --ref "$base" \
  --patch-a "$scratch/a.patch" --patch-b "$scratch/b.patch" \
  --knowledge-pack-b "$pack" \
  --shared-path STATUS.md \
  --shared-path artifacts/history/2026-11-27-comparative-prospective-construction.md \
  --shared-path docs/cli-reference.md \
  --shared-path docs/semantic-architecture/persistent-knowledge-cli.md \
  --output "$scratch/joint.patch" --json
```

The desired six-path output retains one A-only implementation path, four explicitly shared supporting paths and one B-only knowledge pack. Compare every source fingerprint to the historical target and BASE (or absence), both original operand digests, the independent and joint preflights, the checked evidence-origin partition, written output hash and active checkout cleanliness. An unqualified invocation on those same inputs must continue to refuse overlap. Do not claim the new observation from the previous two disjoint replays; it requires its own returned evidence.

## Reciprocal conceptual development

**An accomplishment becomes generative when its retained material is usable without reproducing the earlier work or freezing its earlier arrangement.** The five concepts cooperate here rather than run as five mandatory procedures:

- Earned dispensability dissolves the need to reproduce the shared contribution.
- Agency supplies an explicit option to retain or leave out that material; no automatic convergence.
- Biographical continuity retains the actual prior contribution and attribution instead of discarding its history.
- Abstraction discovers the common relationship across different candidate configurations, while respecting the exact source identity boundary.
- Problem transformation changes the construction from mutually exclusive or disjoint-only operands to an explicitly shared foundation plus distinct contributions.

The real discriminating counterexample is overlapping *different* file versions: treating both as a shared accomplishment would destroy information, not preserve it. A knowledge pack shared by both sides is also outside this increment because its admission requires more than source identity. The result changes a real attainable engineering activity and sharpens the abstraction: reuse an exact material contribution once, but re-establish the obligations of the new configuration. The shared source alone is not evidence of the new whole's validity. No automatic method or independent cognitive effect follows.

PATH-1 retained. No other repository mutation, strategic reopening, local unit or synthetic evidence tests. Existing hosted qualification remains in force. Actual replay outcome is separate from the source implementation and review.
