# Installation & Setup Guide — Sensemaking Skills

This guide covers installation of the public distribution and the current Version 1.0 development line. Current source identity is `1.0.0rc5.dev0` targeting `1.0.0rc5` on integrated RC4 `main`; RC4 remains immutable predecessor provenance and no RC4 qualification transfers to these changed bytes.

## Requirements

- Python 3.11 or 3.12
- `pip`
- A coding-agent harness only if you want native Skill discovery/execution

The core installed package is local-first and does not require a server or cloud account.

## Install from PyPI

The public PyPI distribution may lag the repository development line. Install the latest published distribution without treating it as the identity of current `main`:

```bash
python -m pip install sensemaking-skills
sensemaking-skills --version
```

A PyPI version, a repository development version, and a frozen release candidate are distinct provenance claims.

A lagging published distribution can lack both the current Skill set and the
`semantic` commands the `repository-semantic-steward` Skill uses. Check
`sensemaking-skills semantic --help` before relying on it. For native discovery and CLI-assisted work in another repository, install
the Skills and CLI from the same source revision: either from source (below),
or pinned to a commit as described under "Verify and pin the CLI" in
`skills/repository-semantic-steward/SKILL.md`. For direct agent reading,
installation is not necessary: use [START_HERE.md](START_HERE.md) in the
full source checkout or extracted current-source sdist.

## Install from source

```bash
git clone https://github.com/ThorStarlord/sensemaking-skills.git
cd sensemaking-skills
python -m venv .venv
# activate the environment
python -m pip install -e .
```

An editable install runs this checkout's code from every directory, including
other worktrees of the same repository, until it is reinstalled from elsewhere.
The package version alone does not identify a source revision, so
`sensemaking-skills --version` (or `python -m sensemaking_skills.cli --version`)
also prints the imported package directory and a `code commit` line. It names a
commit only for a Git checkout whose package directory has no uncommitted or
untracked change, or for an install whose installer recorded a VCS commit
(PEP 610 `direct_url.json`); otherwise it names none.

## What the wheel contains

When built from a Git checkout whose copied Skill tree exactly matches the
committed tree, the wheel includes an optional `skill_source_witness.json`
record of the build commit and Git tree IDs. An explicit handoff with
`--expected-source-ref` can recompute both the available packaged Skill tree
and the selected entry tree against this record without access to source Git
objects. This is local build-record evidence, not authentication, an executable
integrity check or proof of the host-loaded Skill. Archive builds or differing
copied bytes can lack the witness; the ordinary source-only and installer
provenance checks remain available.

The Version 1.0 target wheel is intended to contain the shipped Campaign/runtime surface, build-derived Skill trees, and the build-derived canonical validator runtime used by normal `campaign ingest` operations.

The wheel intentionally does **not** contain retained research-lab packages:

```text
sensemaking_skills.campaign_validation
sensemaking_skills.campaign_accounting
sensemaking_skills.exploratory_authorization
sensemaking_skills.exploratory_execution
```

Those remain repository/source-lab infrastructure.

## Install Skills into harness discovery roots

Harness and scope selection are explicit.

### Generic Agent Skills

```bash
sensemaking-skills setup-skills --target generic --scope user
sensemaking-skills setup-skills --target generic --scope project --project-root /path/to/repo
```

### Claude Code

```bash
sensemaking-skills setup-skills --target claude --scope user
sensemaking-skills setup-skills --target claude --scope project --project-root /path/to/repo
```

### Codex

```bash
sensemaking-skills setup-skills --target codex --scope user
sensemaking-skills setup-skills --target codex --scope project --project-root /path/to/repo
```

Codex user scope honors explicit `CODEX_HOME` configuration and otherwise uses the documented default.

### OpenCode

```bash
sensemaking-skills setup-skills --target opencode --scope user
sensemaking-skills setup-skills --target opencode --scope project --project-root /path/to/repo
```

Use `--dry-run` to preview and `--force` only when you explicitly intend to replace a divergent installed Skill tree.

### Updating installed Skills

Each destination root gets one install record, `.sensemaking-skills-install.json`,
beside the Skill directories. For every Skill it wrote or found already
identical, `setup-skills` records the digest of that tree, the package version
and whether the source was a wheel (`packaged`) or a source checkout
(`source_checkout`). When the source is a Git checkout with no uncommitted or
ignored file under `skills/`, it also records that checkout's `HEAD` commit as
`source_commit`; the package version alone does not identify a source revision.
Entries written before this field existed have no `source_commit` until a later
run rewrites them. Skill trees themselves stay byte-identical to the packaged
ones. A dry run writes nothing.

