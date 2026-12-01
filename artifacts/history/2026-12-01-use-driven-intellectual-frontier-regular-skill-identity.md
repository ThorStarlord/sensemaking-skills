# Use-driven intellectual frontier development — regular Skill identity

Date: 2026-12-01. Source boundary `8d7a8a23399b9ec4e422b55f9d3b39b3e7f951d3`, merged #1179.
The owner approved use-driven continuation. PATH-1 and ADR 0034/0038
remain controlling. Do not create another Skill or projection to demonstrate
a method.

## Live beneficiary responsibility

An agent installing or re-entering the newly developed method source needs
to distinguish a regular installed copy from bytes observed through aliases.
The existing recoverable installation work
([actual readout](../../docs/normal-use/2026-12-01-recoverable-skill-installation.md))
preserved old bytes under ordinary copy failure and tested a divergent linked
root refusal. It did not establish equal-byte links or nested-entry behavior.

Source review of the precise baseline found that
[setup_skills.py](../../src/sensemaking_skills/setup_skills.py) used rglob,
is_file and read_bytes for its file map; current equality preceded its linked
root guard, and nested file links could contribute target bytes. A link to
equal bytes could therefore satisfy the same fingerprint as a regular file
without witnessing the installed object. Historical Git comparison in
[skill_tree_identity.py](../../src/sensemaking_skills/skill_tree_identity.py)
already rejected nested links. [first_use.py](../../src/sensemaking_skills/first_use.py)
consumed the former digest for currency and record correspondence while
separately consuming the latter for committed identity. Explicit selection
resolved paths before comparison. These are source-derived counterexamples,
not observed user incidents or newly executed filesystem probes.

## Decision and development value

Conceptual engineering: a regular-file tree, an equal sequence of readable
bytes, a recorded digest, and host-loaded identity are distinct objects.
Epistemic dependency: a lost regular-tree premise invalidates the currency
and record-warrant inference; it does not invalidate historical observations
of normal regular trees or prove a linked target's bytes differ.

Compare documenting the distinction only, making only installation stricter,
and aligning the existing producer/consumer. The last is warranted: preserve
the existing regular-file digest and state vocabulary, factor a small
link-aware traversal in the current identity module, refuse unassessable
installations and selected handoff trees, and preserve the existing staging
and rollback behavior. The separate Git-tree comparator now also refuses
a linked root directly. This transfers an existing regular-tree identity
principle to installation and first-use currency (exaptation of a mechanism,
not a new product thesis). It enables a more reliable later provenance
comparison without adding another record/schema. Immediate user value is
avoidance of false currency/update classification; later value is conditional
reuse of the same regular-tree boundary. Do not trade that distinction for
automatic replacement convenience or count future cognitive value as observed.

The proposed change is deliberately conservative on nonregular trees:
even force does not authorize following or replacing them. An operator can
inspect and restore a regular tree or explicitly load a valid source. This
changes previously permissive equal-byte linked selection/preview behavior;
ordinary regular trees preserve the prior fingerprint format. There is no
concurrent mutation, hard-link, arbitrary ancestor alias, permissions/security
audit or loaded-Skill guarantee. Source and destination checks are not locks.

## Intellectual application and reconciliation

The actual work combined concept revision, dependency reasoning, transfer,
option-creating construction and value interactions in one beneficiary
responsibility rather than seven unrelated features. The source comparison
between installer, Git identity and handoff serves complementary inquiry;
it is same-agent sequential inspection, not independent adversarial
collaboration. A fresh worker is not exposed by this connector. Method-gap
diagnosis distinguishes an inconsistency in the application/mechanical
identity boundary from a lack of another reasoning method. Existing guidance
is adequate; no new universal method or Skill warranted. Reconcile actual
hosted results separately, including any contrary evidence. Local unit and
synthetic tests NOT_RUN under CLAUDE.md. No independent cognitive, total-cost,
cross-domain, runtime filesystem or release qualification is established by
source review alone.
