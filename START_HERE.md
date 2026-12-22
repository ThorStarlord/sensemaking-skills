# Start with a concern or an outcome

Sensemaking helps an agent develop a product or other worthwhile endeavor through understanding, prospective discovery, strategic judgment, construction when authorized, and learning from consequential work. It is not a coding-agent runtime and does not grant action authority.

## Use the source directly

You do not need to install Python, a CLI, a Skill profile, or a Campaign to begin intellectual work with a capable agent that can read these files.

1. Give the agent access to this extracted directory (or a pinned repository revision) and to the actual target repository or other authorized working material. Keep the Sensemaking source and the target distinct, even when they are the same repository.
2. Point the agent to [skills/using-sensemaking/SKILL.md](skills/using-sensemaking/SKILL.md). It is the one public entrypoint. The agent reads it and the relevant sibling references from this source, not from an assumed installed version.
3. Give the agent the outcome or a moment that bothered you, along with scope and authority. Use one of the examples below, or your own request. You do not need to choose a reasoning method in advance.

The source distribution contains the canonical `skills/` repertoire, including its local references. Some references to the framework's ontology, historical cases, documentation or scripts outside `skills/` need the full source repository at the same revision. Retrieve decisive missing sources explicitly. Do not assume access, native Skill loading, complete dependency closure, or that a source-only agent can execute an unavailable CLI command.

### Something feels off

If you know what you want to achieve, start there. If you have neither a goal nor a specific concern, ask the agent to orient you to the repository.

You can start with a fragment. Point at the moment you hesitated, even if everything worked.

> Read the supplied `skills/using-sensemaking/SKILL.md`. Something feels off about starting here. Stay read-only. Show me the moment you think I mean and let me correct you.

Try answering this example from Sensemaking itself. Imagine you're about to hand the project to an agent. You haven't named a requirement. Which request would you want the agent to receive?

<details>
<summary>“Perform a bounded repository orientation and identify the most consequential open question worth pursuing.”</summary>

You can already leave the question blank in a first-use handoff. That asks for a bounded repository orientation and a consequential open question. For direct use, ask for that in conversation. If that was your intent, keep the existing default.

</details>

<details>
<summary>“Something feels off about starting here. Stay read-only.”</summary>

Give the agent those words. A first-use handoff also carries them when supplied as the question. Omitting them loses the one clue you have. An agent could correctly find a much bigger strategic issue and leave you stuck at the same step.

</details>

<details>
<summary>Neither. I already handed it over.</summary>

Skip the setup instructions. Show the agent the first line of its reply that made you hesitate, with private details removed. Ask it to trace that line back to your original words and the evidence it used. Where did the meaning change, if anywhere?

</details>

### Try a decision offline

With Python 3.11+ in the source repository, run `python examples/workshop.py`. Choose 1 to judge four real handoffs before revealing recorded behavior, or 2 to compare your own moments. Enter ? for uncertainty. Copy the terminal summary to share it. The script saves nothing. See the [replay](docs/normal-use/design-lab/replay_probe.py).

### Develop a product autonomously

> Use the supplied `skills/using-sensemaking/SKILL.md` and relevant references on the target repository. Develop the product toward the outcome I describe, not just its backlog. Recover its purpose and actual constraints; originate and compare worthwhile product possibilities; choose a direction with ordinary decisions delegated to you. Where I authorize implementation, construct useful changes, verify them under the target's rules and reassess the remaining difference. Preserve higher-level commitments and report any real authority or environment boundary.

### What you should receive over a long horizon

You can ask for the outcome in ordinary language. The default is a short owner summary with a [detailed living brief](skills/using-sensemaking/references/living-development-brief.md) maintained alongside the work. Read the [Sensemaking example](docs/development-brief.md) to see the difference between an owner's commitment, an agent's hypothesis and a result that changed the plan. For an inline review ask to see the feedback section or the immediate implementation in full.

On return, start with the last decision that could have gone differently. Ask what was expected, what happened, which alternative now looks stronger and what the next agent can actually try. The brief should let you check those answers against the product itself.

### Understand the product as an accomplishment in its own right

> Use the supplied Sensemaking entrypoint to develop a substantive understanding of the named product. Explain its governing purpose, beneficiary activities, major mechanisms and their relationships from current original sources. Develop a meaningful contrast or countercondition that tests the explanation; identify material unassessed scope. Return the understanding itself rather than a feature list or an obligatory next engineering task. Keep this engagement read-only.

### Explore the product's developmental possibilities

> Use the supplied Sensemaking entrypoint to develop a landscape of materially different possible futures for the named product. Reconstruct the relevant understanding first, use its actual relationships as material for invention, and develop distinct beneficiary experiences, conditions and consequences. Consider consequential omissions and a credible rival to the first promising idea. Return the landscape without selecting, implementing or ranking a direction unless I ask. Keep this engagement read-only.

These are different intellectual outcomes, not different public controllers. Narrow either request to a particular system or question when that is the intended scope. A selected document or a prior result supplies evidence, not a new scope.

### Understand or design without changing the target

> Use the supplied Sensemaking entrypoint to help me understand this product and develop competing designs for its intended beneficiary experience. Ground your account in the target's actual sources, compare the important alternatives and explain how they change what the beneficiary can accomplish. Keep this engagement read-only.

