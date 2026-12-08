# Software Package Ecosystem — Opportunity Landscape

**Date:** 2026-12-08. **Status:** OWNER-AUTHORIZED DOCUMENTATION OF DIVERGENT EXPLORATION ONLY. Retention of this exploration is authorized; no alternative, package portfolio, architecture, runtime, marketplace, roadmap, extraction, shared-knowledge admission or new implementation is selected or authorized by this record. Alternative G receives greater conceptual depth at the owner's request, not a comparative victory.

**Target:** Sensemaking as the product described in `ThorStarlord/sensemaking-skills`. The initial documentation search inspected [revision 90e5dd0](https://github.com/ThorStarlord/sensemaking-skills/tree/90e5dd09914e5c353b18d42a9e3ebca66ff38c6d); governing ADRs and local documentation instructions were re-read from main on 2026-12-08. A separately named `ThorStarlord/sensemaking` returned 404; no claim about that repository is made.

**Method:** broad combined idea-led/repository-led divergent exploration, followed by focused conceptual development of G. See [Divergent Exploration](../../skills/divergent-exploration/SKILL.md). Product-portfolio examples below are prospective illustrations, not audits of their current code or verified extraction candidates.

## 1. Existing commitments and opportunity

- [ADR 0037, Packages](../adr/0037-domain-general-cognitive-development.md#cognitive-and-extension-boundaries) explicitly distinguishes cognitive domain packages (knowledge and methods) from independent interoperable executable software packages, including possible game-genre libraries.
- [ADR 0038](../adr/0038-long-horizon-adaptive-strategic-development.md) governs Long-Horizon Adaptive Strategic Development: reciprocal domain and cognitive development, with software product development the flagship practical priority.
- [Product strategy](../product-strategy.md) preserves the distinction and does not authorize a package marketplace or execution runtime. [Skill Contract Manifests and Domain Packs](../semantic-architecture/skill-contract-manifests-and-domain-packs.md) describes current Domain Packs as reference manifests for implemented Skill contracts, not executable packages.
- [2026-11-13 reconciliation](../../artifacts/history/2026-11-13-domain-general-cognitive-thesis-reconciliation.md) deferred game-genre libraries and a generic package platform absent authentic consumers and further warrant. Deferral is not rejection. [ADR 0029](../adr/0029-current-product-boundary.md) continues to govern the implemented product boundary.

The seed is not simply packaging the existing CLI or distributing Skills. It is a possible ecosystem in which intelligent agents developing actual software products can discover, select, adapt, compose and sometimes contribute reusable independent executable capabilities alongside intellectual resources. Distinguish source-grounded documentation of the possibility from its unassessed implementation and value.

Merit: repeated valuable development could accumulate transferable intellectual and technical capital. Demerit: creating a library catalogue or abstraction layer without beneficiary demand could dilute the product's distinctive intellectual purpose and generate maintenance debt.

## 2. Seven distinct conceptions

| Alternative | Unit and value mechanism | Preconditions and significant risk |
| --- | --- | --- |
| A — Reusable component libraries | Independent functions, libraries, components or services reduce repeated implementation. | Stable enough common need and viable maintenance; existing libraries may be superior, and interfaces may overgeneralize. |
| B — Software product families | Coherent interoperable families of capabilities support architectural reuse for a class of products (RPGs, narrative systems, learning platforms). | Common domain relationships with explicit variation points; shared assumptions can homogenize products or create lock-in. |
| C — Cognitive-executable companions | Optional specialist knowledge, design methods and ontologies paired with software resources support informed selection and adaptation. | Cognitive independence from a favored implementation; companion may become a sales pitch or rationalization for the library. |
| D — Generative software packages | Parameterized construction, reference implementations, transformation or scaffolding mechanisms support genuinely different product designs. | Important variability is understood and generated output remains inspectable and maintainable; abstraction and generation complexity may exceed direct construction. |
| E — Evolutionary software packages | Develop within an authentic product, discover transfer opportunities, then selectively extract or generalize with another real consumer. | Actual demand and separation of stable mechanisms from local semantics; early coupling or costly extraction may defeat reuse. |
| F — Product development accelerators | Larger optional foundations combining components, example integrations, design resources and verification shorten the route to a valuable product. | A bounded product class and meaningful freedom to replace the foundation; template-driven sameness or hidden technical debt. |
| G — Generative software ecosystem | Interacting products, independent executable and generative resources, cognitive resources and attributable developmental experience create opportunities for cumulative productive capacity. | Recurring productive relations and net benefit across distinct actual products; ecosystem governance, security, compatibility and maintenance may overwhelm benefit. |

A–C are close elaborations of the documented package distinction; D–G are prospective extensions. They are neither a sequence of maturity levels nor mutually exclusive: e.g. E may produce A, B may coordinate A without central runtime, C may make D adaptable, and F may compose resources without owning them. G is one possible organizing conception for those relations, not proof that all are necessary.

## 3. Alternative G — Generative Software Ecosystem

### 3.1 Intended beneficiary experience and three dimensions

A beneficiary delegates development of a distinctive software product. The active agent understands the product, evaluates relevant external and internal resources, constructs the appropriate capability, and reconciles experience. A subsequent agent developing a different product can discover a resource, understand its affordances and limitations, choose it, adapt it, replace it or reject it, and reach a worthwhile result with less rediscovery or better quality. The original product need not depend on the ecosystem's central availability. This is an intended experience, not observed behavior.

A proposed extension of ADR 0038's reciprocal model distinguishes three related objects of development:

1. **Product development:** valuable concrete products and their beneficiary experiences.
2. **Intellectual development:** attributable understanding, competence, methods, judgment and creativity of agents.
3. **Generative resource development:** independent reusable resources that expand future construction possibilities.

The third is an exploratory extension, not a revision of the ratified two-object principle. Product development generates experience and possibly reusable assets; intellectual development improves the judgment used to create, select and adapt assets; assets can expand what products are feasible to construct and what agents can learn through real activity. An isolated successful product is independently valuable even if nothing should be extracted. A resource can be valuable without cognitive improvement, and cognitive learning can occur without producing any package.

### 3.2 Resource ecology — distinct kinds and relations

| Resource | What it contributes | What it does not establish |
| --- | --- | --- |
| Cognitive resources | Specialist Skills, explanatory domain models, ontologies, design and evaluative methods | An executable implementation or authority to select it |
| Executable software resources | Independently usable libraries, engines, algorithms, services, components, interoperability adapters | Product fit, design quality, safe integration or cognitive benefit |
| Generative resources | Inspectable reference architectures, composable scaffolds, transformation tools, configurable construction mechanisms and design alternatives | That one generic generator fits every product; may be cognitive, executable or a composition |
| Developmental experience | Source-linked lessons, counterexamples, design rationale, applicability conditions, failed reuse and evaluation evidence | Shared truth or automatic promotion of agent-local learning |
| Product portfolio | Actual environments and beneficiaries where resources are consumed, tested, developed and occasionally contributed | Automatic entitlement to extract, mutate or republish third-party assets |

Resources may overlap in delivery but their responsibilities remain distinct. A library is not a Skill; a generator is not necessarily a new framework; a lesson is not a package; a product is not merely a test fixture. A useful reference implementation might transfer by reading and selective adaptation without becoming a shared dependency.

Important relationships include: a product **consumes** an independently versioned capability; a cognitive resource **explains** its semantics and alternatives; an agent **adapts** a mechanism to local conditions; experience **supports or challenges** a later use claim; an authorized maintainer **generalizes** a product-derived capability; a new product **tests applicability** through ordinary use. These are conceptual relations, not a proposed schema or automatic routing rule.

### 3.3 How value could compound

The causal hypothesis is not that accumulating packages automatically accelerates development. The proposed mechanism is:

- Start with a legitimate beneficiary objective and concrete constraints, not a demand to maximize resource adoption.
- Discover a credible resource and its alternatives using appropriate cognitive understanding and trustworthy source evidence.
- Adopt, configure, adapt, fork, use as a reference, replace or build directly according to actual product fit.
- Construct and exercise a real product capability; distinguish local success from evidence of transfer.
- Retain conditional insights (including failures and rejected reuse) and identify any recurring cross-product need.
- When authorized and justified by likely consumers, separate reusable mechanisms from local assumptions; choose a suitable dependency, extracted library, reference or independent generator rather than defaulting to a platform.
- Later work supplies evidence of transfer and may change the resource, its guidance or the decision to reuse it.

Three feedback relations matter: product-to-resource (consequential construction reveals stable mechanisms and new demands); resource-to-product (reuse or variation may improve later delivery); experience-to-intellect-to-later-work (judgment and methods may improve from use and counterevidence). Keep learning attributable and shared publication separately reviewed and authorized under ADRs 0037/0038.

The total cost includes discovery, understanding, integration, adaptation, validation, extraction, dependency management, migration, support and foregone alternatives. Reuse is justified only when benefits in actual quality, time, feasibility, risk or future flexibility justify those costs. Existing third-party/open-source resources and direct implementation remain credible alternatives. More packages, more installations and more dependency edges are not success measures.

### 3.4 Concrete hypothetical workpieces

**RPG product family.** A party-oriented RPG needs encounters that create meaningful tactical decisions. A candidate resource might implement ability effects and explicit combat state transitions, with optional cognitive guidance on encounter dynamics and example integrations. A different tactical RPG might reuse the state model but replace timing, AI and progression; an action RPG may reject the model entirely. The transferable abstraction must be earned through contrasting designs, not imposed on games. A potential contribution could be a small deterministic effect evaluator rather than a whole combat engine. Both distinct game experiences matter more than common architecture.

**Narrative and educational products.** A narrative application and a learning platform might each model ordered activity and conditional progression. The useful transfer could be an independent dependency evaluator or an explanatory pattern, not a universal narrative/learning model: story consequence, pedagogical mastery and authorization have different semantics. If the model distorts either product, retain local designs and share only the proven mechanism or lesson.

**Agent products.** Session continuity or evidence-linked handoffs could be reusable between agent platforms. However, product-specific authorization, ownership, runtime and recovery semantics must remain explicit. The Sensemaking active host agent remains the semantic actor; a reusable orchestration mechanism must not become a hidden competing planner or policy authority.

| Possible environment | Candidate area for inquiry, not extraction finding |
| --- | --- |
| `atlas-midgard` | RPG combat, quests, world state, encounter and progression mechanisms |
| `auteur` | Narrative state, character relationships, timelines, story architecture |
| `metamorfose-edutech` | Learning progression, game mechanisms, educational experiences |
| `deepseek-harness` | Sessions, coordination, developmental supervision and handoffs |
| `sensemaking-skills` | Cognitive resources, semantic understanding, evidence and intellectual methods |

No implementation in these example repositories was inspected for reuse readiness during this exploration. No cross-repository edits or extraction are authorized here. A concrete example establishes intelligibility, not actual commonality, fit or generalization.

### 3.5 Rival ecosystem forms and recombinations

| Form | What changes | Challenge |
| --- | --- | --- |
| Distributed resource network | Existing independent package ecosystems, repos and source-linked descriptions; Sensemaking helps agents judge use; no central registry required. | Discovery and compatibility may be fragmented. |
| Curated first-party portfolio | Maintain a small set of capabilities repeatedly needed by authentic products; optional cognitive companions explain tradeoffs. | Maintenance costs and organizational bias toward first-party code. |
| Domain product families | Shared interoperable domain components with replaceable variation points; product families may have independent owners and technology choices. | Architectural conformity, version coordination, premature generalization. |
| Federated generative workbench | Combine independent references, scaffolds, adapters and generators without one universal execution runtime. | Complexity of composition and generated-code ownership; actual consumers must justify tooling. |
| Reference-and-learning commons | Preserve high-value patterns, exemplars, lessons and source-linked comparison without necessarily maintaining shared executable dependencies. | Less immediate implementation reuse, but sometimes much lower coordination cost. |
| No distinct ecosystem | Use normal package managers, existing libraries and capable direct agents; extract only locally warranted assets. | May miss compounding opportunities; serious comparator rather than a straw man. |

These are viable different organizational forms of G, not prescribed modules. A distributed network may evolve a curated family where demand warrants; a commons can coexist with either. A marketplace, central registry, package schema, unified runtime or dedicated monorepo is not assumed necessary. A strategic counter-thesis could make an executable portfolio a central product identity, but that would require separate owner-level consideration; it does not follow from this exploration.

### 3.6 Boundaries, risks and governance questions

- Preserve independent package ownership, versioning, licenses, security/supply-chain review, data boundaries and maintenance/retirement responsibility where relevant. Discovery and code provenance do not establish trust, licensing or permission.
- An agent must be able to reject the ecosystem's own resource, choose a third-party substitute or construct a bespoke solution; avoid architectural capture and mandatory adoption.
- Preserve product-specific meanings. Shared implementation should not flatten distinctive beneficiary needs into a least-common-denominator domain model.
- Do not claim cognitive development merely because an agent reused code. Intellectual improvement requires attributable later judgment evidence; transfer and product benefit require actual use evidence.
- Prefer actual product work as the probe. A package can be independently worthwhile without a second user if it has other justified value, but multi-product reuse claims need a meaningfully different receiving context.
- Ecosystem participation confers no authority to mutate or publish another repository, install untrusted code, modify shared methods or bypass ADR 0029. No execution platform or new automatic controller is selected.

### 3.7 Expanded definition and forms of generativity

**Generative Software Ecosystem:** an evolving system of independently valuable software products, intellectual resources, executable capabilities, generative mechanisms and developmental experience whose productive interactions may expand the capacity to conceive, construct, adapt and develop future software products.

The following forms of generativity distinguish potential productive operations; they are not a required sequence, numerical maturity scale or hierarchy of value:

| Form | Capability |
| --- | --- |
| Combinatorial | Compose existing resources in new arrangements |
| Variational | Produce materially different realizations of a capability |
| Adaptive | Modify a resource for particular product requirements |
| Architectural | Construct new organizations of capabilities and responsibilities |
| Transformative | Change underlying mechanisms and relationships |
| Developmental | Develop new resources that enable further generativity |

Component reuse, compositional construction, generative construction and ecosystem development have different objects of accomplishment. They are not compulsory stages: a small direct reuse can be superior to a novel generator. Generativity can be cognitive, executable or a productive composition; it is a role rather than a mutually exclusive package class.

The broader domain-general conception is developed separately in [Generative Resource Development](../generative-resource-development.md), including the conceptual distinctions, changed-context transfer counterexamples and three possible relationships between Sensemaking and the ecosystem (participant, enabler, ecosystem product). The owner authorized documenting that candidate strategic extension; no architecture, package portfolio or Level-4 revision is selected here.

## 4. Productive combinations and decision-changing uncertainties

| Combination or question | Why it matters / what could discriminate |
| --- | --- |
| E + A + C: product-derived library plus optional independent expertise | Real second use could reveal whether extraction and cognitive guidance reduce integration and design mistakes. |
| B + D + F: families with alternative generation and accelerators | Distinct product designs should be possible without forcing common architecture. Compare direct build and simpler library composition. |
| G + existing external packages: intelligence over software ownership | Could achieve the intended productive relations without constructing a first-party portfolio. Test discovery, appropriate rejection and fit in normal development. |
| Are products the source, consumers, or both? | Actual cross-product needs, semantics and ownership boundaries matter more than similarity of names. |
| Which resource should transfer: code, reference, method, architecture or lesson? | Different recipients may benefit from different forms; maintenance and adaptation evidence can reverse a reuse decision. |
| Who is the intended beneficiary: the owner's portfolio, any agent developer, domain specialists or external maintainers? | Owner intent changes scope, support, security and distribution obligations. |
| How much variation is genuinely needed? | Contrasting authentic design requirements reveal stable invariants versus local choices. |
| Is there net compounding benefit? | Compare cost and quality of later work with appropriate existing libraries/direct construction; retain negative evidence. |
| What belongs to Sensemaking versus independent products? | ADRs 0037/0038 provide the current cognitive/executable boundary; any material change of purpose or authority needs its own decision. |

## 5. Exploration disposition and possible next responsibilities

This record opens the possibility space and develops G more deeply because the owner asked for elaboration. It does not establish that G is superior or necessary. The original seven branches remain available. Potential next responsibilities include focused conceptual design of a specific ecosystem form, comparison against ordinary open-source reuse, inspection of a concrete consumer pair with authorized source access, or a small warranted construction through an actual product need. A direct build without extraction remains appropriate when it is better. No universal package interface, runtime, roadmap, work package, backlog or mandatory package count follows.

The evidence ceiling is documentary and conceptual. Actual cross-repository applicability, net benefit, maintenance viability, generative effectiveness, cognitive transfer and independent receiving use remain unassessed. Retain the possibility without treating its elaboration as adoption.
