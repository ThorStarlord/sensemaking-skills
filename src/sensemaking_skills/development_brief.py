"""Maintain a reviewed receiving section of the living brief. No semantic writes."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

BRIEF = "docs/development-brief.md"
BEGIN = "<!-- sensemaking:continuation -->"
END = "<!-- /sensemaking:continuation -->"
VIEWS = (
    "docs/forward/product-definition.md",
    "docs/forward/product-design.md",
    "docs/forward/product-architecture.md",
    "docs/forward/development-roadmap.md",
    "docs/adaptive-stage-selection.md",
    "docs/owner-decision-brief.md",
    "docs/developmental-responsibilities.md",
    "docs/developmental-history.md",
)
EVIDENCE_PATHS = (
    "docs/normal-use",
    ":(glob)experiments/**/README.md",
    ".sensemaking/evidence",
    ".sensemaking/knowledge",
    ".sensemaking/register",
)
FIELDS = {
    "intent": "Governing intent and limits",
    "previous": "Previously expected",
    "observed": "Evidence and limits",
    "change": "What changed and why",
    "alternative": "Alternative and reopening condition",
    "next": "Next use and recovery",
    "test": "Prediction, comparison and reversal",
}


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args]).decode().strip()


def snapshot(root, path):
    if not isinstance(path, str) or not re.fullmatch(r"[\w./-]+", path):
        raise ValueError(f"invalid source {path!r}")
    file = root / path
    if (
        file == root / BRIEF
        or file.resolve() != file
        or not file.is_file()
        or not file.is_relative_to(root)
        or file.relative_to(root).as_posix() != path
    ):
        raise ValueError(f"expected local regular source {path}")
    git(root, "ls-files", "--error-unmatch", "--", path)
    return hashlib.sha256(file.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def evidence_index(root):
    """Detect even previously unknown evidence without embedding the manifest."""
    entries = subprocess.check_output(
        [
            "git",
            "-C",
            str(root),
            "ls-files",
            "-s",
            "-z",
            "--",
            *EVIDENCE_PATHS,
        ]
    )
    return "<!-- evidence-index " + hashlib.sha256(entries).hexdigest() + " -->"


def local_evidence(root):
    """Keep local drafts out of the shared brief and its tracked index."""
    paths = subprocess.check_output(
        [
            "git",
            "-C",
            str(root),
            "ls-files",
            "-z",
            "--others",
            "--modified",
            "--exclude-standard",
            "--",
            *EVIDENCE_PATHS,
        ]
    )
    return sorted(set(paths.split(b"\0")) - {b""})


def render(root, data):
    if not isinstance(data, dict) or set(data) != set(FIELDS) | {"sources"}:
        raise ValueError("expected sources and " + ", ".join(FIELDS))
    lines = [
        BEGIN,
        "## Resume development",
        "",
        "Working assessment. No new authority.",
        "",
    ]
    for key, label in FIELDS.items():
        value = data[key]
        if (
            not isinstance(value, str)
            or not value.strip()
            or len(value) > 1200
            or len(value.splitlines()) != 1
            or "<!--" in value
        ):
            raise ValueError(f"expected a short paragraph for {key}")
        lines.extend([f"**{label}.** {value.strip()}", ""])
    paths = data["sources"]
    if (
        not isinstance(paths, list)
        or not paths
        or not all(isinstance(p, str) for p in paths)
    ):
        raise ValueError("supply consequential tracked sources")
    lines.extend(["### Recheck before continuing", ""])
    for path in sorted(set(paths).union(p for p in VIEWS if (root / p).exists())):
        digest = snapshot(root, path)
        record = ""
        if path in VIEWS:
            match = re.search(r"^- Record: `([^`]+)`", (root / path).read_text(), re.M)
            if match:
                record = f" · `{match[1]}`"
        link = path[5:] if path.startswith("docs/") else "../" + path
        lines.append(f"- [{path}]({link}){record} <!-- sha256 {digest} -->")
    return "\n".join([*lines, evidence_index(root), END])


def split(text):
    if BEGIN not in text and END not in text:
        title, sep, body = text.partition("\n")
        if title.startswith("# "):
            return title + "\n\n", "", sep + body
        return "", "", "\n\n" + text
    before, _, rest = text.partition(BEGIN)
    body, _, after = rest.partition(END)
    if text.count(BEGIN) != 1 or text.count(END) != 1 or END not in rest:
        raise ValueError("ambiguous continuation boundaries")
    return before, BEGIN + body + END, after


def run(root, mode, proposal=None, expected=None):
    root = root.resolve()
    if Path(git(root, "rev-parse", "--show-toplevel")).resolve() != root:
        raise ValueError("use repository root")
    file = root / BRIEF
    if file.is_symlink() or file.parent.resolve() != file.parent:
        raise ValueError("unsafe brief path")
    original = file.read_bytes() if file.exists() else b""
    token = hashlib.sha256(original).hexdigest()
    before, old, after = split(original.decode() or "# Development brief\n")
    print("Brief SHA256", token)
    pins = re.findall(r"^- \[([^\]]+)\].*<!-- sha256 ([a-f0-9]{64}) -->\r?$", old, re.M)
    changed = []
    if old and (
        len(re.findall(r"^- \[", old, re.M)) != len(pins)
        or len(dict(pins)) != len(pins)
    ):
        changed.append("malformed or duplicate source entries")
    index_changed = bool(old and evidence_index(root) not in old)
    if index_changed:
        changed.append(
            "indexed docs/normal-use, experiment READMEs, .sensemaking/evidence, .sensemaking/knowledge or .sensemaking/register"
        )
    for path, digest in pins:
        try:
            if snapshot(root, path) != digest:
                changed.append(path)
        except (ValueError, subprocess.CalledProcessError):
            changed.append(path)
    changed.extend(p for p in VIEWS if (root / p).exists() and p not in dict(pins))
    if not pins:
        print("No maintained source list yet.")
    for path in changed:
        print("Reconsider", path)
    local = local_evidence(root) if mode == "read-only" else []
    for path in local:
        print("Local change", json.dumps(path.decode(errors="surrogateescape")))
    if proposal is None:
        if mode != "read-only":
            raise ValueError("a reviewed proposal is required")
        if old and (
            after.strip()
            or before.partition("\n")[2].strip()
            or (before.strip() and not before.startswith("# "))
        ):
            print(
                f"Partial view. Read {BRIEF} for context outside the maintained section before acting."
            )
        if index_changed:
            # These are clues relative to HEAD. The old digest cannot identify
            # every changed file, especially after commits.
            staged = subprocess.check_output(
                [
                    "git",
                    "-C",
                    str(root),
                    "diff",
                    "--cached",
                    "--name-only",
                    "--no-renames",
                    "-z",
                    "--",
                    *EVIDENCE_PATHS,
                ]
            )
            for path in staged.split(b"\0"):
                if path:
                    print(
                        "Staged candidate",
                        json.dumps(path.decode(errors="surrogateescape")),
                    )
        review = bool(changed or local or not pins)
        if review:
            print("Reassess before resuming. Treat the saved next step as historical.")
        else:
            print(
                "Sources match. Check whether the proposed work has already succeeded."
            )
        print(old or original.decode())
        return int(review)
    block = render(root, proposal)
    token = hashlib.sha256(original + b"\0" + block.encode()).hexdigest()
    if mode == "read-only":
        print("Preview compares text. A match does not validate the proposed action.")
        if local:
            print(
                "Check whether local evidence changes the decision before applying. "
                "The preview token excludes unpinned local drafts."
            )
    print("Preview SHA256", token)
    for path in dict(pins):
        if f"- [{path}](" not in block:
            print("Retiring reference", path)
    print(block)
    if mode == "read-only":
        return int(block != old)
    if mode not in ("assessment", "development") or expected != token:
        raise ValueError("review the current proposal and supply its preview SHA256")
    if old == block:
        return 0
    file.parent.mkdir(exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=file.parent, delete=False) as tmp:
        temp = Path(tmp.name)
    try:
        temp.write_bytes((before + block + after).encode())
        temp.chmod(file.stat().st_mode & 0o777 if file.exists() else 0o644)
        if (file.read_bytes() if file.exists() else b"") != original or render(
            root, proposal
        ) != block:
            raise ValueError("inputs moved during preparation")
        temp.replace(file)
    finally:
        temp.unlink(missing_ok=True)
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    parser.add_argument(
        "--mode",
        choices=("read-only", "assessment", "development"),
        default="read-only",
    )
    parser.add_argument(
        "--proposal", action="store_true", help="read reviewed JSON from stdin"
    )
    parser.add_argument("--expect", help="preview SHA256 from --proposal")
    args = parser.parse_args()
    try:
        return run(
            args.repo,
            args.mode,
            json.load(sys.stdin) if args.proposal else None,
            args.expect,
        )
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    sys.exit(main())
