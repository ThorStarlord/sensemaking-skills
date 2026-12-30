"""From repo root, find new Python functions that could reuse an old workflow's data."""

import argparse
import ast
import json
import subprocess


def git(*args):
    return subprocess.check_output(["git", "--no-replace-objects", *args])


def functions(tree):
    return {
        node.name: node
        for node in tree.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        and not node.name.startswith("_")
    }


def bridges(workflow, tree, changes, additions):
    """Find syntactic examples connecting discarded calls to newly added consumers."""
    folder, _, filename = workflow.rpartition("/")
    discarded = {}
    for stmt in ast.walk(tree):
        if isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Call):
            func = stmt.value.func
            if isinstance(func, ast.Name) and func.id in functions(tree):
                discarded.setdefault(func.id, []).append(stmt.lineno)
    for path, source in changes.items():
        if path.rpartition("/")[0] != folder:
            continue
        imports = {
            (alias.asname or alias.name): (node.module, alias.name)
            for node in source.body
            if isinstance(node, ast.ImportFrom) and node.level <= 1
            for alias in node.names
        }
        for fn in functions(source).values():
            bindings = {}
            for stmt in fn.body:
                for call in ast.walk(stmt):
                    if not isinstance(call, ast.Call) or not isinstance(
                        call.func, ast.Name
                    ):
                        continue
                    target = imports.get(call.func.id)
                    if target not in additions:
                        continue
                    for arg in call.args + [kw.value for kw in call.keywords]:
                        if isinstance(arg, ast.Name) and arg.id in bindings:
                            producer, line = bindings[arg.id]
                            yield dict(
                                producer=producer,
                                discarded_at=sorted(discarded[producer]),
                                consumer=additions[target],
                                example=path,
                                scope=fn.name,
                                value=arg.id,
                                capture_line=line,
                                use_line=call.lineno,
                            )
                for node in ast.walk(stmt):
                    if isinstance(node, ast.Name) and isinstance(
                        node.ctx, (ast.Store, ast.Del)
                    ):
                        bindings.pop(node.id, None)
                if (
                    isinstance(stmt, ast.Assign)
                    and len(stmt.targets) == 1
                    and isinstance(stmt.targets[0], ast.Name)
                    and isinstance(stmt.value, ast.Call)
                    and isinstance(stmt.value.func, ast.Name)
                ):
                    module, name = imports.get(stmt.value.func.id, (None, None))
                    if module == filename[:-3] and name in discarded:
                        bindings[stmt.targets[0].id] = name, stmt.lineno


def discover(base, workflow):
    old, now = [
        git("rev-parse", "--verify", "--end-of-options", rev + "^{commit}")
        .decode()
        .strip()
        for rev in (base, "HEAD")
    ]
    git("merge-base", "--is-ancestor", old, now)
    tree = ast.parse(git("cat-file", "blob", old + ":" + workflow))
    names = {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)}
    names.update(
        node.arg for node in ast.walk(tree) if isinstance(node, (ast.arg, ast.keyword))
    )
    paths = (
        git(
            "diff",
            "--no-renames",
            "--name-only",
            "-z",
            "--diff-filter=AM",
            old,
            now,
            "--",
            "*.py",
        )
        .decode(errors="surrogateescape")
        .split("\0")
    )
    previous = set(
        git("ls-tree", "-r", "--name-only", "-z", old)
        .decode(errors="surrogateescape")
        .split("\0")
    )
    changes, additions = {}, {}
    found, skipped = [], []
    for path in filter(None, paths):
        try:
            before = (
                functions(ast.parse(git("cat-file", "blob", old + ":" + path)))
                if path in previous
                else {}
            )
            source = ast.parse(git("cat-file", "blob", now + ":" + path))
        except (SyntaxError, ValueError):
            skipped.append(path)
            continue
        if path.rpartition("/")[0] == workflow.rpartition("/")[0]:
            changes[path] = source
        for name, fn in functions(source).items():
            if name in before:
                continue
            if path in changes:
                additions[path.rpartition("/")[2][:-3], name] = dict(
                    path=path, function=name, line=fn.lineno
                )
            args = fn.args
            inputs = [a.arg for a in args.posonlyargs + args.args + args.kwonlyargs]
            shared = names.intersection(inputs)
            if len(shared) >= 2:
                found.append(
                    dict(
                        path=path,
                        line=fn.lineno,
                        function=name,
                        shared=sorted(shared),
                        other=sorted(set(inputs) - shared),
                        context=ast.get_docstring(source),
                    )
                )
    # Follow direct sibling imports into new callers of promising leads.
    examples = list(bridges(workflow, tree, changes, additions))
    known = {(item["path"], item["function"]) for item in found}
    known.update((b["consumer"]["path"], b["consumer"]["function"]) for b in examples)
    routes = []
    for path, source in changes.items():
        imports = {
            alias.asname or alias.name: additions[(node.module, alias.name)]
            for node in source.body
            if isinstance(node, ast.ImportFrom) and node.level <= 1
            for alias in node.names
            if (node.module, alias.name) in additions
        }
        for name, fn in functions(source).items():
            for node in ast.walk(fn):
                if not isinstance(node, ast.Call) or not isinstance(
                    node.func, ast.Name
                ):
                    continue
                target = imports.get(node.func.id)
                if target and (target["path"], target["function"]) in known:
                    routes.append(
                        dict(path=path, function=name, line=node.lineno, uses=target)
                    )
    return dict(
        callers=routes,
        base=old,
        head=now,
        workflow=workflow,
        skipped=skipped,
        reuse_examples=examples,
        leads=found,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base")
    parser.add_argument("workflow")
    print(json.dumps(discover(**vars(parser.parse_args())), indent=2))