### Return to an ongoing endeavor

> Use the supplied Sensemaking entrypoint. Recover the governing outcome and the relevant prior decisions, sources and actual results I provide. Check whether their conditions still hold. Use the prior work to develop today's question, rather than inheriting its last task. Continue under the authority I explicitly grant.

For an ordinary bounded repair, ask directly. A full strategic process is not a prerequisite. See the [integrated capability experiences](skills/using-sensemaking/references/integrated-capability-experiences-v1.md) for more examples.

### Develop a successor direction

> Use the supplied Sensemaking entrypoint on the named endeavor and its relevant prior source-grounded arguments, decisions and evidence. Preserve governing commitments and the earlier argument's accountability, but do not assume its selected direction is my current question. Develop what prior accomplishments now make possible, compare meaningful successor conceptions or justify retention, and explain which inherited distinctions actually changed your judgment. Implement worthwhile changes only within my granted authority. Use direct source access where sufficient.

This is an open developmental return, not a requirement to re-originate a settled task. See [generative developmental inheritance](skills/using-sensemaking/references/integrated-capability-experiences-v1.md#generative-developmental-inheritance).

### Understand what accumulated development has made possible

> Use the supplied Sensemaking entrypoint on the target and its relevant actual development history. Develop a source-grounded account of what changed, distinguish new conceptions, changed enabling conditions, changed comparative warrant and actual realized effects, and derive materially different worthwhile successor activities. Preserve the original accomplishment and outstanding obligations. Choose and construct within the authority I grant; do not require me to manage tasks or approve ordinary decisions.

For a concrete, optional beneficiary-facing experience, read the [actual developmental consultation on Sensemaking itself](docs/normal-use/2026-12-11-consequence-centered-development.md). It develops a real current question from accumulated evidence and permits inspection of three consequential countercases. It is authored reasoning, not a required form or a new execution route; direct conversation remains sufficient.

### Develop an independent contribution before comparing interpretations

For an open consequential design inquiry, a sender may provide the original question, governing commitments and decision-bearing sources before presenting a previous proposed answer. The [source-first inquiry packet](docs/normal-use/2026-12-11-evidence-first-inquiry-packet.md) is an actual Sensemaking design commission that can be used directly with a source-reading agent. It intentionally does not include the separately retained answer. Supply material contrary evidence and necessary constraints even if that makes isolation impossible; links are not delivery, source identity is not adequate interpretation, and a separate answer is not proof of independent cognition. When a later contribution is available, compare the actual arguments and develop the common object rather than requiring agreement. For ordinary faithful continuation, use the existing direct or handoff route instead. No extra software or required procedure.

### Develop your own judgment through practice

If you want to work directly on an intellectual problem rather than delegate
it, the optional [Developmental Practice Studio](docs/normal-use/2026-12-11-developmental-practice.html)
contains three actual Sensemaking development cases and a constructed transfer
inquiry. Download the original HTML file from the source repository and open
it locally in a browser. Form a judgment, inspect the reported evidence,
consider a changed condition and revise your reasoning. No agent or package
installation, assessment or approval is required. The page does not transmit
or persist your notes; its local behavior is not evidence of improved
competence. Direct discussion and source reading remain sufficient.
This is not a prerequisite for delegating development.

### Develop and exchange rival product designs

When the graphical view is useful, its optional [Developmental Design Workspace](docs/semantic-architecture/agent-native-graph-viewer-v1.md#develop-and-exchange-provisional-product-designs) lets you develop two evidence-bearing alternatives around a shared intended accomplishment, and prepare a comparison or source-first commission for an agent. A [worked Sensemaking case](docs/normal-use/2026-12-11-integrated-developmental-agency.md) includes a renderable curated view. Direct conversation remains sufficient; the workspace neither selects a route nor grants authority, and no owner participation is required for ordinary delegated development.

## Choose the environment, not a different product

- **Direct source:** the agent reads the supplied canonical files. Suitable for file-reading and repository-connected agents, including environments without a local checkout of Sensemaking. No installation or native Skill-loading claim.
- **Native Skills:** use the [installation guide](INSTALLATION.md) if you want automatic discovery in a supported coding harness. Confirm which source the host actually loads when the distinction matters.
- **CLI-assisted work:** install the matching source revision when you need its optional exact-revision queries, validation or durable handoff/Campaign operations. Keep these operations separate from the agent's semantic judgment.

A source distribution's version alone does not identify the precise Git commit. For a GitHub Actions development artifact, preserve its full checkout SHA and validate the supplied distribution checksum; for a full source archive, preserve its pinned commit locator. Source identity and file delivery are not evidence of a host's behavior or improved reasoning. The full repository is [ThorStarlord/sensemaking-skills](https://github.com/ThorStarlord/sensemaking-skills). Its `GETTING_STARTED.md` contains the detailed human guide, and `docs/product-strategy.md` describes the intended product. Resolve these at the same source revision when they matter.

Implementation, merging, publication, deployment and changes to reviewed shared knowledge remain subject to the user's actual authority and the target's policy. A source archive changes availability, not authority.
