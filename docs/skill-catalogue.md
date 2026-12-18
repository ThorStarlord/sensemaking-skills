# Skill Catalogue

**Status:** descriptive orientation map. It adds no routing, authority, or
selection rule. It is subordinate to each Skill's own `skills/<name>/SKILL.md`,
`docs/system-capability-atlas-v1.md`, and `docs/canonical-vocabulary.yaml`.

The repository ships 70 Skills under `skills/`. This page says what each one
is for and how visible it should normally be. Per the operating discipline,
**choose the responsibility first, then the Skill**; a Skill's existence is not
a reason to invoke it.

Visibility classes (from the System Capability Atlas):

- **Public entrypoint** - `using-sensemaking` is the single public Skill entry under ADR 0034; maintainers may directly invoke specialized procedures.
- **Specialized** - invoke directly only when its bounded responsibility is
  explicitly the task.
- **Conditional/internal** - used at a specific boundary of another flow.
- **Maintenance** - for maintaining the Skills themselves.


## Default cognitive surface

The package still ships the full Skill inventory for compatibility and explicit
specialized use. Normal repository work should begin from a much smaller core:

| Skill | Default role |
| --- | --- |
| `using-sensemaking` | single public adaptive reasoning controller; ordinary and sustained development |
| `strategic-sensemaking-loop` | conditional internal continuation of strategic or delegated terminal missions |
| `repo-sensemaker` | repository-wide diagnosis when current reality is unclear |
| `strategic-repository-analysis` | repository evolution when the future itself is open |
| `output-reconciler` | consequential completed-work claim reconciliation |
| `repair-verifier` | verify a claimed repair against the original finding |
| `handoff` | explicit cross-Skill/context transfer only when needed |

All other Skills are specialized, conditional, maintenance, or domain-pack
capabilities. Their presence in the distribution does not make them part of the
default reasoning path.

```text
shipped
!= default-visible
!= automatically warranted
```

## 1. Public entrypoint, continuation and setup

| Skill | Purpose | Visibility |
| --- | --- | --- |
| `using-sensemaking` | Ontology-grounded adaptive reasoning, metareasoning, prospective discovery, responsibility selection and sustained development. | Single public entrypoint |
| `strategic-sensemaking-loop` | Resume or continue a strategic repository episode or delegated terminal mission under the controller. | Conditional/internal (direct maintainer use allowed) |
| `setup-sensemaking-skills` | Optionally configure a repository for these Skills (agent instructions, contract references, mode defaults, run-log conventions); not a prerequisite for the portable entry. | Setup |

## 2. Repository sensemaking (Level 2)

| Skill | Purpose |
| --- | --- |
| `problem-framer` | Turn a vague idea or repository fog into a structured problem frame. |
| `unknowns-mapper` | Separate knowns, unknowns, assumptions, and risks. |
| `repo-sensemaker` | Diagnose a repository into a Repository Sensemaking Brief (purpose, contradictions, weakest consequential boundary). |
| `repository-semantic-steward` | Establish, recall, audit and reconcile source-grounded semantic understanding; relational verification and architectural exploration when warranted. |
| `workflow-planner` | Compatibility/reference planner for registered workflow definitions. Current selection is compatibility-only by default except explicitly promoted bounded subgraphs. |
| `handoff` | Convert an artifact into a ready-to-copy prompt for the next Skill. Conditional/internal. |
| `architectural-review` | Evaluate a proposed architectural response against principal-engineer judgment. |
| `change-impact-analysis` | Identify what a contemplated or completed change affects and what verification it needs. |
| `output-reconciler` | Verify claims about completed work against durable artifacts (verified / disputed / omitted). |
| `repair-verifier` | Re-run the probe after a docs-contract-reconciliation patch and mark each original finding closed or remaining. |
| `docs-aligner` | Align documentation with implementation; sharpen language; update `CONTEXT.md`. |
| `sensemaking-docs-reconciler` | Challenge this repository's architecture against its docs/registries; changes only after user approval. |

## 3. Strategic repository analysis (Level 3/4 boundary)

