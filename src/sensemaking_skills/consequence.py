"""Blind transfer rehearsal for paired works, with no model or file writes."""
import hashlib
import json
import secrets


def _text(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("use nonempty text")
    return value.strip()


def _stamp(value):
    raw = json.dumps(value, sort_keys=True, ensure_ascii=False).encode()
    return hashlib.sha256(raw).hexdigest()


def rehearse(work, review=None, *, seed=None):
    """Keep intended pairings private. Allow ambiguity without forcing a winner."""
    if not isinstance(work, dict) or set(work) != {"question", "paths"}:
        raise ValueError("provide question and paths")
    question = _text(work["question"])
    paths = work["paths"]
    if not isinstance(paths, list) or not 2 <= len(paths) <= 6:
        raise ValueError("provide two to six paths")
    for row in paths:
        if not isinstance(row, dict) or set(row) != {"earlier", "later", "intent"}:
            raise ValueError("each path needs earlier, later and private intent")
        for part in row.values():
            _text(part)
    for side in ("earlier", "later"):
        if len({_text(row[side]) for row in paths}) != len(paths):
            raise ValueError(f"indistinguishable {side} texts, revise the contrast")

    if review is not None:
        if not isinstance(review, dict) or set(review) != {"session", "answers"}:
            raise ValueError("return session and answers")
        session = review["session"]
        if not isinstance(session, dict) or set(session) != {"seed", "revision"}:
            raise ValueError("return the original session")
        seed = _text(session["seed"])
    seed = seed or secrets.token_hex(16)
    session = {"seed": seed, "revision": _stamp([seed, work])}
    if review is not None and session != review["session"]:
        raise ValueError("work or session changed, obtain a new reading before reuse")

    # Order each set by its own content. No shared ordinal or public key.
    def arrange(side, labels):
        rows = sorted(paths, key=lambda row: _stamp([seed, side, row[side]]))
        return dict(zip(labels, rows))

    earlier = arrange("earlier", "ABCDEF")
    later = arrange("later", "123456")
    if review is None:
        return {
            "question": question,
            "earlier": {k: v["earlier"] for k, v in earlier.items()},
            "later": {k: v["later"] for k, v in later.items()},
            "instructions": "For each later text choose an earlier letter or ? independently. "
                            "Reuse letters if needed. Explain what in the work supports your reading.",
            "return": {"session": session, "answers": {
                key: {"choice": "", "reason": ""} for key in later}},
        }

    answers = review["answers"]
    if not isinstance(answers, dict) or answers.keys() != later.keys():
        raise ValueError("answer every later text once")
    readings = []
    for key, row in later.items():
        answer = answers[key]
        if not isinstance(answer, dict) or set(answer) != {"choice", "reason"}:
            raise ValueError("each answer needs choice and reason")
        choice = _text(answer["choice"])
        if choice != "?" and choice not in earlier:
            raise ValueError("unknown earlier text")
        expected = next(k for k, v in earlier.items() if v is row)
        readings.append({"later": key, "intended": expected, "choice": choice,
                         "intent": row["intent"], "reason": _text(answer["reason"]),
                         "result": "uncertain" if choice == "?" else
                                   "aligned" if choice == expected else "different"})
    return {"readings": readings, "session": session, "action_authorized": False,
            "limit": "Alignment with intended pairings cannot establish quality or causal benefit."}