When an installed copy differs from the packaged version, the record says why:

| Report | Meaning | Replaced by |
|---|---|---|
| `unchanged since setup-skills <version> recorded it` | outdated: nothing changed the copy since it was installed or verified | `--update` or `--force` |
| `changed since setup-skills <version> recorded it` | edited locally, or rewritten by another tool | `--force` only |
| `no install record, but identical to skills/<name> in commit <sha>` | no record, but the copy is a version committed in this checkout (only when setup-skills runs from a Git checkout; see below) | `--update` or `--force` |
| `installed copy diverged` | no record for this copy (installed before records existed, or by another mechanism) and, from a checkout, no committed version matches it | `--force` only |

For an `installed copy diverged` report, the next line lists the differing files, grouped as `modified` (both copies, different bytes), `missing` (packaged but not in the installed copy) or `extra` (in the installed copy but not packaged). `--dry-run` prints the same report and writes nothing, so inspect those files before deciding on `--force`.

After upgrading the package:

```bash
sensemaking-skills setup-skills --target claude --scope user --dry-run --update
sensemaking-skills setup-skills --target claude --scope user --update
```

**Roots installed before install records existed.** When `setup-skills` runs
from a source checkout (an editable install, or `python -m
sensemaking_skills.cli setup-skills ...` with `src` on `PYTHONPATH`), a divergent copy
with no record is compared with every version of `skills/<name>` committed on
the checkout's branches, tags and remote-tracking branches. A copy whose tree
equals one of them, byte for byte or apart from CRLF line endings (what a
Windows checkout writes), holds nothing that is not in Git, so `--update`
replaces it and the report names the commit. A copy with any other difference,
such as a hand edit, an extra file or a nested directory, matches no commit and
still needs `--force`. A wheel install has no Git history, so this comparison
does not run there. Only read-only Git commands are used.

`--update` never replaces a changed or unmatched unrecorded copy. `--force`
explicitly permits replacing a divergent regular Skill directory and takes
precedence when both flags are given. Source and destination Skill trees must
contain only regular files and directories. Linked roots, nested symbolic
links or junctions, special files and unreadable tree observations cannot
establish current or recorded identity. Setup refuses linked or special
trees even with `--force` (including preview); inspect and restore a regular
tree separately. Matching bytes reached through a link do not make a tree
current. Current regular copies are never rewritten. Copies that already match get recorded on the next
non-dry run, so a root installed before records existed gains them for every
current copy. The record is `setup-skills` bookkeeping only: it does not show
what a host loaded, and `scripts/probe_skill_distribution.py --sync` does not
update it, so a copy synchronized that way reads as changed. An unreadable or
unknown-format record is reported, ignored and left unchanged; remove it to
start a new one.

**Recoverable installation of each Skill.** A permitted copy or update first
stages and verifies the packaged bytes in a unique hidden
`.sensemaking-skill-stage-*` directory under the destination root. The
previous directory is not moved until the replacement is complete and the
destination is rechecked. For a usable or absent install record, the
installer checkpoints the verified Skill's entry atomically before
discarding the backup. If the checkpoint fails, setup reports failure
(exit 1), withdraws the newly installed tree or attempts to restore the
previous tree, and preserves the old record. Other Skills may still
succeed and be checkpointed individually. A current, already identical
tree is not removed if recording it fails. After resolving the record
write error, retry with the same intended source and `--update`; no
`--force` is needed merely because the checkpoint failed and rollback
succeeded. The existing unreadable/unknown-format record fallback above
is unchanged and does not establish managed upgrade provenance.

If publication or rollback cannot restore the original name, setup reports
the preserved recovery directory. Never delete that directory until you
have recovered any required files. Close the harness and other installers,
inspect both the named Skill directory and the recovery directory (including
any `previous` and `replacement` trees), and restore the previous directory
to its original name only when that name is unoccupied. Rollback refuses to
withdraw a published tree whose bytes have changed. Then rerun
`setup-skills --dry-run` to inspect the result. If publication and the
checkpoint succeed but cleanup fails, setup reports the leftover staging
directory separately.

This is per-Skill recovery for ordinary filesystem errors, not atomic
replacement of an entire profile, a crash-proof transaction, locking or a
promise of uninterrupted discovery by a live harness. A failed Skill does
not receive an updated install-record entry; other Skills can succeed
and be recorded independently. Abrupt process termination can leave a
staging directory and a temporarily absent Skill name; inspect the
reported or remaining recovery directory before retrying. Do not run
concurrent updates of the same root.