| Skill | Purpose |
| --- | --- |
| `divergent-exploration` | Specialized experimental generative inquiry: transform questions, concepts, ends, mechanisms and worlds; no selection or implementation implied. |
| `depth-exploration` | Specialized experimental generative consequence inquiry: develop causal worlds, feedback, experiential and developmental consequences; no selection implied. |
| `convergent-evaluation` | Specialized experimental generative comparative judgment: discover value, transform tradeoffs, develop better choices and determine warranted commitment; selection only within authority. |
| `architecture-synthesis` | Specialized experimental generative construction: coherent arrangements, operative exchanges, cross-scale integration and developmental architecture; proposed design, not approval. |
| `situational-diagnosis` | Specialized experimental explanatory inquiry: reconstruct actual situations, distinguish evidence from the event, contrast mechanisms and locate consequential boundaries. |
| `priority-framing` | Specialized experimental value inquiry: develop beneficiary ends, interacting values, sufficiency, aspiration and developmental criteria; no ranking or adoption implied. |
| `generative-understanding` | Specialized experimental intellectual capability: develop productive explanations, conceptual distinctions and analogical understanding; no mandatory workflow or action authority. |
| `adversarial-review` | Specialized experimental intellectual capability: challenge consequential claims and designs through grounded objections and generative responses; no mandatory workflow or action authority. |
| `failure-mode-review` | Specialized experimental intellectual capability: understand prospective, observed or emerging failure mechanisms, discriminate causes and develop corrective responses; no mandatory gate or action authority. |
| `implementation-planning` | Specialized experimental intellectual capability: develop coherent construction trajectories, intermediate value and dependencies; no mandatory workflow or action authority. |
| `reflective-learning` | Specialized experimental intellectual capability: develop conditional understanding and future intellectual repertoire from actual experience; no mandatory workflow or action authority. |
| `possibility-consolidation` | Specialized experimental intellectual capability: reconcile distinct possibilities, shared foundations and complementary contributions; no mandatory workflow or action authority. |
| `strategic-repository-analysis` | Model current capability state and compare construction paths; name the decision-changing uncertainty. |
| `strategic-repository-reconciliation` | Reconcile returned evidence against a prior analysis without automatic strategy mutation. |
| `multi-repository-strategic-analysis` | Level-3 analysis over an explicitly selected repository set. |
| `owner-decision-capsule` | Package an owner-reserved decision into options and consequences without choosing for the owner. |
| `thesis-review-packet` | Prepare a Level-4 thesis review packet; does not ratify a change. |
| `external-evidence-packet` | Preserve provenance and currentness limits of evidence that lives outside repository authority. |
| `development-strategy-review` | Specialized experimental review: evaluate strategies, roadmaps, architecture decisions and capability realization; preserve sound work and construct better feasible strategies with source-linked findings. |

## 4. Product definition, design and architecture

| Skill | Purpose |
| --- | --- |
| `owner-intent-reconstruction` | Reconstruct and develop governing owner intent from explicit statements, inference and evidence; preserve standing, provenance and unresolved questions. Experimental specialist. |
| `domain-understanding-development` | Develop a coherent explanatory understanding of a domain, its mechanisms, conditions and generative possibilities. Experimental specialist. |
| `product-design-construction` | Construct the intended beneficiary experience, operative relations and discriminating design rationale before choosing mechanisms. Experimental specialist. |
| `product-design-adequacy-assessment` | Challenge the intended product conception against meaningful use and construct a better design where warranted. Experimental specialist. |
| `product-architecture-alignment-review` | Trace intended design to actual arrangement and realization, distinguish gaps, and construct a better alignment where warranted. Experimental specialist. |

## 5. Campaign execution

| Skill | Purpose |
| --- | --- |
| `coding-agent-native-campaign` | Run an approved `coding_agent_native` campaign under the one-word `approve` contract. See [coding-agent-native-campaign.md](coding-agent-native-campaign.md). |

## 6. Optional Product Management domain pack (ADR 0028)

This domain is shipped for explicit product-management work but is not part of the default repository-engineering cognitive surface. Contracts in
`docs/product-management/`, manifests in `skill-manifests/pm/`. Every setup target
installs these Skills with the rest of the 70 unless `--profile entrypoint` is given.
`--include product-management` adds them to that profile.

