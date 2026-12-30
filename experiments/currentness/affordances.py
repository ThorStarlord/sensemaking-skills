"""Find new Python callables, optional inputs and candidate usage examples. Static only."""

import argparse
import ast
import json
import subprocess


def git(*args):
    return subprocess.check_output(["git", "--no-replace-objects", *args])


def parse(ref, path):
    return ast.parse(git("cat-file", "blob", ref + ":" + path))


def definitions(tree):
    for node in tree.body:
        items = node.body if isinstance(node, ast.ClassDef) else [node]
        for fn in items:
            if isinstance(
                fn, (ast.FunctionDef, ast.AsyncFunctionDef)
            ) and not fn.name.startswith("_"):
                yield (node.name if node is not fn else "", fn.name), fn


def options(before, after):
    # An overload can name an input absent from the final **kwargs implementation.
    prev = {}
    for key, fn in definitions(before):
        old = fn.args
        prev.setdefault(key, set()).update(
            a.arg for a in old.posonlyargs + old.args + old.kwonlyargs
        )
    for key, fn in definitions(after):
        if key not in prev:
            continue
        args = fn.args
        known = prev[key]
        positional = args.posonlyargs + args.args
        pairs = list(
            zip(positional[len(positional) - len(args.defaults) :], args.defaults)
        ) + list(zip(args.kwonlyargs, args.kw_defaults))
        for arg, value in pairs:
            if (
                arg.arg not in known
                and arg in args.args + args.kwonlyargs
                and value is not None
            ):
                uses = [
                    n.lineno
                    for stmt in fn.body
                    for n in ast.walk(stmt)
                    if isinstance(n, ast.Name)
                    and n.id == arg.arg
                    and isinstance(n.ctx, ast.Load)
                ]
                if uses:
                    yield key, fn.lineno, arg.arg, ast.unparse(value), min(uses)


def scan(base):
    old, new = [
        git("rev-parse", "--verify", "--end-of-options", ref + "^{commit}")
        .decode()
        .strip()
        for ref in (base, "HEAD")
    ]
    git("merge-base", "--is-ancestor", old, new)
    paths = (
        git(
            "diff",
            "--no-renames",
            "--diff-filter=AM",
            "--name-only",
            "-z",
            old,
            new,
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
    additions = []
    uses = {}
    changes = []
    skipped = []
    calls = {}
    for path in sorted(filter(None, paths)):
        try:
            before, after = (
                parse(old, path) if path in previous else ast.parse(""),
                parse(new, path),
            )
            inputs = list(options(before, after))
        except (SyntaxError, ValueError, RecursionError):
            skipped.append(path)
            continue
        prior = dict(definitions(before))
        imports = {
            alias.asname or alias.name
            for node in ast.walk(before)
            if isinstance(node, (ast.Import, ast.ImportFrom))
            for alias in node.names
        }
        for key, fn in definitions(after):
            if key not in prior:
                additions.append(
                    dict(
                        path=path,
                        line=fn.lineno,
                        function=".".join(filter(None, key)),
                        prior_import_name=not key[0] and key[1] in imports,
                    )
                )
        for node in ast.walk(after):
            if isinstance(node, (ast.Name, ast.Attribute)) and isinstance(
                node.ctx, ast.Load
            ):
                name = node.id if isinstance(node, ast.Name) else node.attr
                uses.setdefault(name, []).append([path, node.lineno])
        for key, line, param, default, use in inputs:
            changes.append(
                dict(
                    path=path,
                    line=line,
                    function=".".join(filter(None, key)),
                    parameter=param,
                    default=default,
                    used_at=use,
                )
            )
        for call in ast.walk(after):
            if isinstance(call, ast.Call):
                name = getattr(call.func, "attr", getattr(call.func, "id", None))
                if name:
                    for kw in call.keywords:
                        calls.setdefault((name, kw.arg), []).append([path, call.lineno])
    for item in changes:
        item["possible_examples"] = calls.get(
            (item["function"].split(".")[-1], item["parameter"]), []
        )[:4]
    changes.sort(key=lambda x: -len(x["possible_examples"]))
    for item in additions:
        examples = uses.get(item["function"].split(".")[-1], [])
        item["possible_examples"] = [e for e in examples if e[0] != item["path"]][:4]
    additions.sort(key=lambda x: (x["prior_import_name"], -len(x["possible_examples"])))
    return dict(
        base=old, head=new, skipped=skipped, leads=changes, new_definitions=additions
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base")
    print(json.dumps(scan(parser.parse_args().base), indent=2))
