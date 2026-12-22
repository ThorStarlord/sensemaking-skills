"""Generate and challenge journeys within a bounded, explicitly authored product model."""
from __future__ import annotations

from heapq import heappop, heappush
from itertools import combinations

MAX_STATES = 4096


def _names(values, field, maximum=32):
    if (not isinstance(values, list) or len(values) > maximum
            or any(not isinstance(x, str) or not x.strip() or x.strip() != x or len(x) > 120
                   for x in values) or len(set(values)) != len(values)):
        raise ValueError(f"{field} needs up to {maximum} distinct nonempty names")
    return frozenset(values)


def _mapping(data, field, maximum):
    if not isinstance(data, dict) or not data:
        raise ValueError(f"{field} needs a nonempty object")
    _names(list(data), field, maximum)
    return data


def _apply(state, rule):
    needs, excludes, adds, removes = rule
    if needs <= state and not excludes & state:
        return (state - removes) | adds
    return None


def _units(n):
    if type(n) is not int or not 0 <= n <= 1_000_000:
        raise ValueError("costs and budgets must be integers in 0..1000000")
    return n


def _search(states, rules, goal, limit, costs, budget):
    queue = [(0, 0, (), states)]
    best = {states: {(0, 0)}}
    labels = 1
    capped = False
    while queue:
        spent, depth, path, current = heappop(queue)
        if (spent, depth) not in best[current]:
            continue
        if all(goal <= s for s in current):
            return {"status": "found", "steps": list(path), "cost": spent}
        for name, rule in rules.items():
            price = spent + costs[name]
            if budget is not None and price > budget:
                continue
            after = tuple(_apply(s, rule) for s in current)
            if None in after:
                continue
            score = (price, depth + 1)
            # A cheaper prefix can exhaust the step allowance. Keep shorter
            # alternatives until a prefix dominates on both dimensions.
            known = best.get(after, set())
            if any(c <= price and n <= depth + 1 for c, n in known):
                continue
            if depth == 32:
                capped = True
                continue
            if labels >= limit:
                return {"status": "limit"}
            labels += 1
            best[after] = {s for s in known if s[0] < price or s[1] < depth + 1}
            best[after].add(score)
            heappush(queue, (*score, (*path, name), after))
    return {"status": "limit" if capped else "unreachable_in_model"}


def _trace(state, rules, steps, goal, costs, budget):
    spent = 0
    transitions = []
    for name in steps:
        rule = rules[name]
        after = _apply(state, rule)
        if after is None:
            return {"status": "blocked", "at": name, "missing": sorted(rule[0] - state),
                    "conflicts": sorted(rule[1] & state), "trace": transitions}
        spent += costs[name]
        if budget is not None and spent > budget:
            return {"status": "over_budget", "at": name, "required": spent,
                    "available": budget, "trace": transitions}
        transitions.append({"step": name, "gained": sorted(after - state),
                            "lost": sorted(state - after)})
        state = after
    return {"status": "reached" if goal <= state else "shortfall",
            "missing": sorted(goal - state), "trace": transitions}


def _portfolio(situations, rules, goal, limit, costs, budgets, designs, rows):
    """Cover every individually reachable situation with the fewest fixed routes."""
    singles = {r["situation"]: r for r in rows
               if r["design"] is None and r["situation"] is not None}
    if any(r["status"] == "limit" for r in singles.values()):
        return {"status": "limit"}
    targets = sorted(k for k, r in singles.items() if r["status"] == "found")
    gaps = sorted(situations.keys() - set(targets))
    if not targets:
        return {"status": "unreachable_in_model", "unserved": gaps}

    # A partition assigns each target to one journey. For any one block
    # a single least-cost common path suffices, even if other paths exist.
    full = (1 << len(targets)) - 1
    routes = {}
    for mask in range(full, 0, -1):
        names = [k for i, k in enumerate(targets) if mask & (1 << i)]
        if len(names) == 1:
            row = singles[names[0]]
        else:
            row = _search(tuple(situations[k] for k in names), rules, goal, limit,
                          costs, min(budgets[k] for k in names) if budgets else None)
        if row["status"] == "limit":
            return {"status": "limit", "unserved": gaps}
        if row["status"] == "found":
            steps = row["steps"]
            routes[mask] = {"situations": names, "steps": steps, "cost": row["cost"],
                            "requires_combination": not any(set(steps) <= d for d in designs.values())}
            if mask == full:
                return {"status": "found", "routes": [routes[full]], "unserved": gaps,
                        "needs_routing": False}

    best = {0: ()}
    for mask in range(1, full + 1):
        options = [(block, *best[mask ^ block]) for block in routes if block & mask == block]
        best[mask] = min(options, key=lambda x: (len(x), x))
    return {"status": "found", "routes": [routes[m] for m in best[full]],
            "unserved": gaps, "needs_routing": True}


