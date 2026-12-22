# A migration in the product that rehearses migrations

Agent observations on Sensemaking, starting at 6e4e6f376e1eb0fd2070977c627a71fb4fb1ac09. No human benefit, rollout authority or owner preference follows from this exercise.

## Origin and prediction

Two independent agents used the revised guidance installed with setup-skills. One recorded its initial idea before inspecting prior plans and one saw the plans first. Both independently chose interrupted Python migrations. The initial and revised proposals are in docs/normal-use/generative-horizon. The combined construction was to extract actual single-file patches when a path exists, preserve a mismatch witness when blocked, and leave policy and support decisions to the responsible agent.

Prediction exercised by the regression cases. In a migration where caller and provider changes are individually deployable in only one order, the planner should find that order. If both orders fail despite a working final tree, it should withhold steps. A final-only check cannot distinguish these cases. A false positive on an intermediate import or a missing consumer requires revising the scope. No comparison of developer productivity was attempted.

## Consequential return

The initial three-file probe found an order for the nominated build_overlay_call_contract_set declaration. Applying the patches in a disposable source archive and checking signatures and imports exposed an ImportError at the second step. The caller depended on plan_call_migration in prospective_stage.py scheduled third. That file participated in no nominated call. The original order was unusable even though the checked argument shapes bound.

The correction refuses steps for changed files outside the nominated declaration and direct caller scope. Install the helper first. With that prerequisite present, the two-file patch SHA-256 d58c487c3aa7862e4fc5d72f2a1ae94c3b665eb2f2b91a6889fc51048d7665fd produced a concrete UNEXPECTED_KEYWORD witness for allow_single if patch_rehearsal.py landed first. All three nonempty subsets were inspected. Replaying prospective_source.py before patch_rehearsal.py passed both import and signature probes. The implementation commits follow that order. The CLI switch followed its callee.

To repeat, use the helper commit in this change as BASE. Generate a plain git diff from it through the subsequent two commits for src/sensemaking_skills/semantic_architecture/prospective_source.py and src/sensemaking_skills/patch_rehearsal.py. Use the final CLI with semantic patch-rehearsal, --ref BASE, --patch-file FILE, --plan-call-migration, --limit 100, --json and --call-contract-focus src/sensemaking_skills/semantic_architecture/prospective_source.py#build_overlay_call_contract_set. Apply each returned UTF-8 patch in order to a temporary archive of BASE src. With that archive on PYTHONPATH check the helper import and the declaration accepting allow_single when the caller passes it. Run the final command separately. No production release was attempted.

## Counterexamples and review

The focused fixtures include an unchanged late client, an unsupported unpacked argument, a bridge retaining an older client, a policy change with compatible call shapes but different results, and two declarations imposing opposite constraints on a three-file change. The tests run controlled fixture code separately. The planner never executes candidate code. Independent review caught the excluded tests directory and a lost mismatch under incomplete inventory. The planner now withholds steps for changed tests and preserves observed final blockers even under partial coverage. No static order is permission to ship.
