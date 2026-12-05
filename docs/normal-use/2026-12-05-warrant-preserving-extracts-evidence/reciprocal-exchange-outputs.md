# Reciprocal exchange outputs (2026-12-05)

Two fresh general-purpose subagents, each with no prior conversation context, worked from file paths rather than pasted content. Each read its named files itself and was instructed not to edit, create, delete or commit anything. The text below is each subagent's returned output, kept as returned. The orchestrator's later edits are recorded only in the workpiece.

Investigator: develop a distinction about what makes delivered material productive. Designer: draft the smallest guidance addition. The designer did not see the investigator's output, and the investigator did not see the designer's.

## Output A: investigator (distinction for productive extracts)

**(a) Distinction: carried versus claimed.** A delivered artifact *carries* a decision-bearing element when the receiver can find its content, its distinction and, where the verdict depends on it, its grounds in the text actually sent. It *claims* an element when it labels or points at one ("verbatim", "complete", "checked", "see file/lines"). Merely present material carries none of what the verdict turns on. Productive material carries what the verdict turns on, and its self-descriptions are true of what was sent or openly marked open (SKD-06: the receiver acts on meaning, not the file). Abridgement is not itself the defect: condensed text that says so and keeps the needed distinctions can be productive. Abridgement under a completeness label is misleading. A delegating agent can act on this by asking, of each element the verdict turns on: is it in the message or only referred to, is each label true of what was sent, and are unfilled grounds named? It is warranted when the verdict bears on a consequential decision, when the text was derived (retyped, condensed, hand-pasted), or when the source has open grounds. It is not warranted for a byte-identical copy of a fully grounded artifact used only for presence.

