# Returning to the offline approval producer

From the repository root run
`python experiments/currentness/discover.py ac9f55a experiments/currentness/producer.py`.
At 7bca61a the sole lead was compare_approval.inspect. Five parameter names occurred in the old workflow. The extra input, ack, mattered. Ordinary dispatch can write a transition during recovery. The new comparison let me distinguish a vanished acknowledged write from an unconfirmed request across a queue without dispatch.

For trusted frozen offline copies run
`python experiments/currentness/reconcile_queue.py QUEUE DESTINATION ISSUER.json`.
Example independent issuer file: `{"A1":{"transition_id":"TR-001","principal":"Ana"}}`.
An optional nested `ack` holds the original dispatch result. Missing issuer records stay visible. No result permits a retry. The files are read separately, with no live snapshot guarantee.

`python -m pytest -q experiments/currentness/test_return.py` exercised committed-source discovery and a three-approval restore. Both database files stayed byte-identical during comparison. Discovery reports new public top-level Python functions sharing two names with a baseline file, including possible moves and incidental matches. Matching names cannot establish compatible meanings. I knew the comparator before testing retrieval. No independent discovery or time saving was measured. Same-context review only.

## Return from ecbb938

The three name matches included an unrelated preflight. They left me hunting for how to supply ack. A returning developer can now locate a committed example where a new consumer takes a previously discarded result, even with zero shared parameter names. The discovery command above points from producer.py to check_restore.py. Running `python experiments/currentness/check_restore.py` on disposable data returned unconfirmed without the result and acknowledged action missing at destination with it.

The four tests at that revision include test_record_first_dispatch. It exercises capture.dispatch_and_record on a new authorized synthetic approval, restores the register, and feeds the resulting single-action JSON directly into reconcile. A wrong issuer transition stopped before dispatch and an occupied archive blocked a second write after restore. Use only a stable trusted queue, independent issuer ID and fresh path in a private directory outside the restore set. This function writes to the destination. Never use it to recover. Archive creation and dispatch are not atomic. A failure may leave an empty or incomplete file after a successful write. Hold for investigation.

Same-context review checked the diff and disposable runs. The new fixture with aliases and reassignment found one example missed by shared names. Examples require changed sibling Python files with direct imports and simple assignments in public functions. Shadowing or nested scopes can mislead, and indirect consumers can disappear. A syntactic link warrants inspection only. I inherited the restore example's outcome, so this demonstrates retrieval and use, without evidence of independent surprise or general developer benefit.

## Return from ad35276

The original discovery command surfaced capture.dispatch_and_record and reconcile_queue.reconcile. check_restore.py reproduced the distinction and all four inherited tests passed. A returning developer with a directory of individual dispatch results still had to merge them manually and compare one report per backup. A count of matching actions can conceal different gaps in equally sized forks.

Run `python experiments/currentness/compare_backups.py QUEUE LEFT RIGHT --archives A1.json A2.json` with trusted, frozen, self-contained offline copies and separate single-action capture files from the same system. The report lists every copy matching all supplied acknowledgments, exceptions per copy and queued approvals outside the archive set. Duplicate actions stop the comparison. Never restore or replay on this basis. A missing archive cannot be inferred for actions absent from the queue too.

Run `python -m pytest -q experiments/currentness/test_return.py`. test_backup_forks drives the CLI. Each fork matched a different action, neither matched both, and a third synthetic copy matched both. That third copy contains an independently executed equivalent action, demonstrating precisely why matching results cannot prove shared history. Establish provenance separately before considering recovery.

Same-context review covered changed source, CLI behavior, duplicate rejection and unchanged fixture bytes. This demonstrates a local comparison unavailable through the former single-report command. Discovery helped connect two functions but I had read their names in this handoff. Whether another developer would overlook the opportunity or find it from discovery alone remains open. A useful next trial starts with only the old workflow and two forked copies.

## Independent return, December 30

The shared commission was to help a returning developer discover and exploit a newly feasible product possibility. Three fresh agents chose their own changes under the realizing-capabilities candidate. Each inherited the preceding source and notes. No feature list or acceptance sequence was assigned. The initial search had one lead at the baseline, now several. The later handoffs above refer to the state at each cycle.

Integration added callers of matching functions to discovery. Start from the repository root with the first command above. Inspect reuse_examples for the discarded dispatch result consumed by inspect. Follow callers from reconcile to compare_backups. Check actual source before acting. The preflight match on key and root is incidental. Changed sibling imports and names provide syntactic leads, not proof of compatibility. This scans committed Python, ignores working changes, and needs full Git history including the base.

A fourth fresh reader received only the old producer path, base revision, discovery command and permission to inspect leads and dependencies. Using disposable data they independently chose the backup comparison. Only copy2 matched both acknowledgments, copy1 lacked A2 and A3 lacked an archive. Input bytes were preserved during comparison. This exercises discovery under a cue to use the tool. It does not measure spontaneous adoption. A separate ordinary Git reader of the earlier baseline proposed an editor experience from Relay and ran its tests. Different access and tasks preclude ranking the methods.

The product limit is consequential. A syntactic example uncovered a way to inspect multiple destinations, but it cannot say which copy has the correct provenance. Keep ordinary inspection available. Before generalizing, try a different workflow where nobody supplies the useful producer. Keep live campaign recovery and external adoption open.

## Three further returns, December 30

Keep the ambition of finding and exploiting newly feasible product possibilities. Three fresh agents inherited the preceding implementation and chose their own intervention in an assigned domain. The integrating agent added a range-only entry point after all three required known producer and test paths.

From a target repository root at a head below, run `python /absolute/path/to/experiments/currentness/opportunities.py BASE` with the script path in Sensemaking. Inspect the returned workflow, supporting tests and draft before running anything. This reads committed snapshots. Drafts are untrusted executable code. Only exercise reviewed copies in disposable trusted environments. The scanner itself does not run them.

| Target and history | What became possible | Integration exercise |
| --- | --- | --- |
| [Auteur](AUTHORING.md) 96b8ec4 to 9c09930 | Pair transformations and previews across tests that share a factory | The generated pytest case ran on the actual project. Removing assumed story type changed the derived protagonist arc from corruption to growth and ending from tragic to bittersweet. This is a head-only comparison of inputs. |
| [OhMyGame](GAME.md) ee6753b to 3e2b825 | Reuse a score callback across rematches with delayed cleanup | Node 24 running the actual playtest modules returned undefined for the delayed score before and two points in round two after. Normal cleanup worked in both. The persistent controls are a constructed scenario. |
| [DeepSeek Harness](HARNESS.md) fbcfe7ef to 7e668b20 | Keep prompt identity across SDK checkpoint reload | The generated offline probe reached the mocked request boundary with stable keys. No server was contacted or deduplication proven. |

One distinct draft emerged per range. Three game tests mentioned the bridge and now support one draft. The domain notes describe the initial builder runs. Integration later exercised all three. No changes were published to the targets.

This is a bounded set of detectors. Python pairing looks at modified src modules and changed or added test modules. The SDK and rematch templates encode known signatures and filenames. Scanning can be expensive on large ranges. An empty result cannot establish absence. Keep ordinary Git inspection available. Before adding more templates, test an unseen change with an independent developer and compare which opportunity they actually implement. No spontaneous discovery, superiority or user preference claim.
