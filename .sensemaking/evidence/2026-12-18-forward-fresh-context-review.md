# Fresh-context substantive review and remediation (2026-12-18)

Source: a fresh-context reviewer that did not produce the reviewed stages, acting
under `adversarial-review` and `architectural-review` lenses with
`repository-semantic-steward` source checks, as required by
`skills/using-sensemaking/references/fresh-context-substantive-review-v1.md`.
The reviewer was a separate agent context, not an independent human, and read
the typed records, generated views, Skill text, owner evidence and original
source pins directly.

Review target: the owner-directed correction chain at commit
`335c590d0822e94526cb9c4c114ee7c06a1bdd3d` — the revised Stages 2-5, their
findings and alternatives, owner-intent records, projections, the review gate
and the deduplicated STATUS/roadmap.

## Blocking findings

1. **Conflicting owner intent remained.** A current direct-owner preference to
   keep `parallel-competencies` exploratory or lightweight coexisted with the
   new two-part commitment; nothing superseded the old record, while Stage 2
   consumed both and declared two mandatory competencies.
2. **Public contract contradicted the new priority.** The Forward contract and
   `using-sensemaking` Skill text still described Adaptive selection as a later,
   unprioritized capability, while the active roadmap states building it is the
   next priority.
3. **Independent-review claim was not current.** The product-design adequacy
   finding and Stage 4 said the current revision "has been independently
   reviewed" / "independent review is recorded separately" when only the prior
   revision had a review.
4. **Owner authority cited the wrong source.** Stage 5 and its finding asserted
   an owner-ratified priority but pointed `authority_ref` at the Auteur
   operational note rather than the owner-commitment evidence.

## Remediation

1. Added a current `owner_intent` record for `parallel-competencies` revising the
   old preference, quoting the 2026-12-18 commitment evidence, and superseded
   Stage 2 to consume it.
2. Updated the Forward contract's Adaptive boundary and the SKILL.md text to state
   the two complementary competencies and the owner-set next priority, with
   implementation explicitly absent.
3. Superseded the adequacy finding and Stage 4 so they say the prior revision was
   independently reviewed and this revision's review is recorded separately; the
   current review is this record's source.
4. Re-pinned Stage 5 and its finding so the owner-commitment evidence is the
   authority reference and the Auteur note remains evidence.
5. Specified where an Owner Confirmation item and the owner's answer are recorded
   (plain language in the review record; `developmental_state` with `standing:
   blocked` or `owner_intent` with `standing: unresolved` while open).

## Re-review outcome

The reviewer re-read the changed records and Skill text and found each blocking
finding resolved. It noted that the "review is recorded separately" claim became
supported only once the current typed review record exists; recording this
review supplies that record. Residual limits remain: the value of the Forward
chain to its beneficiary is not demonstrated, the Adaptive Stage-Selection Skill
Set does not exist yet, no Auteur Forward validation has been performed, and the
reviewer is not a human or an independent qualification authority.
