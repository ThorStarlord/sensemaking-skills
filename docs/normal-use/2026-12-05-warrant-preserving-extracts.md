# Warrant-preserving extracts: what makes delivered material productive

**Status:** retained intellectual workpiece, docs only. It builds on the vNext handoff study and its [fidelity correction](2026-12-05-determinant-handoff-exchange-evidence/dispatch-1284-fidelity-correction.md). It records one reciprocal exchange between two fresh subagents, and the guidance it produced. It is not a reliability test, a comparison with a direct agent, or evidence of collective emergence.

## 0. Decision note

- **Question.** What makes material delivered from one agent productive for another agent's judgment, and when does an abridgement mislead?
- **Sources.** The exchange workpiece and its evidence folder; the fidelity correction; the ontology's SKD-06, SKD-09, SKD-10 and SKD-18 rows; the worked inquiry's sections 3 and 4; `practical-agent-architecture-v0.md` sections 2, 3 and 9; `evidence-and-closure-v1.md` sections 4 and 6; and the separation rule in `skills/repo-sensemaker/SKILL.md`.
- **Decision.** One distinction is adopted as a way of judging delivered material: *carried* versus *claimed*. It is applied as prose guidance in three places (section 4 below). No checker, field, format, Skill or harness is built. The reason is that the exchange showed the distinction cannot be verified from inside a pasted message. Verification needs a path the receiver can open.

## 1. The synthesis problem

Subagent handoffs recur in this repository's evaluations, and the vNext record shows a representation defect that a placeholder count does not catch. The problem was chosen because it needs two kinds of contribution: a conceptual distinction, and a concrete constraint from the design of real delegation. Each should be able to change the other.

## 2. The reciprocal exchange

Two fresh subagents worked from file paths, not pasted text. Each read its own files, and neither saw the other's output. Their outputs are retained in [reciprocal-exchange-outputs.md](2026-12-05-warrant-preserving-extracts-evidence/reciprocal-exchange-outputs.md).

**The investigator's distinction.** A delivered artifact *carries* a decision-bearing element when the receiver can find its content and, where the verdict depends on it, its grounds, in the text actually sent. It *claims* an element when it labels or points at one ("verbatim", "complete", "checked", "see file/lines"). Abridgement is not the defect. Condensed text that says so and keeps the needed distinctions can be productive. Abridgement under a completeness label is misleading.

**The designer's constraint.** A receiver can verify carriage only when it can open the source. The dispatch-1284 pattern is a pasted brief labelled verbatim, with the source on a branch the receiver cannot open. The receiver cannot find the omissions from inside the paste. Its "verbatim" label is therefore uncheckable, and the only available response is to report it as unverified. The designer also showed that a rule triggered only by a missing or pointer-only input does not fire for an abridged paste.

**What the exchange changed.** The investigator's distinction survives, but the designer's constraint splits its operative test in two:
- *Path-passing* makes carriage checkable. A receiver that can open the exact file verifies what it has.
- *Pasting* makes carriage uncheckable. The operative test becomes disclosure: the sender declares what it passes, and the receiver reports any "verbatim" or "complete" claim it could not check as unverified.

The investigator also offered a countercase, and it changed the distinction. Dispatch 1284 is misleading under the test: its "verbatim" label is false, and it lacks the enact-versus-recommend sentence. But the proposal it judged had already excluded the moratorium, so the dropped sentence did not bear on the verdict asked for. That verdict may stand although the input is defective. Adequacy is therefore relational. It depends on the verdict, not on the input alone. The distinction is restated accordingly: carriage is judged against the verdict that depends on it.

The reverse case also holds. A faithful, labelled copy of the source brief would carry its Section 11 bundling. A receiver who accepted it could reach an unsound verdict with carriage complete. Carriage is necessary, not a guarantee of a sound verdict.

**Net result.** The distinction is now: *a delivered artifact must carry the elements its verdict depends on, and its labels must be true of what was sent. Where the receiver cannot check either, it reports the claim as unverified, and it warrants a conclusion only for what it received.*

## 3. Reconciling the determinant principle

The owner asked for four distinctions. The worked inquiry at [skill-system-intellectual-activity-worked-inquiry-v2.md](../semantic-architecture/skill-system-intellectual-activity-worked-inquiry-v2.md) (section 4) already separates the conditions of activity, discriminating variation, feedback, local transformation, resource development and later practice. This section maps the four distinctions onto those, rather than re-deriving them.

