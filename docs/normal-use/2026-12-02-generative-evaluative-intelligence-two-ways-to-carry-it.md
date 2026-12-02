# Generative evaluative intelligence — Two Ways to Carry It

**Standing:** Complete authored candidate experience and comparative design result, December 2, 2026. Sensemaking BASE `a42a3f49dc755ca6de30755b48fcf7ce7b4c3bb5`; Atlas Midgard read-only `6aa20c8ea0a5bade61e39f634573d78309898cfb`. No Atlas implementation, profile mutation, author adoption, playthrough or experiential qualification. PATH-1 and ADR 0038 remain governing. The receiving work is creative/game-design construction, not a new Skill or evaluation procedure.

## 1. Discover the value that the earlier choice conceals

Atlas's current [biographical progression decision](https://github.com/ThorStarlord/atlas-midgard/blob/6aa20c8ea0a5bade61e39f634573d78309898cfb/docs/decisions/biographical-progression-and-veteran-identity.md) deliberately makes experience primary, with preservation and expression serving experience. Its [veteran progression decision](https://github.com/ThorStarlord/atlas-midgard/blob/6aa20c8ea0a5bade61e39f634573d78309898cfb/docs/decisions/veteran-progression-and-equipment-loops.md) establishes aspirational scarcity, accessible sufficiency, meaningful mastery, and durable investment. [Civilizational biography](https://github.com/ThorStarlord/atlas-midgard/blob/6aa20c8ea0a5bade61e39f634573d78309898cfb/docs/decisions/civilizational-biography-and-collective-accomplishment.md) treats communities as authors of their own continuing history and explicitly leaves an integrated item/character journey as a future content candidate. [Belonging and homecoming](https://github.com/ThorStarlord/atlas-midgard/blob/6aa20c8ea0a5bade61e39f634573d78309898cfb/docs/decisions/belonging-homecoming-and-continuity-after-absence.md) protects return, rest and experimentation without compulsory social or economic obligations.

The straightforward problem is often framed as: how can a veteran's old equipment stay desirable after a more appealing alternative becomes available? This encourages comparison of preservation through numerical competitiveness, recognition, historical displays or retirement. All can be valuable; none fully answers why an old accomplishment might matter *to a person other than its owner*.

A different dimension of value becomes visible: an accomplishment can provide another person with material from which to develop a judgment of their own. This does not mean the Guardian is necessarily a good teacher, that possessing an item proves mastery, or that a novice owes deference to the veteran. The recipient may form a different, better-founded judgment. The veteran may learn something in return.

**Judgment as legacy** here denotes this particular experiential value, not a new product ontology, progression axis or durable record kind. It changes the object of design: instead of designing an archive or awarding another benefit to the owner, construct a shared activity in which a retained piece of equipment makes a real distinction intelligible and opens a future choice. The protagonist's identity remains authored, the world's practitioners remain capable, and the interaction can be worthwhile without another expedition.

## 2. Actual source constraints and available material

