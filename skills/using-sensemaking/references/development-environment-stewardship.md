# Development environment stewardship

Leave the owner able to locate, run, resume and retire the work. Count disk,
setup time, conflicting services, duplicated state and future maintenance
alongside immediate convenience. Apply this when environment choices matter.
An ordinary edit needs no inventory document or approval ritual.

## Decide what must coexist

Identify the authoritative source and the running or delivered version. Check
the actual working directory, revision, changes and active writers before
switching. In Git, start with `git status --short --branch` and, if relevant,
`git worktree list --porcelain`. The first listed path, default branch and
live service may all differ. A clean index says nothing about active users.

Default to a normal branch in the existing primary checkout for sequential
work. Continue on a suitable existing branch. For a new task switch from the
intended base only when safe. Share read-only access to a stable revision.
For history use `git show` or `git diff` where adequate. Never stash, reset,
commit unrelated work or switch a checkout out from under another task to
make that default convenient.

| Actual conflict | Least disruptive candidate | Check before relying on it |
| --- | --- | --- |
| One change plus several readers | Shared checkout or pinned Git objects | Readers see the intended snapshot, including any required uncommitted edits |
| Concurrent writers on unrelated branches, a long test needing stable files, or unrelated work that would be displaced | Reuse a suitable idle checkout or create a temporary worktree | Independent index and working files, correct base, no competing writer |
| Incompatible dependencies | Project environment or container | Interpreter, lockfile and cache compatibility |
| Two live app versions | Separate services and ports, separate writable state | Process identity, served revision and database target |
| Comparing two approaches | Fixtures, flags or separate artifacts | Equivalent inputs and no cross-run contamination |
| Exact checkout behavior such as line ending conversion | Disposable pinned checkout when object reads cannot reproduce it | Checkout semantics and release after the check |

The agent may choose and create justified isolation within scope. A branch
does not isolate simultaneous edits. Worktrees share Git refs and objects
and can share ports, external caches and databases. Separate only what the
task requires. Prefer serial execution if setup and reconciliation outweigh
parallel gains. Never trade away evidence quality solely to save disk.

## Own the lifecycle

1. Before allocating, identify the conflict, cheaper alternatives, custodian
   and release event. Reuse compatible resources only after checking ownership.
   Keep durable work, credentials and application data outside disposable
   directories. Use synthetic or authorized copies for destructive probes.
2. During work, track actual path, base and branch, changed outputs, generated
   environments, service identity, port and data target as relevant. Keep this
   in working context unless another session needs it. Do not log secrets.
   If another agent takes over, transfer responsibility explicitly.
3. On success, failure, interruption or abandonment, reconcile valuable changes
   and verify the intended destination. Stop only processes you own after
   confirming identity. Retire unused resources within authority. Check the
   result, including that the intended application still runs where expected.
   A merged PR is one signal. It cannot prove a directory disposable.
4. If ownership, data, consumers or recovery are uncertain, preserve the
   resource. Continue independent work. In the existing handoff identify the
   primary checkout, retained location, purpose, custodian, specific blocker
   and safe next check. Revalidate on resume before creating another copy.

## Retiring a human-accessible Git worktree

From a surviving checkout verify registration, lock status, target path and
revision. Check for unintegrated commits including detached HEAD, staged and
unstaged changes, untracked and ignored contents, nested repositories,
submodules and hidden index flags. Useful checks include
`git -C <path> status --short --ignored --untracked-files=all`,
`git -C <path> ls-files -v` (lowercase or S needs investigation) and
`git log <destination>..<candidate>`. Squash merges require comparing
content and any later edits. Inspect consumers separately, including editors,
watchers and servers. A clean status alone is insufficient.

Only for a confirmed disposable linked checkout, run
`git worktree remove <path>` from the surviving checkout and recheck the list
and filesystem. On refusal investigate. Avoid forced removal, recursive
fallback deletion and broad pruning. Branch deletion is a separate decision.
Private tool scratch may intentionally contain declared disposable patch
outputs. That exception requires exclusive ownership and bounded contents.
It never applies to an ordinary developer checkout.

## Two decisions in practice

A reviewer needs yesterday's code while one agent edits today. Read yesterday's
blob directly. If the reviewer must boot yesterday's app, use a pinned checkout,
distinct port and scratch database, then verify which process served the request.
Release them once the comparison is captured.

After a PR merges, the checkout still contains an ignored SQLite database and
a server listening on the owner's usual port. Preserve both until their roles
are known. A useful handoff says which revision serves the port, where the
database lives and who will verify migration before retirement. A generic
“cleanup pending” leaves the owner to rediscover the problem.