- **Necessary conditions of successful activity.** This is the activity condition. For the placeholder failures, the condition was absent. No variation of a determinant is needed to describe that.
- **Variables that discriminate whether a capability is exercised.** This is discriminating variation. The retained narrow test-design check is that a success signal must show its determinant is present. The single-field perturbation (for example `is_demonstrated_weakness`) was proposed and not executed. Per the owner's instruction, it is not run here to rehabilitate the rejected hypothesis.
- **Meaningful variation in intellectual activity.** The vNext record supplies no changed question or input that could reveal a relation. Meaningful variation remains a possibility, not an observation.
- **Developmental transformations of resources, practice and operative conditions.** The round-two revision is a *local transformation*: a same-context change in the reader's answer, not durable independent learning. Reviewed write-back into guidance would be *resource development*. It has not happened. *Later practice* is not established.

**Write-back is one channel, not the universal mechanism.** A specification can preserve an improvement, so reviewed write-back is a real route to persistence. Intellectual activity can also change through interpretation, criticism, invention, practice and altered enabling conditions. The vNext record does not settle which of these is the operative one, and the owner's instruction is not to conclude that write-back is universal.

## 4. What changed in the guidance

The smallest improvement that the exchange warrants is prose in existing references:

- **`practical-agent-architecture-v0.md`, section 3.** One paragraph: an unresolved premise blocks only the targets whose warrant depends on it.
- **`practical-agent-architecture-v0.md`, section 9.2 (new, "Declared inputs").** Pass a durable path when the receiver is authorized to read the exact artifact. Paste only when it cannot, and say so. A summary is never called verbatim. A pasted copy the receiver cannot compare with its source is reported as unverified. A missing or pointer-only required input stops the responsibility and is reported, with no substitution and no search for a prior answer. The rule is conditional, not a restriction on repository investigation.
- **`evidence-and-closure-v1.md`, section 4.** A recommended next step that bundles an evidence-resolved fix with an owner-decision recommendation is split before action, following the separation rule `repo-sensemaker` already states.

**Deviations from the designer's proposal.** The designer numbered its subsection 9.1, but section 9.1 already exists ("Organization boundary"), so the text is numbered 9.2. The paste-unverified sentence from the designer's failure case is included. The section 3 paragraph is placed after the dependency example, where a reader meets the principle.

**Left out, deliberately.** No five-term fidelity taxonomy in guidance, because "adequate" and "defective" describe a receiver's conclusion, not an input, and a list would read as a schema. No byte-length or hash check, which would be a checker. No edit to `repo-sensemaker/SKILL.md`, because its separation rule sits under a boundary-rule change that is a separate decision. No placeholder detector, which the owner declined to build.

## 5. What this does not establish

- It is not a reliability test. The sample is four manual pastes, and the exchange had no controlled comparison with a direct agent.
- Neither verdict (1284's `pursue_narrowed`, 1375's split) has been tested against the complete brief. The source brief's nine evidence quotations are unchecked and are not relied on here.
- The 1375 input is not retained, so its representation is unverified.
- The new guidance has not been exercised by any real delegation. Whether future delegators load it and act on it is an appropriation question that this record cannot answer.

## 6. What new developmental possibilities this creates

- **Declared extracts as a deliberate practice.** A scoped extract with stated omissions can be more economical and more focused than a full copy. That is useful where a receiver's question is narrow, provided the omissions are declared. Test: one real delegation in which the sender declares an extract and the receiver reports what its conclusion can warrant. Not started; it needs an owner decision on which real repository task to use.
- **Verdict-indexed adequacy.** A receiver could state, for each verdict, which omitted elements it could not check. That would make the owner's deferred withheld-brief experiment meaningful, because it would test a specific claim rather than the presence of a message. Deferred by the owner.
- **Appropriation.** The first real evidence of uptake would be a future delegation that cites section 9.2 and declares its input. Until one exists, the guidance is an authored resource, not a demonstrated improvement.

The vNext prototype remains paused. Nothing here reopens it, promotes it, or resumes PR #164.

## 7. Verification

Documentation-only change under the construction policy. No unit or pytest run was added or run locally (NOT_RUN). Source and diff inspection: each claim about the dispatch was checked against the retained files and the source comparison in the fidelity correction. The ontology row IDs were checked against `skill-system-ontology-v2.md`. The anchor in the exchange workpiece points to this file's section 3.
