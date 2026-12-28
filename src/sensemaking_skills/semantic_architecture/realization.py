"""Contrast observable behavior with expectations supplied before replay."""

from itertools import combinations


def compare(expected, observed, baseline, inputs=None):
    if not isinstance(expected, dict) or not expected:
        raise ValueError("supply named expected outcomes")
    if not isinstance(observed, dict) or baseline not in observed:
        raise ValueError("missing baseline")
    for row in [expected, *observed.values()]:
        if not isinstance(row, dict) or set(row) != set(expected):
            raise ValueError("every realization needs exactly the same cases")
        if any(type(v) not in (int, str) for v in row.values()):
            raise ValueError("outcomes must be integers or strings")
    ambiguous = []
    if inputs is not None:
        if (
            not isinstance(inputs, dict)
            or set(inputs) != set(expected)
            or any(not isinstance(x, str) or not x.strip() for x in inputs.values())
        ):
            raise ValueError("provide one nonempty visible-input fingerprint per case")
        groups = {}
        for case, fingerprint in inputs.items():
            groups.setdefault(fingerprint, []).append(case)
        ambiguous = [
            sorted(group)
            for group in groups.values()
            if len({expected[c] for c in group}) > 1
        ]
    matched = {
        arm: {case for case in expected if row[case] == expected[case]}
        for arm, row in observed.items()
    }
    failures = set(expected) - matched[baseline]
    shared = set(expected).difference(*matched.values())
    contrasts = {}
    for arm, passed in matched.items():
        contrasts[arm] = {
            "gains": sorted(passed - matched[baseline]),
            "regressions": sorted(matched[baseline] - passed),
            "unresolved": sorted(set(expected) - passed),
        }
    # Only propose pairs that preserve the baseline and outperform both
    # constituents in combination. Never infer that a union can be built.
    pairs = []
    if (
        not ambiguous
        and not shared
        and not any(len(hit) == len(expected) for hit in matched.values())
    ):
        for a, b in combinations(sorted(matched), 2):
            left, right = matched[a], matched[b]
            if left - right and right - left and left | right == set(expected) - shared:
                pairs.append(
                    {
                        "arms": [a, b],
                        "protect_from_first": sorted(left - right),
                        "protect_from_second": sorted(right - left),
                    }
                )
    sufficient = sorted(k for k, v in matched.items() if len(v) == len(expected))
    if ambiguous:
        move = "verify conflicting expectations or obtain a distinguishing observation"
        sufficient = []
    elif not failures:
        move = "retain baseline under tested conditions"
    elif shared:
        move = "investigate shared failure before choosing a realization"
    elif sufficient:
        move = "verify sufficient alternatives on unseen cases"
    elif pairs:
        move = "construct and test a combination"
    else:
        move = "no pair covers the required outcomes"
    return dict(
        inputs_checked=inputs is not None,
        indistinguishable_cases=ambiguous,
        baseline=baseline,
        observed_contrasts=contrasts,
        shared_failures=sorted(shared),
        sufficient=sufficient,
        candidate_pairs=pairs,
        next_inquiry=move,
        limit="Equal case coverage only. No cost ranking, causal attribution or authorization.",
    )
