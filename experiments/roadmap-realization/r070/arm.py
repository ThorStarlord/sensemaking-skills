"""Read a committed snapshot and optionally score an already completed blind vote."""

import argparse
import hashlib
import json
import re
import subprocess
import tomllib

ROAD = "docs/forward/development-roadmap.md"
ACTIONS = ".sensemaking/evidence/operator-actions.json"
REPORT = ".sensemaking/evidence/operator-decisions.md"
GAME = "docs/normal-use/2026-12-23-horizon2-ohmygame-results.md"


def score(ballots):
    if not isinstance(ballots, dict) or len(ballots) != 3:
        raise ValueError("need three distinct projects")
    total = 0
    for project, row in ballots.items():
        picks, key = row["picks"], row["key"]
        if (
            not project.strip()
            or not isinstance(key, str)
            or sorted(key) != list("BBBBBSSSSS")
        ):
            raise ValueError("need five proposals per arm")
        if (
            not isinstance(picks, list)
            or len(picks) != 3
            or any(type(i) is not int or not 1 <= i <= 10 for i in picks)
            or len(set(picks)) != 3
        ):
            raise ValueError("need three distinct positions")
        total += sum(key[i - 1] == "S" for i in picks)
    return total


def decide(read, ballots=None):
    version = tomllib.loads(read("pyproject.toml"))["project"]["version"]
    drift = {}
    for name in ["README.md", "STATUS.md"]:
        claims = re.findall(r"^\*\*Source version:\*\* (\S+)", read(name), re.M)
        if claims != [version]:
            drift[name] = claims
    road = read(ROAD).split("## Active development-roadmap record", 1)[1]
    statement = re.search(r"^- Statement: (.+)$", road, re.M)[1]
    report = read(REPORT)
    actions = json.loads(read(ACTIONS))

    def success(row):
        q = row["queries"]
        return (
            row["passed"] is True
            and len(q) == 1
            and sorted(row["effects"]) == ["iris", "jade"]
            and q[0] in row["effects"]
            and row["snapshots"][q[0] + "-peer.json"] == "Export pending"
        )

    passed = sum(map(success, actions.values()))
    aligned = (
        len(actions) == passed == 5
        and "base" in actions
        and "GDA-006 tie" in statement
        and "changed receipt identities" in statement
        and "Both successors made the same decisions" in report
        and hashlib.sha256(report.encode()).hexdigest() in road
        and "Overall verdict: Functional tie" in read(GAME)
    )
    picks = score(ballots) if ballots is not None else None
    if not aligned:
        choice = "Review changed evidence before allocating work."
    elif picks is None:
        choice = (
            "Fund blinded origination comparison first. Withhold new recovery tooling."
        )
    elif picks < 5:
        choice = "Study winning bare proposals and revise origination guidance before scaling."
    else:
        choice = "Seek owner approval for eight Auteur cycles against ordinary notes."
    return dict(
        purpose="Help a returning developer originate and carry through worthwhile work.",
        source_version=version,
        stale_or_missing=drift,
        parallel="Reconcile source claims."
        if drift
        else "No source header repair indicated.",
        active_plan=statement,
        operator_passes=passed,
        control_pass=success(actions["base"]),
        recommendation=choice,
        sensemaking_picks=picks,
        reopen="Reconsider recovery on a real changed-identity incident with repeatable ordinary-agent failure.",
        evidence=[
            ROAD,
            ACTIONS,
            REPORT,
            GAME,
            "pyproject.toml",
            "README.md",
            "STATUS.md",
        ],
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("repo")
    parser.add_argument("--ballots", type=argparse.FileType("r"))
    args = parser.parse_args()

    def git(*cmd):
        return subprocess.check_output(
            ["git", "--no-replace-objects", "-C", args.repo, *cmd]
        ).decode()

    rev = git("rev-parse", "--verify", "HEAD^{commit}").strip()
    try:
        result = decide(
            lambda p: git("show", rev + ":" + p),
            json.load(args.ballots) if args.ballots else None,
        )
    except (
        ValueError,
        KeyError,
        TypeError,
        IndexError,
        AttributeError,
        subprocess.CalledProcessError,
    ) as err:
        parser.error("Cannot establish decision inputs: " + str(err))
    print(json.dumps(dict(revision=rev, **result), indent=2))
