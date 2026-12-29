# Returning partner: a bounded working example

This is a proposed handoff, not a typed record, product feature, actual trial, or authority to act. It illustrates the intellectual work a returning partner should perform across cycles.

## Situation
A software team asks for a retry mechanism for a publishing workflow. The first delivery reaches the destination, but its acknowledgment is lost. A later delivery has a new receipt ID. The team also authorizes a second, distinct publication of the same content.

## First judgment
Do not assume a new receipt means a new action or that matching content means a retry. A duplicate-effect prevention rule using either receipt ID or content hash alone can respectively duplicate the first publication or suppress the second. Establish whether the producer carries an authorized action identity through retries and whether the destination can enforce uniqueness at its actual effect boundary. If either is unknown, inspect a reversible real trace before choosing the mechanism.

## Competing explanation and discriminator
An ordinary maintainer with the same traces might infer the same distinction, so this example provides no evidence of incremental benefit. Compare their independently recorded initial decisions and final designs under equal information and time. Reserve a second workflow unknown to both. Observe duplicate effects, missing intended effects, unnecessary holds, and effort. If both succeed equally, retain the simpler existing practice; if both fail, revisit the experience and destination architecture. If the partner alone succeeds, replicate before claiming general benefit.

## Changed case
The producer does *not* preserve an action identity across its retries. Destination-side uniqueness by that identity cannot be safely recommended until authority and intent are recoverable. Returning upstream to establish that identity is an architectural consequence, not an implementation detail. Conversely, a new explicitly authorized publication must receive a new action identity even if content is identical.

## Handoff
Known: simulated local destination uniqueness prevented duplicates where the row itself was the effect; both successors tied across eight ledger probes with the destination distinction supplied (operator-decisions.md at 3d7c843). Unknown: whether an independent successor can discover and apply this distinction on a real workflow with lost acknowledgments, and whether doing so adds value over ordinary practice. Next: select a reversible workflow, inspect actual producer and destination semantics, then conduct the matched comparison. No external side effect is authorized by this note.
