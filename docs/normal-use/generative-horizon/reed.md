# Finish a migration across an interrupted release

A maintainer needs to rename a required Python keyword across two independently released clients. Either first change breaks someone, even though the final tree is green. A successor should be able to ship one client now, preserve the other’s behavior through a delay, then remove the temporary accommodation once support actually ends.

My first design searched file orders. It fails precisely when the necessary code exists in neither endpoint. Instead, have the authorized Builder construct an intermediate implementation accepting both spellings, rejecting ambiguous simultaneous use, and test the original and new calls against the same expected effect. Keep the old call as an executable regression test until the support commitment expires. A successor must be able to delete the adapter and obsolete test deliberately.

**Small trial.** After the installed-toolchain check and uncoached Auteur comparison, if warranted, use one three-file fixture under product/tests. Reuse patch_rehearsal.py and semantic_architecture/prospective_stage.py to expose both mixed-version mismatches. Give the Builder the actual failing call shapes and the reviewed support obligation from the typed store through using-sensemaking. Author the bridge as a separate candidate patch. Run fixture tests separately under ordinary test authority. Keep rehearsal static. Preserve the removal condition in existing reviewed continuity records. No schema, controller or automatic patch application.

**Decisive dependency.** Someone must know which deployed clients remain supported. Repository silence, truncated inventories and a clean final build cannot establish retirement. With coordinated releases, prefer one atomic change.

**Changed case.** After handoff the old caller disappears from main, but an older supported client persists. Require its pinned test to pass. Then withdraw support explicitly and check that a fresh agent completes cleanup without breaking the new client. Compare with a competent expand-and-contract migration using identical source, support evidence, CI, Git and plain notes. Predict fewer premature removals without more abandoned adapters. Drop the extra machinery if notes perform equally cheaply or better.

The December self-application found cheaper checks without better answers. That shifted my criterion to behavior surviving interruption and eventual cleanup. Auteur’s reviewed repairs motivate independent tests, without establishing demand for Python migrations. Confidence is low until a real staggered release arises.
