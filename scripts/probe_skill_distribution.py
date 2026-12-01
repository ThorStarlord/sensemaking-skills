"""Standalone CLI for the distribution-drift probe (spike).

Usage:
    python scripts/probe_skill_distribution.py [--repo-root PATH] [--installed-dir PATH] [--output PATH] [--sync]

Prints an ASCII-only summary to stdout and writes the distribution_drift
payload to distribution-drift.yaml (default). With --sync, missing and
content-drifted skills are copied from skills/<skill>/ into the installed
root first, then the probe re-runs so the payload and summary reflect the
post-sync state. Sync also removes installed references/ files that no longer
exist in the repo copy, limited to the selected skills' own references/
directories. Sync refuses linked installation roots and linked managed
destination paths; it does not provide concurrent-writer isolation. Exit 0
on success, 2 on bad paths, sync failure, or a sync that did not converge.

--no-write only suppresses writing the payload file; it does not make --sync
read-only. Without --sync the probe never modifies the installed root.
"""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

import yaml

from repo_probes import probe_skill_distribution, sync_skills


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Probe drift between repo skills and installed skills.")
    parser.add_argument("--repo-root", default=".", help="Repository to probe (default: current dir)")
    parser.add_argument("--installed-dir", default=None, help="Installed skills root (default: ~/.agents/skills)")
    parser.add_argument("--output", default="distribution-drift.yaml", help="Payload output path")
    parser.add_argument(
        "--no-write",
        action="store_true",
        help="Do not write the payload file (does not cancel --sync mutations)",
    )
    parser.add_argument(
        "--sync",
        action="store_true",
        help="Copy missing/content-drifted skills from skills/<skill>/ into the installed root",
    )
    parser.add_argument(
        "--skill",
        action="append",
        default=None,
        metavar="NAME",
        help="Limit probe/sync to these repo skill names (repeatable). "
        "Use against a shared installed root to avoid rewriting unrelated skills.",
    )
    args = parser.parse_args(argv)

    try:
        repo_root = Path(args.repo_root).resolve()
    except OSError:
        print(f"[probe-skill-distribution] ERROR: repo-root path is not accessible: {args.repo_root}", file=sys.stderr)
        return 2
    if not repo_root.is_dir():
        print(f"[probe-skill-distribution] ERROR: repo-root is not a directory: {repo_root}", file=sys.stderr)
        return 2

    if args.installed_dir:
        # Keep the requested root's identity for sync. Resolving it here
        # erases a symlink/junction that the write guard must see.
        requested_root = Path(args.installed_dir)
        installed_root = requested_root.absolute() if args.sync else requested_root.resolve()
    else:
        installed_root = Path.home() / ".agents" / "skills"

    for name in args.skill or []:
        if not (repo_root / "skills" / name / "SKILL.md").is_file():
            print(
                f"[probe-skill-distribution] ERROR: --skill {name} is not a repo skill under {repo_root / 'skills'}",
                file=sys.stderr,
            )
            return 2

    start = time.perf_counter()
    payload = probe_skill_distribution(
        repo_root, installed_skills_root=installed_root, skill_names=args.skill
    )

    if args.sync:
        planned = [
            f"{e['skill_name']}/{rel}"
            for e in payload["drifted_skills"]
            for rel in e.get("obsolete_references", [])
        ]
        if planned:
            print("SYNC PLAN: removing obsolete managed references:")
            for rel in planned:
                print(f"  - {rel}")
        try:
            sync_summary = sync_skills(
                repo_root, installed_skills_root=installed_root, skill_names=args.skill
            )
        except OSError as exc:
            print(
                f"[probe-skill-distribution] ERROR: sync failed: {exc}",
                file=sys.stderr,
            )
            return 2
        print(f"SYNC SUMMARY -> {installed_root}")
        if sync_summary["synced_skills"]:
            print(
                f"  synced {sync_summary['synced_skill_count']} skill(s): "
                + ", ".join(sync_summary["synced_skills"])
            )
        else:
            print("  nothing to sync")
        for rel in sync_summary["removed_references"]:
            print(f"  removed obsolete reference: {rel}")
        for item in sync_summary["refused"]:
            where = f" {item['path']}" if item.get("path") else ""
            print(f"  refused: {item['skill_name']}{where}: {item['reason']}")
        for item in sync_summary["failed"]:
            print(f"  failed: {item['skill_name']}: {item['error']}")
        for item in sync_summary["remaining_drift"]:
            print(f"  still drifted after sync: {item['skill_name']} ({item['drift_type']})")
        payload = probe_skill_distribution(
            repo_root, installed_skills_root=installed_root, skill_names=args.skill
        )

    elapsed_ms = round((time.perf_counter() - start) * 1000, 2)

    output: Path | None = None
    if not args.no_write:
        output = Path(args.output).resolve()
        output.write_text(yaml.safe_dump(payload, sort_keys=False), encoding="utf-8")

    print(f"DISTRIBUTION DRIFT SUMMARY{(' -> ' + str(output)) if output else ''}")
    print(f"  installed root: {installed_root} (exists={installed_root.is_dir()})")
    print(
        f"  skills checked: {payload['total_skills_checked']} | "
        f"synchronized: {payload['synchronized_count']} | "
        f"line-ending-only: {payload['line_ending_drift_count']} | "
        f"content drift: {payload['content_drift_count']} | "
        f"missing: {payload['missing_installed_count']}"
    )
    print(f"  elapsed: {elapsed_ms} ms")
    for entry in payload["drifted_skills"]:
        print(
            f"  drift: {entry['skill_name']} ({entry['drift_type']} "
            f"repo_lines={entry['repo_lines']} installed_lines={entry['installed_lines']} "
            f"hash_match={entry['hash_match']} references_match={entry.get('references_match')})"
        )
        for key in ("differing_references", "obsolete_references"):
            for rel in entry.get(key, []):
                print(f"    {key.split('_')[0]}: {rel}")
    if args.sync and not sync_summary["converged"]:
        print(
            "[probe-skill-distribution] ERROR: sync did not converge; see refused, failed or remaining drift above",
            file=sys.stderr,
        )
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