The actual [ItemizationCatalog](https://github.com/ThorStarlord/atlas-midgard/blob/6aa20c8ea0a5bade61e39f634573d78309898cfb/game/scripts/progression/itemization_catalog.gd) supplies these two distinct owned-Core possibilities in the existing hero-facing Evergreen Core slot:

| Core | Stable instance ID | Ordinary acquisition source | Base mechanic |
| --- | --- | --- | --- |
| Warden | item.causeway.warden | milestone.courtyard | Incoming damage multiplier 0.92 |
| Wayfinder | item.causeway.wayfinder | milestone.chain_warden | Role resource gain multiplier 1.12 |

Quality scales the base modifier's distance from 1.0. For example, an Exemplary Warden with no other modifier applied has 1 + (0.92 - 1) * 1.45 = 0.884 incoming-damage multiplier from its Core base identity; a Reliable Wayfinder's Core base identity supplies 1.12 role resource gain. These are catalog arithmetic, not effective character damage or observed encounter outcomes. Focus, imprints and other legitimate effects may change the result. Role resource gain is not an independent damage or defense rating, and neither item is necessarily the right choice for every build.

The [ProgressionService](https://github.com/ThorStarlord/atlas-midgard/blob/6aa20c8ea0a5bade61e39f634573d78309898cfb/game/scripts/progression/progression_service.gd) creates the milestone reward instance during the successful milestone transaction, with acquired_from equal to the milestone identifier, if not already owned. It auto-equips the first eligible reward only when the slot is empty. equip_item requires an owned item, known definition and available field-crafting service at the supplied Hearth; the commit goes through existing progression authority. Refining quality consumes the established Gold/Ore cost. No extra cost is introduced for ordinary equipment selection. A refined Warden can remain in inventory when the player equips Wayfinder. Do not silently reforge a Core, transfer it to a companion, remove it, or change its ownership for a narrative scene.

The [PersistentItem](https://github.com/ThorStarlord/atlas-midgard/blob/6aa20c8ea0a5bade61e39f634573d78309898cfb/game/scripts/progression/persistent_item.gd) has instance/core identity, acquisition source, current quality, focus, imprints and timestamp. These fields do not establish that the item was used in a particular encounter. Saga completion History at history.saga.ruined_causeway records Saga accomplishment, not item-instance participation. The current [PlayerProfile](https://github.com/ThorStarlord/atlas-midgard/blob/6aa20c8ea0a5bade61e39f634573d78309898cfb/game/scripts/progression/player_profile.gd) retains at most 256 audit events. An observed quality state is not a complete record of its refinement sequence. Neither elapsed real-world ownership nor a profile timestamp establishes fictional elapsed service.

The [Larkspur Commons scene](https://github.com/ThorStarlord/atlas-midgard/blob/6aa20c8ea0a5bade61e39f634573d78309898cfb/game/larkspur_commons.tscn) already gives the Teaching Terrace two compatible accounts of an old flood: households reopened a garden path after the official detour failed; the Archive account adds a signal team's redirection. Its two existing interactions must remain. The [Morning Circuit](https://github.com/ThorStarlord/atlas-midgard/blob/6aa20c8ea0a5bade61e39f634573d78309898cfb/game/scripts/world/larkspur_morning_circuit.gd) presents six stations, local repair priorities and actual current regional support. It does not own another durable progression or dialogue authority. [Sigrid's authored identity](https://github.com/ThorStarlord/atlas-midgard/blob/6aa20c8ea0a5bade61e39f634573d78309898cfb/docs/characters/sigrid.md) grounds her route-planning competence and her tension between protecting people and taking ownership of their risks.

This construction uses those concrete materials. It does not assume the future production equipment categories, legal roster transfer, Foundation Reforging or Relic Awakening are implemented. It does not depend on Atlas-mode reward or difficulty completion being available at this source. The existing civilizational return and homecoming decisions keep their own construction and qualification boundary.

## 3. Complete candidate experience — Two Ways to Carry It

Three authored moments form a journey, but not a quest. The first is an optional equipment inspection/decision at an eligible present-day Hearth; the second is an optional extension to the Teaching Terrace at Larkspur; the third is an optional encounter with ordinary work at Wayhouse Gate. There is no completion flag or obligation to visit them in order. The existing routes and interactions remain available. The returning player may leave after any moment. The proposed text and staging are new creative material, not a record of past Atlas events.

### I. The bench: a choice with a history

*At an actual available Field Crafting surface, the player can inspect owned Cores before deciding whether to change the one in use. The following optional text is a candidate framing for the existing equipment service, not a separate shop or crafting interaction. No dialogue is necessary for the service itself.*

For a player who owns both deterministic reward instances, with their actual acquisition fields matching the catalog:

> Warden Core — Courtyard milestone. Wayfinder Core — Chain Warden milestone.
>
> The Warden's strength is reducing damage received. The Wayfinder's strength is gaining role resource. Their current quality, focus and active contextual effects remain visible through the actual equipment surface.
>
> The Core you do not choose remains yours. There is no need to change a build that suits the next journey.

If the Warden is in a higher observed quality band, a brief contextual line can acknowledge the current investment: "The Warden is already [actual quality]. A different choice does not undo that refinement." Do not claim a number of past victories, a remembered use or an unobserved crafting sequence.

At the bench a Mender is putting tools away. The Guardian is considering the two Core identities.

Mender: "Which are you taking?"

Guardian: "I haven't decided."

Mender: "Good. That's a better reason to look at both than finding a fault with the one you have."

Guardian: "I thought I was finished deciding about this one."

Mender: "Perhaps you were. Until you came to a different purpose."

*For a player who does not want a conversation about their equipment, skip the exchange. For an eligible player who chooses to change Core, use the existing authorized equip operation with the actual instance. For a player who keeps the current Core, no write. If the player wants neither option, let them leave. If Field Crafting is unavailable, show the actual reason and omit the equip invitation. No free reforge, promised upgrade, automatic selection, or forced spend. The wording above is not itself a new entitlement.*

The intended emotional movement is from "replacing something I valued" to "choosing what I need now." The retained alternative matters because it remains available, not because the player is compelled to carry it forever.

### II. The copying table: a pupil's objection

*An optional present-day Teaching Terrace exchange after the ordinary Roadwarden and Archive accounts are available. The table already stands beside a public reader. The two existing accounts and their interactions remain unchanged. The proposed new activity is a short authored reading/lesson, not a third mandatory Morning Circuit station or a full branching dialogue system.*

A young apprentice is copying a route account. A Teacher watches the line of ink dry.

Apprentice: "Which of the accounts shall I copy first?"

Teacher: "Both, eventually. What do you want the next reader to learn?"

Apprentice: "How the flood was survived."

Teacher: "Then don't put the conclusion where the question ought to be."

The apprentice has drawn two small diagrams. On one, people leave a blocked road by a garden path. On the other, a signal team directs them before the bridge fails. Both correspond to the existing accounts; the diagrams are proposed illustrative props, not new authoritative history.

The apprentice looks up at the Guardian.

Apprentice: "When you make a choice on the road, do you choose the thing that will keep you safest, or the thing that will let you do more?"

Guardian: "Sometimes those are the same thing. Sometimes not."

If both valid owned Core identities are present, the Teacher asks whether the Guardian will help explain the distinction with the examples. If they are not, the Teacher uses two chalk labels — "Keep the bearer safe" and "Make the next response possible" — without attributing any equipment or accomplishment to the player. A new player can join the lesson on equal terms. This is a concrete invitation, not a veteran-exclusive service.

The player may choose either question, hear the other later if desired, or walk away.

**Read the first diagram — protect the exposed person.**

Guardian: "If the person carrying the message is lost, there is no next message. Keeping them safe can be what makes the next action possible."

Apprentice: "Then a safer bearer is always better."

Teacher: "Suppose the bearer reaches the garden path, but the signal is never given."

The apprentice looks at the second drawing and turns the sheet sideways.

Apprentice: "Then we have kept the wrong thing safe."

Guardian: "Perhaps. We have to know what the bearer was carrying."

Teacher: "And who else could carry it."

If a valid Warden example is available, a brief non-historical line names its actual role: "The Warden Core reduces damage received. That is useful when surviving the pressure is what matters." The player need not have equipped it. No comparison to the hypothetical flood's real equipment is made.

**Read the second diagram — make another response possible.**

Guardian: "A person who can respond sooner or more often may keep the danger from becoming something the whole group must endure."

Apprentice: "Then a person who can do more should always carry the message."

Teacher: "Suppose they are already doing something the others cannot do."

The apprentice studies the first sheet. 

Apprentice: "I would have to find out what the others can do before I give that person another responsibility."

Guardian: "Yes. A capacity is useful for a reason, not just because it exists."

If a valid Wayfinder example is available, a brief non-historical line names its actual role: "The Wayfinder Core increases role resource gain. Whether that matters depends on what you can do with the resource and whether you actually need more of it." No promised cast, cooldown, extra damage, skill transfer or combat result.

**Shared close.**

The apprentice takes the small drawings out from under the copying weight.

Apprentice: "I thought I was going to copy a choice. I think I'm going to copy the question instead."

The Teacher draws a new line below the two diagrams.

Teacher: "What must remain possible?"

The Guardian reads the question twice. 

Guardian: "Leave a little room under it."

The apprentice does. Then they begin copying the two accounts, each in its own right.

If Sigrid is actually present and appropriate to the current context, use one present-tense observation, not invented shared memory: "A route is no use if everybody who knows how to keep it open is busy carrying something else." If Eira is actually present, her optional contextual line is: "The next reader needs enough of the disagreement to make a decision, not just our answer." Neither is a required companion or a relationship event. If current presence cannot be established, omit these lines.

The lesson gives the apprentice a usable question, not a reverence for the Guardian. The apprentice's correction is part of the value; the player need not solve a test correctly. The ordinary Terrace still offers its independent two accounts, regardless of participation.

### III. The Wayhouse: the question returns

*At the existing present-day Wayhouse Gate, propose one optional ordinary-life scene. It does not depend on the player having attended the lesson: the apprentice's activity belongs to the local community. A sequential visit lets the player recognize it; a direct arrival remains intelligible. No durable completion or special return trigger is needed.*

A Waykeeper has a route slate. Two workers stand beside a loaded handcart. A third is putting away a bundle of cord. These are authored candidate staging props, not a new simulation of logistics.

Apprentice: "We can move the cart as soon as the next check is done."

Waykeeper: "Provided the relief crew has actually arrived."

The apprentice makes a mark beside the cart, then hesitates.

Apprentice: "And if they haven't?"

Waykeeper: "Then we decide whether to send a smaller load or wait. We don't make a promise on the slate and call the crew here."

The apprentice looks at the worker with the cord.

Apprentice: "Could you show me where we'd leave room for the next group?"

The worker points beside the cart. The Waykeeper waits while the apprentice moves the chalk line.

There is no emergency for the Guardian to solve. If invited to speak, the player can choose to ask about the work, acknowledge the existing judgment, or listen and leave.

**Ask what remains possible.**

Guardian: "What are you keeping room for?"

Apprentice: "For whoever has to make the next decision. It might not be me."

Waykeeper: "That's a good use of a slate."

**Acknowledge the tradeoff.**

Guardian: "If you wait, the cart goes later."

Waykeeper: "Yes. If the crew is here, we may not need to. Either way, the mark has to mean what is actually true."

Apprentice: "We'll check before we choose."

**Listen and leave.**

The Guardian stays briefly as the two workers begin checking the load. The apprentice copies the new line onto the slate.

All branches converge on the same ordinary ongoing work. The actual current route/support state is still reported by the existing Wayhouse presentation. The imagined relief-crew check is a discussion of a condition, not an assertion that Route Support is effective or a convoy will depart. No service unlock, departure, supply count or newly persistent civilian outcome follows. If the present context is strained, ordinary staff may simply keep the cart waiting; if support is known available, the existing presentation still supplies that fact. Do not create an unrecorded restoration or force a new crisis to justify the scene.

The apprentice looks at the chalk left over from the lesson.

Apprentice: "I'll need a longer slate."

The Waykeeper laughs.

Waykeeper: "Or fewer marks."

The Guardian walks away with the Core they had already chosen, or with no new choice at all. The other Core remains wherever the owning profile legitimately keeps it. The lesson remains a piece of ordinary life, not an objective awaiting the Guardian's return.

## 4. Compare actual alternatives rather than decorate a preference

The earlier value frame would primarily compare which equipment treatment retains the strongest desirability. Use the actual veteran beneficiary with a well-developed Warden and an owned but less-developed Wayfinder; the player has a completed Causeway History and can legally use a Field Crafting service. This is a source-permitted hypothetical profile, not a saved player or observed playthrough.

| Arrangement | Valuable experience | Cost or lost opportunity |
| --- | --- | --- |
| Preserve Warden competitiveness through existing refinement | Tangible reward for deliberate investment; comfortable familiar build | A veteran may have reached the desired quality already; further numerical growth alone does not open new purposes |
| Select Wayfinder for a different approach | An existing legal tactical alternative; opportunity to use role resource differently | Its lower quality or lost mitigation may be undesirable; resource gains might not alter decisions for the current build |
| Present the Warden in a memorial or item history | Acknowledges authentic provenance; may support attachment | No evidence of specific equip-at-encounter participation; a new display or retirement action could add friction, storage and presentation work without a new lived experience |
| **Two Ways to Carry It — ordinary reversible equipment choice plus a civic lesson** | Gives an existing distinction a new shared significance; lets the veteran hear a serious counterargument and see another person form a judgment | Additional authored content and attention; no assured tactical improvement, new reward or attachment; social content may be skipped or feel didactic |

Keep the first two as real ordinary choices, not defeated competitors. The scene is not superior to combat improvement for a player who wants a new combat problem. The strongest existing baseline is an ordinary safe equip choice plus the current Teaching Terrace accounts. It is inexpensive and already coherent. The authored extension earns its candidate place only if the specific encounter is interesting in its own right and the equipment distinction genuinely becomes intelligible in the apprentice's independent work. Prefer the existing baseline if a text tooltip is enough.

The apparent tradeoff between honoring the old item and trying a different one was produced by treating active use as the sole carrier of significance. The current inventory and equip mechanism already separates retention from active assignment. The authored lesson adds a different use of the distinction without consuming the item, replacing its mechanical role, or requiring extra historical facts. It does not dissolve genuine scarcity: Gold and Ore spent developing Warden are not available to develop Wayfinder; one hero-facing Core is equipped at a time. Preserve those real costs. Neither choice is morally superior.

### Changed-baseline cases and decision pivot

- **Both Cores owned, veteran satisfied with Warden:** the scene must not make Wayfinder a hidden correct answer. The legitimate outcome is renewed appreciation of why Warden is useful and freedom to retain the current build.
- **Both owned, different immediate goal:** the player may choose Wayfinder using existing authority, with the old Warden still meaningful and retained. If the next activity has little use for additional role resource, the new frame does not magically make the switch good.
- **Only one or neither item present:** teach the ordinary distinction without personal provenance lines. Do not manufacture an older item or make civic participation a veteran privilege. The actual equipment service and ordinary accounts may suffice.
- **History exists but current service is unavailable:** recognition is still possible in a legitimate present-day context; no equip, recipe, route or support availability follows from historical accomplishment. A breached Hearth cannot be bypassed.
- **Player wants pure combat:** skip the entire new authored sequence. No missing reward, lost completion or diminished eligibility. The existing equipment choice alone remains valuable.
- **Future mature baseline:** if this kind of reflection becomes routine and repetitious, further scenes about already-known comparisons have declining value. The next interesting accomplishment may be seeing a practitioner devise a third arrangement that the veteran had not considered. Write that scene only when it changes the concrete activity; do not add an automatic replay progression.

The decision pivot is whether the authored experience introduces a real encounter with a different judgment, rather than restating a familiar tooltip or asking the player to collect praise. If that condition cannot be met in a small coherent realization, choose ordinary existing equip plus Terrace accounts; don't build a new biography UI to rescue the candidate.

## 5. A bounded receiving implementation handoff

This is the content that could be reviewed when the target's established frontier permits it. No runtime delivery is claimed. Preserve current scene controls, six-station accounting and independent baseline interactions. The source shows an existing two-action OrdinaryLifeStation primitive, not an existing general multi-step conversation system. A future implementer may realize the exchange as short optional authored text branches or adjacent contextual presentation, using the existing supported interaction envelope; if that is not cheap and legible, deliver one self-contained Terrace exchange first. Do not silently replace Roadwarden/Archive choices, force a seventh visit, invent a quest state, or install a conversation graph to accommodate this script.

Keep the first moment within the established available Field Crafting interaction; existing authority must validate physical/context access, owned instance, legitimate service and transaction. The Terrace and Gate are read-only presentation. Derive only the actual current owned items and fields from the correct owning profile. Provenance requires matching real identity and acquisition source. If state is missing, malformed or unavailable, use the ordinary non-personal example. Never infer that a current item was equipped during a prior battle from Saga History, audit gaps or current equipment. Personal historical lines additionally need genuinely applicable present-day context. Preserve historical/Chronos exclusion, authentic companion presence, correct guest/host ownership and existing reward idempotency. Do not add an audit-history requirement just to say a valid current item is currently refined.

The appropriate future comparisons are the real existing Terrace/equip experience, this authored alternative, and a shorter ordinary version. A source or runtime check may establish exact state attribution, legitimate equipment operations, unchanged inventory and absence of new rewards; it cannot establish felt meaning. A real player/author comparison would ask whether they notice the apprentice's independent reasoning, whether it changes their understanding of the retained item, whether it feels worthwhile even without a switch, and whether they feel free to continue or stop. Those are empirical questions, not results of this workpiece. No target project tests, runtime or author adoption were performed.

## 6. Intellectual development: evaluation changed what was built

The convergent evaluation resource directs the agent to locate actual beneficiary value, preserve the valuable function while changing its realization, compare strong alternatives, and reconsider when a changed baseline creates a different question. In this actual construction:

- **Value discovery:** another person's capacity to judge can be a consequence of encountering an accomplishment; recognition is not only prestige or owner attachment.
- **Evaluative reframing:** not "which Core has the most lasting desirability?" but "what meaningful activity can the existing investment enable now, without making active use compulsory?"
- **Value interaction:** legitimate Core choice makes the lesson concrete; civic competence makes the teaching reciprocal rather than a hero-centered explanation; the apprentice's judgment returns as an invitation to the Guardian.
- **Tradeoff transformation:** retention and active use are already separable, so honoring an investment need not preclude trying a different one; actual single-slot and resource costs remain.
- **Developmental evaluation:** after a functional build is satisfactory, further value can lie in what a veteran and other people can understand or do, not another identical improvement. No compulsory veteran stage or achievement ladder.
- **Reflective judgment:** if the scene is redundant, praise-centric or not worth its attention cost, abandon it in favor of the existing baseline. The criterion is the lived distinction and new activity, not the fact that a biography-themed feature was added.

A return to Sensemaking's own prior [decision-leverage judgment](../../artifacts/history/2026-12-02-reflective-judgment-decision-leverage.md) reveals a parallel with a strict boundary. The worthwhile legacy of a previous engineering decision is not necessarily a complete record of its process; it may be the concrete discriminating question that a future agent can apply differently. The actual #1207 to #1210 construction illustrates this: the source-access achievement opened a new architectural choice because the next agent could reuse the distinction between literal committed bytes and a broader materialized source view. This is an already observed construction sequence, not independent learning or a proof of the creative scene. Conversely, the Atlas example shows why retaining a successful answer alone can miss the value of letting a later person make a different decision. Retain this workpiece as a concrete resource; do not add another knowledge representation, evaluation Skill, automated retention criterion or mandatory intellectual procedure.

**Disposition:** select this complete candidate content over a new item-retirement/reward or biography-record subsystem for this receiving design responsibility. It is additive, optional and reversible as authored content. Atlas remains read-only and its owner-selected implementation frontier unchanged. No Level-3 reopening, new Skill/controller/schema/runtime or claim of independent cognitive improvement. Same-agent source-grounded evaluative construction. Local unit/synthetic evidence tests NOT_RUN for this documentation/content PR under current construction policy; ordinary hosted checks remain separate.
