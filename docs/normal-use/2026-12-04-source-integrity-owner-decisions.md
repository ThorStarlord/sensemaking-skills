# Source-integrity owner decisions (2026-12-04)

Status: owner decisions that close the source-identity episode (PRs #1255, #1257 and #1259 merged). They resolve the decision points the episode left open and change no runtime behaviour. Each decision keeps the boundary stated in [the representation witness note](2026-12-04-representation-witness.md).

## Decisions

1. **Filter-attributed repositories keep their existing admission.** The representation witness returns `not_applicable` for a tracked path with a `filter` attribute, makes no claim, and does not refuse on that basis. No blanket refusal is introduced. The claim boundary stays honest: O4 remains open for these repositories.
2. **Campaign target-snapshot identity is preserved.** The historical snapshot identity and the existing `dirty` field are unchanged. Additive diagnostics are introduced only when an actual consumer requires them; none does now.
3. **The exploratory-execution target-clone follow-up is deferred.** The representation witness is not propagated to another consumer until that consumer's actual evidence obligation is established. The proposed session for it (`task_49071cdc`) is withdrawn.
4. **Cached snapshots are not invalidated indiscriminately.** Where stronger evidence is consequential, the existing `refresh` and audit mechanisms are used. Existing snapshots are neither invalidated nor reinterpreted by this episode.
5. **The representation witness is accepted as a bounded transitional safeguard.** It is not a completed representation-independent source architecture.

## Retained opportunity

The larger canonical source-identity opportunity (a representation-independent identity for source bytes, such as canonical committed-blob identity with a migration) is retained for future reconsideration. It should be reopened when an actual developmental problem warrants it, not by default.
