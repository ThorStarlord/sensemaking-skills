"""Read-only, story-specific staging experiment. Prints local manuscript text."""

import argparse
import hashlib
import json
from pathlib import Path


def preview(root, prior=None):
    paths = [f"chapter_01/scene_0{i}/expression.md" for i in range(2, 6)]
    paths.append("chapter_02/scene_01/expression.md")
    pages = {}
    for name in paths:
        path = root / name
        if not path.resolve().is_relative_to(root.resolve()):
            raise ValueError("outside story")
        pages[name] = path.read_text(encoding="utf8").strip()
    signature = hashlib.sha256(json.dumps(pages, sort_keys=True).encode()).hexdigest()
    if prior is not None and signature != prior:
        raise ValueError("stale preview: reread the changed scenes")
    setup, discovery, light, refusal, echo = paths
    if "ledger" not in pages[discovery].lower() or "match" not in pages[light].lower():
        raise ValueError("expected staging changed: inspect sources")

    def source(path):
        return f"[{path}]\n{pages[path]}"

    return {
        "fingerprint": signature,
        "setup": source(setup),
        "keep": source(discovery) + "\n\n" + source(light),
        "delay Mara and reader": source(light) + "\n\n" + source(discovery),
        "delay reader only": (
            "[new] Mara read the entry twice. She shut the book and reached for the matches.\n\n"
            + source(light)
            + "\n\n[new] The spent match broke between her fingers. She could still see "
            "her brother’s name in the magistrate’s hand, the last line she had read before she lit the beacon."
        ),
        "basis for new passage": source(discovery),
        "later": [source(refusal), source(echo)],
        "choice": "Should the rescue reveal mercy immediately, or should the refusal change how we read the rescue? Check why the working beacon needs repair the next morning.",
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("story", type=Path)
    p.add_argument("--check")
    args = p.parse_args()
    try:
        for label, value in preview(args.story, args.check).items():
            print(
                label,
                "\n",
                "\n".join(value) if isinstance(value, list) else value,
                "\n",
            )
    except (OSError, ValueError) as error:
        p.error(str(error))
