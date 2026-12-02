# Intellectual resilience — invention through contradiction

December 2, 2026. Standing: owner-authorized integrated intellectual
development through a bounded Sensemaking product construction and two
authored receiving-domain candidates. Main at
[f5e9f5656738f86d1945704701c5794ce46f6233](https://github.com/ThorStarlord/sensemaking-skills/tree/f5e9f5656738f86d1945704701c5794ce46f6233).
ADR 0038 and PATH-1 unchanged. No new Skill, runtime controller, experiment,
independent agent claim or target-repository mutation.

## 1. Software architecture: a third realization from a defeated one

The [actual prospective architecture replay](2026-12-02-generative-synthetic-intelligence-prospective-architecture.md)
established an important counterexample. In the historical extraction
from BASE `6a89e6cd7c1e138f7e04cbcd16c90b03b421f73e` to TARGET
`0521788a1882954838d8f86b345fa382e7e0f768`, the full candidate had no
bounded route witness from refactor_preview to the old knowledge builder;
the incomplete caller-only change retained a two-hop witness through
source_relationships, and its proposed replacement endpoint did not exist.
Those results are from the recorded hosted replay, not new measurements.
They are syntactic observations, not runtime dependency proofs.

The rejected realization preserved an attractive objective: a small,
locally meaningful intervention. The full extraction preserved another:
a real independently owned source boundary and old import compatibility.
A third realization can combine the useful properties without pretending
the caller-only patch already worked.

Read the actual [historical changed paths](https://github.com/ThorStarlord/sensemaking-skills/compare/6a89e6cd7c1e138f7e04cbcd16c90b03b421f73e...0521788a1882954838d8f86b345fa382e7e0f768)
and [TARGET knowledge builder](https://github.com/ThorStarlord/sensemaking-skills/blob/0521788a1882954838d8f86b345fa382e7e0f768/src/sensemaking_skills/semantic_architecture/knowledge_sources.py).
The latter re-exports the extracted low-level functions, so untouched
consumers have a plausible compatibility route. The new source_access
module has its own source/worktree dependencies, not the builder's
snapshot construction. Do not infer that compatibility aliases guarantee
all behavior or that fewer changed paths imply safer design.

**Construct C: a corridor-first extraction.** The entire extracted
source_access owner, the builder's compatibility surface, refactor_preview
and source_relationships change together. Leave knowledge_store and
knowledge_architecture on their original alias paths for this candidate.
Do not include the TARGET's new authored pack as if it described C.
The candidate deliberately does not realize full direct consumer migration;
it makes the narrow refactor-preview corridor the initial beneficiary.
The two remaining consumers' migration is an independently meaningful
future choice, not required for that stated narrow objective.

Exact reproducible detached candidate definitions (derive actual source
patches in a checkout containing these historical revisions; choose a
new scratch directory outside the checkout):

```bash
base=6a89e6cd7c1e138f7e04cbcd16c90b03b421f73e
target=0521788a1882954838d8f86b345fa382e7e0f768
scratch=$(mktemp -d)
p=src/sensemaking_skills/semantic_architecture
git diff --no-ext-diff --no-textconv --no-renames "$base" "$target" -- \
  "$p/refactor_preview.py" > "$scratch/a.patch"
git diff --no-ext-diff --no-textconv --no-renames "$base" "$target" -- \
  "$p/refactor_preview.py" "$p/source_relationships.py" \
  "$p/source_access.py" "$p/knowledge_sources.py" > "$scratch/c.patch"
git diff --no-ext-diff --no-textconv --no-renames "$base" "$target" -- \
  "$p/refactor_preview.py" "$p/source_relationships.py" \
  "$p/source_access.py" "$p/knowledge_sources.py" \
  "$p/knowledge_store.py" "$p/knowledge_architecture.py" > "$scratch/b.patch"

sensemaking-skills semantic patch-rehearsal-contrast --repo . --ref "$base" \
  --patch-a "$scratch/a.patch" --patch-b "$scratch/c.patch" \
  --allow-source-additions-b \
  --source-route "$p/refactor_preview.py" "$p/knowledge_sources.py" \
  --source-route "$p/refactor_preview.py" "$p/source_access.py" \
  --source-route "$p/knowledge_store.py" "$p/knowledge_sources.py" \
  --source-route "$p/source_access.py" "$p/knowledge_sources.py" --json

sensemaking-skills semantic patch-rehearsal-contrast --repo . --ref "$base" \
  --patch-a "$scratch/c.patch" --patch-b "$scratch/b.patch" \
  --allow-source-additions-a --allow-source-additions-b \
  --source-route "$p/refactor_preview.py" "$p/knowledge_sources.py" \
  --source-route "$p/knowledge_store.py" "$p/knowledge_sources.py" --json
```

A and B are historical path selections; C is a newly authored exact
path-selection design. The commands are reproducible instructions, not
an executed replay or an accepted patch. Expected distinguishing
questions: A retains the known residual witness and lacks the replacement
endpoint; C should expose the replacement while removing that particular
old route if no other bounded witness survives; C should retain the
knowledge_store direct import through the builder while B redirects it.
The source-access-to-builder question distinguishes extraction from
merely introducing a renamed facade. Unavailable endpoints must remain
NOT_COMPARABLE. Existing historical B results provide a serious
comparator, not evidence that C actually passed.

The implemented product increment gives the existing paired rehearsal
the same opt-in directed route nominations already used by ordinary
rehearsal. Both candidate overlays are independently admitted; equal
BASE observations and exact patch identity are checked. Each complete
report stays separate, and the paired result uses existing observation
comparison semantics. No universal graph, semantic merger, ranking,
automatic selection or new command is added. Ordinary no-option contrast
is unchanged. Separate ordinary rehearsals remain the simpler alternative
when only one candidate is interesting.

**Convergence:** C is a useful candidate only for a narrow independently
valuable corridor. If the project needs the full direct-consumer boundary
or the aliases impose meaningful maintenance cost, prefer B. If the
current builder relationship is harmless and the new owner is not worth
its cost, retain BASE. The historical TARGET is already merged; this
exercise does not revert or reapply it. The product construction enables
the next real alternative comparison rather than promoting C retroactively.

## 2. OhMyGame / Atlas: the preparation that can be given away

The [rejected Archive Relay and Measured Relief candidate](2026-12-02-ohmygame-preparation-that-creates-responsibility.md)
preserve two independently valuable ends: a meaningful prior preparation
and a party whose ordinary competence is not diminished. The historical
0/19 expenditure observation is limited to the armed default-party cells.
A stronger cancellation merely competes for an already solved task.
The proposed spatial self-cleanse still depends on genuine residual
pressure and may be unnecessary. Preserve both ordinary responses
and the prior commitment; transform what the commitment is *for*.

Source authority: Atlas
[Infinite Hunger](https://github.com/ThorStarlord/atlas-midgard/blob/857d629552c1796b9bf131061cfba420552c198f/docs/world/saga-infinite-hunger-mossbell.md),
[Package 20](https://github.com/ThorStarlord/atlas-midgard/blob/857d629552c1796b9bf131061cfba420552c198f/docs/implementation/package-20-infinite-hunger.md),
and [civilizational biography](https://github.com/ThorStarlord/atlas-midgard/blob/6aa20c8ea0a5bade61e39f634573d78309898cfb/docs/decisions/civilizational-biography-and-collective-accomplishment.md).
The circuit's three sites can be visited in any order before Regent.
The world theme of enough and competent ordinary society matters.
No persistent entitlement, new lore fact or existing station is inferred.

**Candidate: The Unspent Share.** At an eligible safe Hearth *after* a
restored site (not inside combat), a Greenward worker offers a finite
fictional relief provision. The player can accept a plain rest and
conversation now, or ask the worker to keep it for the next returning
crew. Neither action alters current combat HP, inventory, permanent
progression, rewards or any existing preparation modifier. This is a
small authored encounter with different meaningful expressions, not a
new donation currency or tracked consumable. If an actual supported
preparation-to-expedition record is unavailable, do not say that the
player spared an unused combat charge; the fiction is a separate civic
occasion. A player without the previous preparation can still receive
ordinary care and play the complete journey.

Opening: "We've set one place aside for the next tired hands. There's
room now, if you need it." Two choices, using the existing ordinary-life
primary/alternate result surface only where available:

- **Sit a while.** "The worker moves a bowl nearer the bench. 'There is
  no virtue in arriving at the next orchard empty.' A Reedwing settles
  beside the water trough. For a little while, no one asks you to hurry."
- **Leave it for another crew.** "The worker covers the bowl and turns
  the bench toward the lane. 'Then we'll keep it ready. But don't make
  needing nothing a rule.' Two places are still laid for the workers."

The player can leave without choosing. No moral ranking, better reward,
hidden rescue effect, simulation of other crews, or permanent record of
virtue. A later authored communal scene may show an ordinary crew resting
without claiming that this player's choice caused it unless genuine
existing provenance establishes that link. The gift is a concrete
change in the conversation's purpose, not artificial urgency.
The challenge is that a rest with no gameplay effect can feel cosmetic.
If the desired benefit is mechanical tactical depth, this candidate is
not a substitute. If the desired value is meaningful civilian life,
a small well-written contrast may succeed with less complexity than
another combat system. Compare it with the existing simpler Hearth
encounter, and reject it if it contributes no new experience. No Atlas
implementation or playtest has occurred.

## 3. Auteur: the mark that cannot be inherited

The [Uncounted Crew working candidate](https://github.com/ThorStarlord/auteur/blob/b2f71016e04d11a37a8559008c8d56e59538cc24/docs/qualification-evidence/working-book-architecture-20261112/book-24-candidate.json)
records competence rather than debt. [The Hand That Could Not Come](2026-12-02-generative-cross-domain-transfer-the-hand-that-could-not-come.md)
and the later [failure-mode worked review](../../skills/failure-mode-review/references/worked-reviews.md)
established a candidate tension between genuine training, availability
and legitimate refusal. A stronger system for summoning certified hands
would undermine the narrative discovery; abandoning the marks would
lose a public account of learning. Transform a seemingly defective
credential into an object of future aspiration, not possession.

**New candidate scene, The Space Beside the Name.** A local sequel in
the proposed Book 25 material, not adopted story canon. Keep Ysa as
teacher, Hesper as a candidate continuing apprentice, Tavin and Meren
as the prior working names; introduce no rules for the Source, no new
Long Return physics and no resolution of the reserved finale.

> Meren had come to the bank with Tavin's smaller tool wrapped in a
> cloth. She set it down beside the stone where he had cut his name.
>
> "He said you would need this."
>
> Hesper took the tool. "Did he show you how to use it?"
>
> "He showed me how not to." Meren smiled. "He has a great many
> opinions about that."
>
> Ysa was picking wet grit from the edge of the channel. She looked
> at the tool and then at Meren. "Can you stay?"
>
> "Until the bread needs turning. Not long."
>
> Hesper glanced at Tavin's mark. There was a clear place beside it.
> She had an impulse to say that Meren belonged beside his name.
> It would have been such a tidy thing to do.
>
> Ysa put a little loose stone on the bank. "See the dark strip
> underneath? Don't take that one out. Show me where the water
> is getting through."
>
> Meren crouched. She pointed to the wrong end of the stone.
> Ysa poured a cupful of water across it. The wet line turned
> and went behind Meren's finger.
>
> "There," Meren said, and moved her hand.
>
> Hesper showed her how to use the tool to lift the loose grit
> without disturbing the bed. When the little edge was clear,
> Meren wiped the tool on the cloth. The heavy stone had not moved.
>
> "Will you come tomorrow?" Hesper asked.
>
> "I don't know."
>
> "Then we'll see."
>
> Meren looked at the space beside her brother's name.
> "Not yet," she said.
>
> Ysa nodded. "There's room."

The character's genuine tiny lesson matters even if she never qualifies
for the mark. The new dramatic action transforms an unavailable hand
into an occasion for a *different person's independent learning*, not a
substitute certified worker. No false mark, coerced apprenticeship,
claimed labor equivalence or instant cure for the valley's shortage.
Meren's time limit and partial skill are real constraints in the
candidate. If the repair is urgent or teaching would impair its safety,
Ysa must refuse the lesson at that place/time; this scene needs the
small safe ordinary occasion it describes. A reader may prefer the
prior quieter refusal; the new scene earns its place only by opening
the tension between inheritance, recognition and self-chosen vocation.

## 4. Transfer without flattening the domains

The shared intellectual operation is to preserve two legitimate
functions while changing their **relationship to the next occasion**.
A small local architectural intervention must acquire the missing
supporting structure; prior preparation can express generosity rather
than compete with successful tactics; a valid credential can make
a learning possibility imaginable without making it hereditary.
In each case a rejected means is material for an alternative, not
automatically revived or scored as better.

This is actual authored construction: a product feature, an exact
historical alternative design, a playable-in-principle authored encounter
and a scene. Source/diff review only for the feature; local unit and
synthetic tests NOT_RUN under CLAUDE.md. The new paired command has not
been executed here, and the creative candidates have not been adopted,
implemented or independently evaluated. No claimed prevented failure,
independent Skill invocation or general cognitive improvement. Retain
the new distinction only if it changes a later substantive task; no
additional formal method or mandatory review is warranted.
