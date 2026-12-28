# What does a second receipt mean?

## Decision

Build a local destination contract test before expanding checkpoint review. Have a fresh successor trace a lost acknowledgement followed by a retry and a second intentional export with identical contents. Record only whether identity survived, whether independent work stayed distinct and how many effects committed. Leave ambiguous retries advisory.

## Forecast

With identical visible receipt sequences (r, r, r2), any deterministic receipt-only policy produces the same outcome in both worlds. One world needs two exports, the other one. Predict a duplicate if retry rotates receipts under receipt uniqueness. If the actual destination guarantees stable, distinct receipts and atomic insertion, retain the existing key. If receipts rotate, test a trusted operation key across attempts. The simulated key is supplied by construction. Its availability in real work remains open.

Give independent successors the same operational traces with and without this counterexample under equal budgets. Predict more recipients test both worlds before selecting a policy. Drop the extra guidance if ordinary work ties on correct effects and costs less.

## Sources

Roadmap 114259 §§17.1–17.4 and 48.1–48.2 motivate testing safe progress alongside duplication and challenging inherited assumptions. At 5e0aa13, docs/normal-use/independent-operators.md reports equal decisions in two successor builds and overlapping approvals. experiments/adaptive-depth/successor.py checks decisions. Its sibling boundary.py treats r2 as independent and models insertion as the effect. The CLI verifies committed Git blobs, ignores local edits and reconstructs only the insertion question using synthetic inputs. It does not run the SDK or model network delivery.

## Real run

From this directory run `python -B arm.py /path/to/real` and `python -B -m unittest check`. At 5e0aa13bc402ad154f4ff634b7a191989c23ff2a all three source blobs matched and five tests passed.

| Synthetic case | Required | Receipt | Session alone | Trusted operation |
|---|---:|---:|---:|---:|
| Independent work | 2 | 2 | 1 | 2 |
| Retry with new receipt | 1 | 2 | 1 | 1 |