**(b) Classification.**
- **1265 and 1365 (placeholders): absent.** Nothing is carried, so there is nothing to judge. Neither receiver fabricated the brief: 1265 labelled its verdict non-canonical, and 1365 stopped and flagged contamination. (From the workpiece's description; prompts not opened.)
- **1284: misleading.** About 51% of the words are kept. The Section 11 contrast between enacting and recommending, Section 14, the fog rationale and three evidence entries are gone, and the six remaining evidence entries are still placeholders. The "verbatim" label is kept.
- **Source 01: complete text, ungrounded.** Its decision-bearing content is carried, including its own Section 10/11 contradiction, but all nine Section 8 evidence elements are only claimed. This is a grounding defect in the source, not a transit defect. A faithful copy carries the same placeholders; only filling or checking the grounds at source repairs it.
- **1375 input: unclassifiable.** Its output claims a verbatim paste, but the input is not retained. The distinction returns "unknown", and the claim stays a claim.

**(c) Countercase.** Under the distinction, 1284 is misleading: the "verbatim" label is false and the contrast is gone. Yet the proposal it judged had already excluded the moratorium (workpiece, section 1), so the dropped contrast, which concerns the moratorium, did not bear on the verdict asked for. That verdict may stand although the input is defective. Relative to the verdict, the input was adequate; the false label still needs correcting. The reverse also holds. A faithful, labelled copy of 01 would carry its Section 11 bundling, and a receiver who accepted it could reach an unsound verdict with carriage complete. Carriage is necessary, not a guarantee.

**(d) Cannot establish.**
- Whether any verdict (1284's `pursue_narrowed`, 1375's split) is correct. The record never tests them against the complete brief.
- Whether 01's evidence claims are true. No quotation was checked.
- Whether 1375's input was faithful.
- That carriage causes productive reception. It is necessary, not sufficient (SKD-09: a transferred file may leave the receiving object unchanged). The sample is four manual pastes, and 1375's prompt framed Section 11 and carried an explicit search bar, so framing and carriage are confounded.
- How 1284's text was produced, or how much abridgement is acceptable in advance.

**(e) Access log.**
1. `normal-use\2026-12-05-determinant-handoff-exchange-evidence\dispatch-1284-fidelity-correction.md`: lines 1-97, whole file.
2. `normal-use\2026-12-05-determinant-handoff-exchange.md`: Grep for heading lines; Read lines 1-70 and 138-155.
3. `semantic-architecture\skill-system-ontology-v2.md`: Grep for SKD-05, SKD-09, SKD-10, SKD-18, artifact, object, warrant (case-insensitive); Read lines 20-49, 45-52, 78-125, 145-164. Lines 5 and 15 were seen only as Grep matches.
4. `semantic-architecture\skill-system-intellectual-activity-worked-inquiry-v2.md`: Grep for heading lines; Read lines 42-90 (sections 3 and 4).

Not opened: brief `01`, the four dispatch prompts, and any ontology or workpiece text outside the ranges above.

## Output B: designer (smallest guidance addition)

**(a) Proposed text.** Placement: two insertions in `skills/using-sensemaking/references/practical-agent-architecture-v0.md`. The first paragraph goes in section 3 after line 154. The subsection goes after line 398, before the "Cognitive division of labor" heading.

```text
An unresolved premise blocks only the targets whose warrant depends on it.
Responsibilities whose warrant does not depend on it may proceed, with the
residual uncertainty stated.

### 9.1 Declared inputs

When a delegation names an input artifact, give its existing durable path.
If the receiver is authorized to access that exact artifact, pass the path
rather than pasting contents. Paste only when the receiver cannot reach the
path, and say so.

The sender states what it passes: an exact copy, an intentional summary or
excerpt (naming what was omitted or condensed), a pointer, or nothing. A
summary is never called verbatim, complete or "exactly as produced"; those
words are reserved for a byte-for-byte copy of the named source.

If a declared required input is missing or pointer-only, and the
responsibility must consume it without re-investigation, stop that
responsibility and report the missing prerequisite. Do not substitute another
input, regenerate the artifact, or search for a prior answer to stand in for
it. This does not restrict repository investigation that the responsibility's
own scope calls for.

The receiver reports what it actually had (exact, summary, pointer or absent)
and what its conclusion can warrant from that. It claims completeness or
verbatim status only where it could check that; a sender's exactness claim it
cannot check is reported as unverified. Its conclusion is warranted only for
the content it received.
```

**(b) Deliberately left out.**
- Nothing already present is restated: the warrant-target distinction (section 2), "worker recommendation != parent decision", "recommendation fields are not commands", and the section 9 stop-condition list.
- No edit to `evidence-and-closure-v1.md` section 6. Its "retry/fallback policy != permission to change responsibility" covers responsibility changes but not input substitution. The new text names that case. A cross-reference is optional.
- No edit to `repo-sensemaker/SKILL.md`. Its lines 435-441 are the owner-intent case of the new section 3 sentence. That file requires Boundary Rule 3 to change in step, so editing it is a separate change.
- No fidelity taxonomy from the dispatch-1284 table. "Adequate" and "defective" describe a receiver's conclusion, not an input, and a five-term list would read as a schema.
- No byte count, length or hash check. That would be a checker. "Byte-for-byte" appears only as a definition.
- No duty to refuse input that is present but abridged. The owner's trigger is "missing or pointer-only", and extending it requires the receiver to detect abridgment, which it usually cannot do.

**(c) Where the text fails.** Take the dispatch-1284 pattern. The parent pastes a 20,355-byte brief prefaced "verbatim", and the source sits on a branch the receiver cannot open. The 9.1 trigger does not fire, because the text is present rather than missing or pointer-only. The receiver cannot compare the paste to the source, so the sender's "exact copy" label is uncheckable. The abridgment (three dropped evidence entries and the enact-versus-recommend sentence) is not visible from inside the paste. The text yields an accurate "unverified" and a conclusion warranted only for the content received, but it does not prevent a wrong verdict. Only path-passing makes the check possible, and only when the receiver can open the path. The proposal is therefore a disclosure rule for pasted inputs, not a verification rule.

**(d) Access log.**
- `practical-agent-architecture-v0.md` lines 52-156 (offset 52, limit 105)
- `practical-agent-architecture-v0.md` lines 362-432 (offset 362, limit 71)
- `evidence-and-closure-v1.md` lines 140-190 (offset 140, limit 51)
- `evidence-and-closure-v1.md` lines 178-192, the end of file (offset 178, no limit)
- `repo-sensemaker/SKILL.md` lines 370-445 (offset 370, limit 76)
- `docs/normal-use/2026-12-05-determinant-handoff-exchange-evidence/dispatch-1284-fidelity-correction.md` lines 1-97, whole file

No other files were read. Paths cited inside these files (`artifact-contracts.yaml`, the retained dispatch input, source `01`) were not opened. Nothing was edited, created, deleted or committed.
