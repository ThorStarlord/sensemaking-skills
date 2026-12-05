# Developed intellectual competencies — substantive worked practice

**Standing:** source-grounded conceptual development and original practice resources, 2026-12-05, [Sensemaking BASE](https://github.com/ThorStarlord/sensemaking-skills/commit/017826b42832ad457f3f96927f25632a934405d5). Companion to [developed intellectual competencies](skill-system-developed-competencies-v2.md). Work the six inquiries through two meaningful, different accomplishments rather than another classification alone. Actual Git tree and source comparisons and proposed intellectual products are distinguished below. Atlas source reads are historical and read-only, at `6aa20c8ea0a5bade61e39f634573d78309898cfb`. No local installer run, release, native host inspection, game execution, external change, new evaluation or independent improvement claim. Preserve the vNext pause and unselected external design decisions.

## 1. Software practice — safely deliver a developed intellectual repertoire

### 1.1. An actual maintenance question

The current user has been developing existing intellectual resources across several sessions. A receiving host might have the earlier Skill installation. The meaningful task is not merely to find new Skill IDs or copy a new entrypoint. It is to identify the actual resource changes and how they can reach the receiving environment without losing local work. This is independently useful source-bound release/installation reasoning, even if no host write is authorized here.

Compare complete committed Git blob inventories under `skills/` at [first ontology closeout](https://github.com/ThorStarlord/sensemaking-skills/commit/4a0b4cabb2843576b88c3640b0a78e00c2f81aed) and BASE. Both recursive tree responses were nontruncated. Compare literal paths and blob identities, not a supposed installed-host fingerprint. This session obtained:

| Skill | Changed existing paths |
| --- | --- |
| architecture-synthesis | references/integration-across-scales.md |
| convergent-evaluation | references/comparative-judgment.md |
| divergent-exploration | references/generative-instruments.md |
| generative-understanding | references/conceptual-instruments.md |
| reflective-learning | references/learning-from-consequences.md |
| using-sensemaking | SKILL.md; references/adaptive-skill-composition-v1.md; capability-and-skill-design-v1.md; developmental-trajectory-reasoning-v1.md; domain-ontology-generation-v1.md; generative-ontology-inquiry-v1.md; intellectual-method-portfolio-v1.md (all six latter names within references/) |

Twelve paths changed across six Skill trees; no new or removed blob paths in that scope; one changed SKILL.md and eleven changed supporting references. The two revisions retain the same Skill names. All six changed trees are selected by the actual [entrypoint profile](../../src/sensemaking_skills/defaults/install-profiles.yaml). These facts describe the two committed source snapshots before the new competency increment, not changes on any person's machine, a complete semantic diff or a packaged distribution audit. A later branch may differ.

This produces a new discriminating question: *can a host appear to have the right Skills and still lack the developed repertoire?* Yes. An entrypoint name and even an exact matching entrypoint file are insufficient for the five reference-only changes. Compare the tree, not just the label. The [earlier integration record](../normal-use/2026-12-05-integrated-skill-realization.md) reports stale conversational copies, but does not establish a particular current installed copy. No present host version is inferred.

### 1.2. Reconstruct the actual domain mechanism

Inspect [setup_skills.py](../../src/sensemaking_skills/setup_skills.py), especially get_package_skills_dir, _skill_tree_fingerprint, install_state, _classify_install, _copy_skill_tree, _publish_skill_tree, _refresh_record_entry and _select_skill_names. The relevant source behavior is:

- Source resolution first looks for packaged skill_trees, then the source-checkout skills directory. A running installer can be bound to a different source than the newest repository checkout; a package/version label alone is not a tree witness.
- Fingerprints use regular files' relative paths and SHA-256 bytes; _tree_digest combines sorted path/digest pairs. Missing/unreadable/special or linked trees cannot establish the ordinary regular tree identity.
- install_state returns missing, current, outdated, changed or unrecorded. Current means entire source and destination fingerprints match. Outdated means the differing destination matches its recorded digest. Changed means it does not match a valid record. A missing/invalid record or unestablished tree is unrecorded.
- _classify_install can refine an unrecorded copy to historical when the available checkout history matches it. A wheel cannot assume that history. _copy_skill_tree refuses nonregular sources/destinations even with force, permits safe replacement of outdated/historical with update, refuses changed or unresolved unrecorded without explicit force. A matching tree is current. A regular missing destination can be installed.
- A candidate tree is prepared and compared before publication; the previous destination and source are rechecked, with recovery provisions. The actual [December 1 recoverable installation record](../normal-use/2026-12-01-recoverable-skill-installation.md) reports a hosted real file-size-induced copy error and corrected successful retry, plus deliberately injected rename/rollback errors. It reports all 30 old files preserved during the new copy failure and historical comparison retaining four. This is prior scoped evidence, not a new reproduction, a guarantee of power-loss safety, profile-level atomicity, concurrent-write or Windows qualification.
- _refresh_record_entry records an equal regular destination/source tree; source_commit is only recorded for a clean source checkout. The [November 18 currency record](../normal-use/2026-11-18-installed-skill-currency-decisions.md) reports a real Windows CRLF provenance correction, a safe update and an explicitly backed-up forced replacement, and an unchanged other discovery root. It is historical host evidence, not evidence about the present user session or any other root.

The general principle of preserving legitimate content now has operative software meaning. An update candidate must be evaluated against a particular actual source, destination and prior record. Ordinary Git blob equality proves a source comparison, not installer digest equality across line-ending conversion or a native host selection. Profile membership is not proof of installation. Installation is not loading. Loading is not appropriate exercise. The ability to recognize these distinctions is substantive domain knowledge, not a new Skill taxonomy.

### 1.3. A decision-ready receiving guide (actual original work product)

Use this as a bounded handover for an authorized operator when they want to receive the developed resources. It is a proposed operational guide derived from inspected source and documented behavior; no command was executed here. The source identity at the beginning of this session was BASE, and the final merged repository may be later. Read actual [INSTALLATION.md](../../INSTALLATION.md#updating-installed-skills), select the intended current committed source explicitly, use an environment whose installer resolves that source (rather than assuming a published PyPI version includes these changes), and choose the real discovery target/scope. For a user-level Claude Code entrypoint installation, the documented command form is:

```text
sensemaking-skills setup-skills --target claude --scope user --profile entrypoint --update --dry-run
```

Use the corresponding documented target/scope for Codex, OpenCode or generic when that is the actual receiver. Add the existing product-management add-on only when its distinct domain Skills are intended. Preview is read-only according to the contract; it does not update the running session or prove the native loader will choose that root.

| Actual preview/source situation | Appropriate next action under authority | What not to conclude |
| --- | --- | --- |
| Intended current source; matching entire destination | No replacement needed for this source/destination; check relevant host load if the user's goal requires it | Current relative to the installer is not automatically current relative to main. |
| Intended source; outdated recorded destination | Apply the same documented --update command without --dry-run if authorized; re-preview and inspect actual outcome | Do not infer that every package in a profile updated just because one did. |
| Verified historical unrecorded destination in a source checkout | Update may be permitted by the history-backed classification; preserve the actual evidence and confirm intended target | Raw Git blob comparison and wheel history are not interchangeable. |
| Locally changed or unmatched unrecorded tree | Inspect differing paths, preserve local material, resolve ownership and desired version separately; do not use force as a default | A newer framework is not authority to overwrite customization. |
| Source/destination is nonregular or identity cannot be established | Inspect the reported condition; restore/choose a regular authorized path before retry; no blind replacement | Force is not a bypass of the regular-tree safeguard. |
| Copy/publication failure | Preserve the reported recovery path and old/new bytes; follow the actual recovery instructions; re-preview after recovery | No assumption of transaction-wide rollback or safe concurrent mutation. |
| Matching installed source but host still exposes older guidance | Check which root and exact resource the host actually loaded; use the supported reload/new-session mechanism | Re-running the installer is not proof of different loading or reasoning. |

Separate the evidence of intended source identity, actual per-tree update, receiving host load and meaningful use. A correctly scoped outcome report might establish all selected trees current relative to a named source while explicitly leaving host loading and cognitive use unassessed. This is not an instruction to edit the user's machine in this connector-only session. No force, backup, copy or reload performed.

**Domain-constituted accomplishment:** this guide realizes an actual intellectual result: source-bound inventory delta plus a decision matrix that relates versioned content, local preservation, actual classification and verification. A simpler ordinary practice is sufficient when the operator already knows source and destination parity. For a changed or ambiguous destination, the deeper practice matters. The repertoire is already distributed through existing profile structure; no new Skill, registry, auto-update daemon or install mode is warranted by the conceptual inquiry. An observed current host issue would be a separate authorized responsibility.

## 2. Interactive game-design practice — complementary observations without mandatory sequence

### 2.1. A different actual domain and object

Recover the actual [Larkspur Morning scene](https://github.com/ThorStarlord/atlas-midgard/blob/6aa20c8ea0a5bade61e39f634573d78309898cfb/game/larkspur_morning.tscn), [OrdinaryLifeInteractionArea](https://github.com/ThorStarlord/atlas-midgard/blob/6aa20c8ea0a5bade61e39f634573d78309898cfb/game/scripts/world/ordinary_life_interaction_area.gd), [OrdinaryLifeHud](https://github.com/ThorStarlord/atlas-midgard/blob/6aa20c8ea0a5bade61e39f634573d78309898cfb/game/scripts/world/ordinary_life_hud.gd), and [CompanionBondArea](https://github.com/ThorStarlord/atlas-midgard/blob/6aa20c8ea0a5bade61e39f634573d78309898cfb/game/scripts/world/companion_bond_area.gd). The historical scene has CivicDisagreement with an ordinary observation and SigridBondMoment with a progression-linked relationship moment. The former exposes a Roadwarden/Greenward keeper disagreement about two Burrowback carts passing and a proposed cut affecting a Reedwing nesting corridor and wet gardens. The latter describes Sigrid letting another competent steward choose a brace sequence, staying to help physically but not taking over the decision. Its unavailable_text refers to the Ruined Causeway becoming shared history. Source code and authored text are not a fresh runtime observation. No claim about latest Atlas or current eligibility follows.

The [Civilizational Identity](https://github.com/ThorStarlord/atlas-midgard/blob/6aa20c8ea0a5bade61e39f634573d78309898cfb/docs/world/civilizational-identity.md) values ordinary competence independent of the hero. [Sigrid](https://github.com/ThorStarlord/atlas-midgard/blob/6aa20c8ea0a5bade61e39f634573d78309898cfb/docs/characters/sigrid.md) is a canonical route steward, whose civilian competence includes evacuation staging and noticing future social costs of small route defects; direct or AI control does not change her identity. The [earlier Passing Place workpiece](../normal-use/2026-12-02-generative-intellectual-composition-the-passing-place.md) proposes a tabletop demonstration that generates a joint field inquiry without settling the route. Its original full candidate and compact rendering are strong existing alternatives. Do not repeat it as a new discovery or assert it was adopted.

The new question is how to develop **a complementary pair of optional intellectual experiences** without making the player perform or endorse an institutional decision, requiring a specified visiting order, or conflating observation with progression. A compelling written narrative could make the two encounters consecutive scenes. The game-specific accomplishment is different: make each independently meaningful, with a complementary understanding available if both are encountered. The existing affordances and standards matter.

### 2.2. Actual interaction contracts as creative material

| Historical source owner | Source-visible behavior | Creative implication |
| --- | --- | --- |
| OrdinaryLifeInteractionArea | Human body enters, prompt shown; world_interact displays fixed detail; exit clears prompt. No persistent progression call in this script. | CivicDisagreement is an optional read-only observation at this scope. Repeat or skip is legitimate; do not assume it records a visited milestone. |
| OrdinaryLifeHud | show_prompt supplies "L — observe"; show_detail says "Observed"; clear_prompt restores idle. | A short title, summary and detail are actual available expression channels, not dialogue branches, choice buttons, sequence trackers or proof that text fits onscreen. |
| CompanionBondArea | Human body enters; queries Progression/profile and catalog eligibility/completion; _remember_moment can record a companion relationship milestone; otherwise displays unavailable/remembered. | Sigrid's bond is a different interaction and standing. Preserve the actual eligibility owner, previous remembered state, failed record handling and source text. Do not infer that civic observation unlocks it. |
| CivicDisagreement and SigridBondMoment | Separate scene nodes using the respective scripts, with their own title/summary/detail | Their content can complement without requiring a persistent cross-node dependency. |

No runtime was executed, no complete graph/coverage claim about other scripts follows. The actual source does not establish arbitrary two-player interaction or correct input focus under every possible overlap; those are unassessed. It does establish that adding sequential dialogue choices, an event flag or a cross-encounter gate would be a new design, not merely writing better text.

### 2.3. Construct an alternative expression of the existing encounter

**Original proposed replacement for CivicDisagreement only; do not apply it.** Aim: demonstrate how two independently competent stewards invite one another's judgment rather than merely bargain, while retaining unresolved real conditions. Keep the existing node, field contract, ordinary observation role, and source's material concerns. Keep the Sigrid bond moment's actual text and gate untouched.

```text
interaction_title:
  What each knows

summary_text:
  A Roadwarden and a Greenward keeper have two maps open on a stall.

detail_text:
  The Roadwarden has marked the place where two loaded Burrowback
  carts would need to pass during an evacuation. The Greenward
  keeper has drawn the Reedwing nesting corridor and the edge of
  the wet gardens. He asks her where a new cut might undermine the
  bank. She asks him where a waiting cart would leave room for the
  next one. Neither can answer the other's question from their own
  map. They agree to walk the route with a driver. The proposed cut
  remains only a pencil line. Nobody asks you to choose a side.
```

This is display copy, not executable scene code, no measured UI fit, new canon or guaranteed effect. The earlier Passing Place candidate uses carts, a reed and a tabletop counterexample to make the conflict intelligible. This version instead foregrounds the **two maps and complementary limits of expertise**: the keeper's observation changes what the road design must account for, and the Roadwarden's inquiry changes what a waiting proposal must establish. It compresses the earlier deeper insight into a short independent observation. The actual current short original may be stronger for atmosphere and economy. The compact Passing Place text may better dramatize emergency simultaneity. Do not force replacement. The new constructed object is useful to the author as a distinct candidate and supports concrete comparison.

Sigrid's unchanged bond description makes a different relation visible: someone can retain physical participation while transferring actual decision ownership. It is not a reward for observing the two stewards, and its historical profile eligibility must remain independent. Together the two encounters can express an intellectual ecology: different expertise changes what can be jointly understood; authority may also be distributed without withdrawing help. Each concerns a different social accomplishment. The analogy is interpretive, not a claim about observed player meaning.

### 2.4. Prospective experience comparison, not a runtime test

Work a domain-specific design contrast on the actual available affordances:

| Plausible receiving context | Intended contribution and preserved boundary |
| --- | --- |
| Civic observation only | A coherent small glimpse of local competence; no quest or expectation that the player settles it. |
| Bond moment eligible and visited first | The unchanged moment already has meaning about shared authority. The civic observation, if later visited, adds an independent example of complementary expertise. |
| Civic observation first, bond later eligible | The civic question stands alone. The bond can add a different personal relation; no claim that the first observation caused eligibility. |
| Bond not eligible, previously remembered, or record fails | Preserve the existing source behavior and uncertainty; do not treat civic observation as a substitute completion or alter the relationship ledger. |
| Re-observe, skip both, or use ordinary direct movement | No new persistent obligation, forced endorsement, fabricated history or player punishment. The creative pair is optional. |

The same expressive content cannot be assumed to work in every context. The design deliberately avoids dependency on order. It can still fail if text is too long, the HUD prompt is unreadable, the encounter is uninteresting, or a player interprets it differently. Those need appropriate actual observation if a target-authorized implementation is later selected. A strong direct alternative is retain the existing concise CivicDisagreement. A new interactive choice or joint investigation quest would be a larger independent game-design responsibility with different authority and consequence, not the warranted result here.

**Substantive accomplishment:** the receiving creative practice produced actual text, compared real interaction roles, derived a useful new distinction between independent complementary observations and progression-linked interaction, and preserved the existing game's intended agency and boundary. The design is original proposal material developed within Sensemaking; no Atlas mutation or new decision is made.

## 3. What the two practices teach about the six competency inquiries

| Inquiry | Concrete intellectual result |
| --- | --- |
| Constitution | Both meaningful results require several relevant powers, but their unity comes from their distinct accomplishments and standards, not Skill invocation. |
| Specialization | Whole-tree identity and local preservation constitute the software judgment; interaction affordances, character/world intent and player agency constitute the design. Neither domain's evidence transfers to the other. |
| Mastery | A mature practice can adapt to changed source or receiving conditions and preserve a strong simple alternative. No single generated workpiece proves dependable mastery. |
| Repertoire | Actual source comparison shows eleven changed references alongside one changed entrypoint. Developed creative/domain content and safe access are distinct; the resource must also be usable and appropriately appropriated. |
| Formation | The software object becomes safe receiving availability rather than file copying; the creative object becomes optional independent experience rather than a sequential written scene. These are actual conceptual and authored transformations, not a measured change in a receiving actor. |
| Ecology | Delivery can enable access to domain/cognitive resources, and domain practice can produce examples and countercases for the repertoire. Their contributions remain separate, with real costs, standards and authorities. |

One productive general relation emerges: *preserve a meaningful accomplishment while varying the actual conditions of its availability or expression.* In software, preserve local content and verified intended source while changing version. In game design, preserve the civic observation's agency and the independent milestone's standing while changing expressive relation. The necessary conditions and evidence in each domain differ. The new guides embody the relation rather than only assert it. They do not prove a universal causal mechanism or transferable expertise.

## 4. Retained competency-development intervention

Compare credible routes:
- Continue only abstract family classification. Decline: it cannot show which domain operation or accomplishment changes.
- Create a comprehensive new Skill per competency or a new installer/interaction manager. Decline: existing sources and methods support these bounded intellectual results; no new product requirement follows.
- Develop the six explanatory inquiries through actual source-bound practice, retain substantive domain guidance and integrate a portable competency-formation contrast in existing resources. Select. This creates reusable intellectual material and preserves direct work.
- Claim general mastery or run independent comparison now. Decline: the user's goal is conceptual and substantive construction; independent qualification is a different question and needs actual appropriate conditions.

Integrate the specific software receiving distinction and the game-design affordance/experience distinction in the existing context resources, and the general accomplishment/constitution/variation/formation operation in Capability and Skill Design and Adaptive Skill Composition. Keep the domain examples self-contained; optional framework links are provenance rather than install-time prerequisites. These enrich the repertoire; receiving use remains unestablished.

No knowledge-store entry, target modification, release, deployment, native loading, new evaluation or qualification is authorized or performed. This closes the six authorized inquiries at source-construction level and answers the previous receipt's question about a worthwhile practice through two actual intellectual workpieces. It does not close the broader ontology or convert it into an infinite package backlog.
