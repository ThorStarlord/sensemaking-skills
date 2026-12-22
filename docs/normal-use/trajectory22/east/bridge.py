"""Temporary expansion for pure single-required-parameter renames. No target execution."""
import ast
from hashlib import sha256


def signature(source):
    tree = ast.parse(source)
    if len(tree.body) != 1 or type(tree.body[0]) != ast.FunctionDef:
        raise ValueError("expected one standalone function")
    f = tree.body[0]
    a = f.args
    if (len(a.args) != 1 or a.defaults or a.posonlyargs or a.kwonlyargs or
            a.vararg or a.kwarg or f.decorator_list or getattr(f, "type_params", [])):
        raise ValueError("expected one required positional-or-keyword parameter")
    if len(f.body) != 1 or not isinstance(f.body[0], ast.Return):
        raise ValueError("expected a single return expression")
    for n in ast.walk(f.body[0]):
        if not isinstance(n, (ast.Return, ast.Name, ast.Load, ast.Constant, ast.BinOp,
                              ast.operator, ast.UnaryOp, ast.unaryop, ast.Subscript, ast.Slice)):
            raise ValueError("unsupported expression")
    return f, a.args[0].arg


def expand(old, new, blocked):
    if blocked["status"] != "NO_SINGLE_FILE_ORDER" or blocked["reasons"]:
        raise ValueError("requires complete blocked rehearsal")
    f, previous = signature(old)
    g, replacement = signature(new)
    if previous == replacement or {previous, replacement, f.name} & {"_missing", "object", "TypeError"}:
        raise ValueError("ambiguous names")
    if any(isinstance(n, ast.Name) and n.id != previous for n in ast.walk(f.body[0])):
        raise ValueError("nonlocal dependency")
    g.args.args[0].arg = previous
    for n in ast.walk(g.body[0]):
        if isinstance(n, ast.Name):
            if n.id != replacement:
                raise ValueError("unexpected reference")
            n.id = previous
    if ast.dump(f) != ast.dump(g):
        raise ValueError("more than a rename")
    return f"""_missing = object()
def {f.name}({previous}=_missing, *, {replacement}=_missing):
    if ({previous} is _missing) == ({replacement} is _missing):
        raise TypeError("supply exactly one spelling")
    if {previous} is _missing:
        {previous} = {replacement}
    {ast.unparse(f.body[0])}"""


def resume(actual, record, target, consumers, retired=()):
    # consumers are explicitly supported direct calls, not arbitrary source files
    if (sha256(actual.encode()).hexdigest() != record["expanded"] or
            sha256(target.encode()).hexdigest() != record["target"]):
        return "REPLAN", []
    f, arg = signature(target)
    missing = set(record["supported"]) - set(consumers)
    if missing != set(retired):
        return "CHECK_SUPPORT", sorted(missing)
    stale = []
    for label, expression in consumers.items():
        call = ast.parse(expression, mode="eval").body
        if (not isinstance(call, ast.Call) or not isinstance(call.func, ast.Name)
                or call.func.id != f.name or len(call.args)+len(call.keywords)!=1
                or any(isinstance(x, ast.Starred) for x in call.args)
                or any(k.arg is None for k in call.keywords)):
            return "UNKNOWN", []
        if call.keywords and call.keywords[0].arg != arg:
            stale.append(label)
    return ("KEEP" if stale else "REVIEW_CONTRACTION" if consumers else "UNKNOWN"), stale