| Group | Skills |
| --- | --- |
| Customer understanding | `persona`, `interview-synthesis`, `customer-journey`, `ideal-customer-profile` |
| Discovery and hypotheses | `discovery`, `opportunity-tree`, `hypothesis`, `pre-mortem` |
| Definition and delivery | `to-prd`, `user-stories`, `acceptance-criteria` |
| Strategy and planning | `strategy`, `prioritize`, `north-star`, `okr`, `roadmap`, `lean-canvas` |
| Experimentation and fit | `experiment-design`, `ab-test-analysis`, `measure-pmf` |
| Market and commercial | `competitive-analysis`, `battlecard`, `pricing`, `gtm` |
| Launch and communication | `launch-checklist`, `release-notes`, `stakeholder-update` |

`to-issues` is an internal engineering Skill. It is not part of this domain pack
and has no `skill-manifests/pm/` manifest.

## 7. Skill maintenance

| Skill | Purpose |
| --- | --- |
| `usage-researcher` | Behavioral learning loop that evaluates Skill performance in realistic scenarios. |
| `skill-maintainer` | Translate usage research into auditable Skill improvements. |

## 8. Developing intellectual methods

For shared meanings of Skill identity, family, domain expertise, composition and development, see the [unified Skill System ontology v2](semantic-architecture/skill-system-ontology-v2.md), [64-Skill v1 inventory](semantic-architecture/skill-system-inventory-v1.md) and [operative reconstruction v2](semantic-architecture/skill-system-reconstruction-v2.md). Catalogue visibility is a product-role classification, not intellectual nature. Use [Capability and Skill Design](../skills/using-sensemaking/references/capability-and-skill-design-v1.md) to deepen Skill-system understanding itself, develop a whole competency or reconsider packaging; maintenance and method design remain distinct.

For user-facing compound outcomes, see [Integrated Capability Experiences](../skills/using-sensemaking/references/integrated-capability-experiences-v1.md) and [Context Guidance](../skills/using-sensemaking/references/context-guidance-v1.md). They are progressively loaded entrypoint resources, not new Skill IDs or workflow dependencies.

A Skill packages methods; it is not necessarily identical to a single cognitive
capability. The public controller's selectively loaded references and the
specialists' references carry many distinct operations. For deliberate method
invention, adaptation and recombination, see
[Generative Method Design](../skills/using-sensemaking/references/generative-method-design-v1.md).
Observed-defect maintenance and authorized method development are distinct
responsibilities; neither grants itself permission or qualifies cognitive benefit.
The [method-development feedback guidance](../skills/using-sensemaking/references/generative-method-design-v1.md#6-cultivate-a-method-development-feedback-relationship)
connects method delivery, application, SCL and optional specialized maintenance
without making maintenance a default entrypoint dependency.

The owner-endorsed [Skill System — integrated intellectual development](skill-system-intellectual-development.md)
distinguishes packaging, method relationships, integrated capabilities and
developmental trajectories; it explores a use-driven integration/learning
relationship supported by expansion and economy. It is conceptual guidance,
not a new catalogue, controller, routing rule, or demonstrated benefit.

For a method-centered rather than package-centered view, use the portable
[Intellectual Method Portfolio](../skills/using-sensemaking/references/intellectual-method-portfolio-v1.md).
It maps the owner's inquiry activities and complementary intellectual methods
to their current procedures, including conditional
[Priority Framing](../skills/using-sensemaking/references/priority-framing-v1.md) continuity guidance.
Neither changes the shipped Skill count, install profiles or authority.

To request an individual intellectual activity through the existing
controller, with or without a specialized Skill, use the [named-method guide](../GETTING_STARTED.md#request-an-intellectual-method-directly)
through the existing public controller. The portable portfolio remains the
procedural source navigator; user-facing requests are not runtime commands,
new Skill identifiers or an automatic sequence.

## Keeping this page current

Add a row when a Skill is added under `skills/`. Manifests for engineering and
PM Skills are listed in `domain-packs/engineering.yaml` and
`domain-packs/product-management.yaml`; see
[semantic-architecture/skill-contract-manifests-and-domain-packs.md](semantic-architecture/skill-contract-manifests-and-domain-packs.md).