def _small_build(situations, rules, goal, limit, costs, budgets, designs, rows):
    """Minimize implemented operations at maximum attainable reach."""
    if len(rules) > 8:
        return {"status": "limit", "reason": "more than eight operations"}
    reachable = []
    for row in rows:
        if row["design"] is None and row["situation"] is not None:
            if row["status"] == "limit":
                return {"status": "limit"}
            if row["status"] == "found":
                reachable.append(row["situation"])
    if not reachable:
        return {"status": "unreachable_in_model", "unserved": sorted(situations)}
    for size in range(len(rules) + 1):
        for names in combinations(rules, size):
            subset = {k: rules[k] for k in names}
            trials = []
            for case in reachable:
                result = _search((situations[case],), subset, goal, limit, costs, budgets.get(case))
                if result["status"] == "limit":
                    return {"status": "limit"}
                if result["status"] != "found":
                    break
                trials.append({"design": None, "situation": case, **result})
            else:
                plan = _portfolio(situations, subset, goal, limit, costs, budgets,
                                  designs, trials)
                if plan["status"] == "found":
                    plan["operations"] = list(names)
                return plan
    raise AssertionError("full operation set must reproduce reachable cases")


def explore(model, *, limit=MAX_STATES, compare_builds=False):
    if not isinstance(model, dict) or (set(model) - {"budgets"}) != {"goal", "situations", "operations", "designs"}:
        raise ValueError("expected goal, situations, operations and designs")
    goal = _names(model["goal"], "goal")
    if not goal:
        raise ValueError("goal must be nonempty")
    situations = {k: _names(v, k) for k, v in
                  _mapping(model["situations"], "situations", 6).items()}
    budgets = model.get("budgets", {})
    if "budgets" in model and (not isinstance(budgets, dict) or budgets.keys() != situations.keys()):
        raise ValueError("budgets must cover exactly the named situations")
    budgets = {k: _units(v) for k, v in budgets.items()}
    costs = {}
    rules = {}
    fields = ("needs", "excludes", "adds", "removes")
    for name, rule in sorted(_mapping(model["operations"], "operations", 24).items()):
        if not isinstance(rule, dict) or set(rule) - set(fields) - {"cost"}:
            raise ValueError(f"invalid operation {name}")
        r = tuple(_names(rule.get(f, []), f) for f in fields)
        if r[0] & r[1] or r[2] & r[3] or not (r[2] or r[3]):
            raise ValueError(f"contradictory or empty operation {name}")
        costs[name] = _units(rule.get("cost", 1))
        rules[name] = r
    designs = {k: _names(v, k, 24) for k, v in
               _mapping(model["designs"], "designs", 6).items()}
    if len(designs) < 2 or any(not v or not v <= rules.keys() for v in designs.values()):
        raise ValueError("supply at least two designs using known operations")
    combined = frozenset().union(*designs.values())
    groups = [*designs.items(), (None, combined)]
    cases = [(k, (v,)) for k, v in situations.items()]
    if len(cases) > 1:
        cases.append((None, tuple(situations.values())))
    results = []
    for case, states in cases:
        for design, names in groups:
            available = {k: v for k, v in rules.items() if k in names}
            budget = budgets.get(case) if case else min(budgets.values(), default=None)
            result = _search(states, available, goal, limit, costs, budget)
            if result["status"] == "found":
                path = result["steps"]
                result["requires_combination"] = not any(set(path) <= d for d in designs.values())
                result["replay"] = {k: _trace(v, rules, path, goal, costs, budgets.get(k)) for k, v in situations.items()}
            results.append({"design": design, "situation": case, **result})
    pool = {n: rules[n] for n in sorted(combined)}
    portfolio = _portfolio(situations, pool, goal, limit, costs, budgets, designs, results)
    output = {"portfolio": portfolio, "journeys": results,
              "action_authorized": False, "real_world_verified": False}
    if compare_builds:
        output["small_build"] = _small_build(situations, pool, goal, limit, costs, budgets,
                                             designs, results)
    return output