### Verify installed Skill parity

Repository source and the Skill bytes actually loaded by a harness can drift.
When behavior attribution depends on a newly integrated Skill revision, inspect
that boundary explicitly.

For file-based installed Skill roots:

```bash
python scripts/probe_skill_distribution.py --no-write
```

A bare invocation checks only the generic root `~/.agents/skills`, and a bare
`--sync` writes to that root. The Claude Code and Codex installs above live in
other roots (`~/.claude/skills`; `$CODEX_HOME/skills`, default
`~/.codex/skills`). Name the root the harness actually reads, and pass the same
`--installed-dir` to `--sync`:

```bash
python scripts/probe_skill_distribution.py --installed-dir ~/.claude/skills --no-write
```

A verdict for one root says nothing about another root's copy.

The probe reports synchronized, line-ending-only, content-drift, and missing
Skill copies. It compares each Skill's `SKILL.md` and every file under its
`references/` directory, because a Skill's core loads its references on demand:
a matching `SKILL.md` with a stale or missing reference is reported as
`content_drift` with the affected `differing_references`. Installed references
that no longer exist in the repository copy are also listed as
`obsolete_references`. `hash_match` describes `SKILL.md` only;
`references_match` is true only when every reference is byte-identical.
Other files in a Skill directory (assets, scripts, local notes) are outside the
probe's coverage and are neither compared nor removed. To intentionally synchronize missing/content-drifted copies from
the repository source:

```bash
python scripts/probe_skill_distribution.py --sync --no-write
```

`--sync` writes. `--no-write` only suppresses the payload file; it does not
make `--sync` read-only. For each Skill it writes, sync copies the repository
copy and removes obsolete regular files inside that Skill's own `references/`
directory, listing them first. It never touches other installed Skills or
files outside `references/`, and it refuses a Skill whose installation reaches
outside itself through a symlink. After syncing it probes again and exits 2
unless the selected Skills converged; refused, failed and remaining paths are
printed. Use `--skill NAME` against a shared installed root.

You may instead use the applicable `setup-skills` target/scope with `--force`
when replacement is intentional.

For hosted/non-filesystem Skill surfaces, use that platform's installation or
update mechanism; this repository probe cannot establish the identity of bytes
loaded by a remote service.

```text
installed-copy drift
!= Skill behavior defect automatically

unknown loaded identity
!= permission to claim current-revision causality
```


## Verify the Campaign CLI

```bash
sensemaking-skills campaign --help
sensemaking-skills campaign init --help
sensemaking-skills campaign ingest --help
sensemaking-skills campaign capabilities --help
sensemaking-skills campaign lineage --help
sensemaking-skills campaign reconciliation --help
sensemaking-skills campaign handoff --help
sensemaking-skills campaign resume --help
```

## Validator runtime

Normal installed use does not need a source checkout:

```bash
sensemaking-skills campaign ingest \
  --workspace /path/to/CMP-0001 \
  --artifact /path/to/artifact.md
```

For development/compatibility testing you may explicitly provide:

```bash
--framework-root /path/to/sensemaking-skills
```

An invalid explicit override fails closed; it is never silently replaced with another runtime.

## Schema version

Version 1.0 emits Campaign schema version 2 and can deterministically read/qualify supported v1 representations. See `docs/campaign-schema-evolution.md`.

The Version 1.0 target support and claim ceiling is documented in
[`docs/release-v1.0-contract.md`](docs/release-v1.0-contract.md).

## Development/lab dependencies

The shipped product dependencies are intentionally small. To run retained research/lab suites from a source checkout, install `requirements-lab.txt` separately according to the repository CI workflow.

## Troubleshooting

- **`0+unknown` from a raw source import:** install the project/distribution so `importlib.metadata` can resolve `sensemaking-skills` version metadata.
- **Skill tree differs:** run setup with `--dry-run`. If the report says the copy is unchanged since it was recorded, or identical to a committed version, `--update` replaces it; otherwise use `--force` only if replacement is intentional.
- **Project-scoped setup fails:** provide an explicit existing `--project-root`; the tool does not infer it from cwd/editor/git state.
- **Artifact validation runtime error:** reinstall the package or explicitly select a valid source checkout with `--framework-root`.

For architecture and release state, see `README.md`, `STATUS.md`, and `docs/release-v1.0-contract.md`.
