# Context: Software Product Development

Use for substantive software-product judgment, architecture, implementation
or evolution. Read target requirements, actual code and verification before
asserting behavior. Do not import this repository's build/test policy.

## Useful distinctions

- **Product value vs implementation output:** a user can accomplish something
  more effectively; a new API, test or document may enable but not prove it.
- **Source declaration vs executable path:** inspect caller, data flow,
  state ownership, error path and receiving behavior. A graph miss is not
  absence. A type match is not runtime correctness.
- **Compatibility vs semantics:** preserving a signature or payload shape
  does not guarantee the same meaning, provenance or lifecycle.
- **Architecture vs modularity:** locate authority, actual dependency
  direction, invariants, and what changes together, not merely directory names.
- **Reversible slice vs irreversible commitment:** cheap useful construction
  can yield evidence; protect migration, deployment and release separately.

## Develop a real change

Name the beneficiary's current obstacle, concrete desired behavior and
existing mechanism. Trace one successful and one materially adverse
source-to-consumer path. Compare fixing the receiver, fixing the producer,
reusing a current mechanism or no change. A new abstraction is warranted
only where independent responsibilities or actual change pressure justify it.
Where exact changes or hypotheses need inspection, consult the controller's
[CLI operations](cli-operations-v1.md) and actual target source.

Example: a producer reports current and stored evidence provenance; the
consumer forwards an ID but omits standing. If the next decision depends
on that standing, forward the existing qualifying fields at the receiving
boundary, rather than introducing a generalized transport service. If the
consumer only needs the ID, do not widen it. Verify the actual receiving
behavior under target policy; source reading alone establishes a narrower
claim. The output can be a useful patch, design, or justified no-change.
