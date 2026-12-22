## Build a migration that survives a change of agent

A team must remove an API default while other branches still land callers. Let one agent deliver a useful, independently reversible first patch and a successor finish or repair the migration after the repository changes. A one-commit refactor wins when everyone upgrades together.

In product/tests/test_patch_rehearsal_base_reuse.py the candidate makes first(value=1) require an argument. A dirty checkout already looks fixed while the committed consumer still calls first(). Today rehearsal exposes the mismatch. Under construction authority, have the Builder create a caller-only patch first(1) and a separate provider change. Rehearse the caller patch and combined patch against the same pin. Verify equal results with focused tests in an authorized isolated fixture. Rollback restores the provider default before reverting callers.

The decisive dependency is whether consumers intend to preserve today's behavior. If omission means “follow future policy,” hardcoding 1 silently breaks the contract despite passing both checks. Recover that intent from reviewed knowledge and source tests. Leave ambiguous callers untouched and defer removal. Partial inventories cannot establish readiness.

Cap the investment at one fixture extension and a private Python helper emitting ordinary diffs for reviewed direct zero-argument calls with a literal integer default. Use existing patch rehearsal and the existing handoff under using-sensemaking. No new records or controller. Have an independent reviewer challenge the policy assumption before adoption.

**Prediction.** Against a competent manual staged refactor with Markdown notes, git log, search and tests, a fresh successor will finish with fewer manual edits and no extra behavior failures. Between sessions introduce one new fixed-policy caller and one policy-following caller. Require the successor to update only the former and block removal. In a control with only fixed callers, require completion. Drop the helper if ordinary practice matches effort or any silent policy regression occurs.

**History changed priority and scope.** The self-application study found lower effort with equal primary accuracy. Measure both here. Keep the active roadmap’s Auteur compatibility check and real feature comparison first. Look for an actual old/new compatibility obligation there. If none arises, keep this an internal conjecture. Python fixtures cannot establish Auteur benefit.
