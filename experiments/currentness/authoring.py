"""Draft paired author previews or a TypeScript playtest rematch probe."""

import argparse
import ast
from pathlib import PurePosixPath

from discover import discover, functions, git


def pairs(source, targets, leads):
    tree = ast.parse(source)
    imports = {
        alias.asname or alias.name: (node.module, alias.name)
        for node in tree.body
        if isinstance(node, ast.ImportFrom)
        for alias in node.names
    }
    local = functions(tree)
    examples = []
    for test in local.values():
        if not test.name.startswith("test_"):
            continue
        for call in ast.walk(test):
            if not isinstance(call, ast.Call) or not call.args:
                continue
            factory = call.args[0]
            if not isinstance(factory, ast.Call) or not isinstance(
                factory.func, ast.Name
            ):
                continue
            target = imports.get(ast.unparse(call.func))
            if target in targets:
                examples.append((target, factory.func.id, call, test.name))
    for target, factory, change, first in examples:
        if target not in leads or len(change.args) != 1 or change.keywords:
            continue
        if ast.unparse(change.args[0]) != factory + "()":
            continue
        for other, fixture, preview, second in examples:
            if fixture != factory or other == target or first == second:
                continue
            if len(preview.args) != 1 or preview.keywords:
                continue
            name = f"test_compare_{change.func.id}_{preview.func.id}"
            if name in local:
                continue
            local[name] = None
            yield f"""
# Review compatibility first. Evidence: {first}, {second}
def {name}():
    from copy import deepcopy
    original = {factory}()
    before = {preview.func.id}(deepcopy(original))
    after = {preview.func.id}({change.func.id}(deepcopy(original)))
    assert isinstance(before, dict) and isinstance(after, dict)
    delta = {{k: (before[k], after[k]) for k in before.keys() & after.keys()
             if before[k] != after[k]}}
    print(delta)
    assert delta, "No changed value in shared preview fields"
"""


def drafts(base, workflow, tests):
    if workflow.endswith("/playtest.ts"):
        from rematch import rematch

        yield from rematch(base, workflow, tests)
        return
    if workflow.endswith("/deepseek_harness/api.py"):
        from retry import retry_draft

        old, head = [
            git("rev-parse", "--verify", "--end-of-options", ref + "^{commit}")
            .decode()
            .strip()
            for ref in (base, "HEAD")
        ]
        git("merge-base", "--is-ancestor", old, head)
        yield from retry_draft(dict(base=old, head=head, workflow=workflow), tests)
        return
    report = discover(base, workflow)
    head = report["head"]
    targets, leads = candidates(report)
    yield from pairs(git("cat-file", "blob", head + ":" + tests), targets, leads)


def candidates(report):
    head = report["head"]
    targets = set()
    leads = set()
    for item in report["leads"]:
        folder = PurePosixPath(item["path"]).parent
        if not folder.parts or folder.parts[0] != "src":
            continue
        prefix = ".".join(folder.parts[1:])
        leads.add((prefix + "." + PurePosixPath(item["path"]).stem, item["function"]))
        for path in (
            git(
                "diff",
                "--name-only",
                "--diff-filter=M",
                report["base"],
                head,
                "--",
                str(folder),
            )
            .decode()
            .splitlines()
        ):
            file = PurePosixPath(path)
            if file.parent != folder or file.suffix != ".py":
                continue
            old, new = [
                functions(ast.parse(git("cat-file", "blob", rev + ":" + path)))
                for rev in (report["base"], head)
            ]
            for name in new.keys() - old.keys():
                targets.add((prefix + "." + file.stem, name))
    return targets, leads


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("base", "workflow", "tests"):
        parser.add_argument(key)
    for draft in drafts(**vars(parser.parse_args())):
        print(draft)
