# Ordinary-practice control: continuity at the effect boundary

Base: `3d7c843` (read from Git HEAD; local staged changes excluded). The active `docs/forward/development-roadmap.md` selects an external, reversible recovery workflow with independent decisions after lost acknowledgments and changed receipt identities. The historical root `roadmap.md` is superseded. The current developmental brief retains ordinary inspection on ties and keeps the separate GDA-012 author gate intact.

## Capability and consequence

A long-horizon partner should preserve the distinction between an intent, the authority to perform it, transport attempts, and the destination effect—and recover the distinction from the actual producer and destination when a handoff is ambiguous. Otherwise it may turn a lost acknowledgment into a duplicate effect, or suppress a second legitimate request. This is an intellectual and operational capability, not evidence that a new prompt or data structure is necessary.

## Bounded working example

Exported the exact HEAD sources under `checkout/` and ran:

```
PYTHONPATH=/tmp/frontier_ordinary/checkout/src python /tmp/frontier_ordinary/checkout/experiments/currentness/restart_trial.py
```

Observed crash 41 after `TR-001` committed; recovery processed `A1` and genuine second approval `A2`, leaving exactly `TR-001`, `TR-002`; next recovery changed nothing; issuing `A3` as a mistaken reissue produced `TR-003`. In `producer.py`, `issue` records explicitly new approvals and `dispatch` requires an existing approval and matching authority before forwarding its request. The trial creates the transition IDs itself. Thus its success across restart depends on identity supplied to the producer; it does not show that a reissued external receipt retains an original authorization, nor that the destination can disambiguate it. The existing roadmap-realization experiment likewise already documents indistinguishable delegated histories and the need to trace a real producer. Repeating local exporter comparisons will not resolve that uncertainty.

## A decision a returning partner can use

Given an external incident stating only that receipt R2 followed R1 for the same payload, do not classify R2 from payload equality or receipt difference alone. First ask whether an authoritative producer record identifies one authorization being retried or a second authorization; then inspect whether the destination effect is queryable using an identity actually preserved across those operations. If both are established and the destination can confirm the effect, resume or record completion as appropriate. If not, hold the ambiguous effect and seek the missing producer/destination evidence. A clear independently authorized second effect must remain eligible; a hold is not a blanket prohibition on similar requests. This is a reasoned demonstration on the existing local case, not an observed external decision or a tested implementation.

## Next discriminating use

Choose an actual reversible workflow with independently observable producer records and destination effects. Pre-register three indistinguishable-to-a-casual-reader traces: lost acknowledgment with retry, reissued receipt for that same authorization, and a distinct authorized action with identical content. Capture identity and evidence provenance at each boundary before revealing outcomes. Give independent ordinary and continuity-assisted successors equal access and reading budget, solicit provisional choices before optional inspection, and count duplicate effects, omitted legitimate effects, unnecessary holds, intervention count, elapsed effort, and confidence correction. Run the assisted condition only when its actual inherited material and use can be captured. If ordinary practice matches safety at lower effort, retain it; if both fail, investigate the producer and effect boundary rather than adding guidance. This remains a design for a prospective trial: no independent operators, real external effects, or comparative benefit were observed here.
