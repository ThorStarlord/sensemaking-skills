"""Shared pure lexical discovery primitives for knowledge, lessons and trials.

The caller owns corpus selection, question validation, source-path routes,
ranking and epistemic interpretation. These functions match supplied text;
they do not read a repository, select a method or establish applicability.
"""
from __future__ import annotations

import re


_QUESTION_WORD = re.compile(r"[^\W_]+", re.UNICODE)


def _query_tokens(text: str) -> tuple[str, ...]:
    """Case-folded distinct words for lexical discovery, not semantic analysis."""
    return tuple(dict.fromkeys(
        word for word in _QUESTION_WORD.findall(text.casefold()) if len(word) >= 2
    ))


_INFLECTIONS = ("ing", "ed", "es", "s")


def _stem(word: str) -> str:
    """Drop one common inflection so plural and tense forms of a query word can match.

    Lexical discovery only: "subagents" and "subagent" share a stem, while "already" does
    not reduce to "read". Short words keep their spelling so that little ones are not mangled.
    """
    for suffix in _INFLECTIONS:
        if word.endswith(suffix) and len(word) - len(suffix) >= 4:
            return word[: -len(suffix)]
    return word


# Function words and question scaffolding carry no topic. They are dropped before
# lexical ranking so that they cannot lift an unrelated claim above a content match.
_FUNCTION_WORDS = frozenset("""
a about above after again against all also am an and any are as at be because been
before being below between both but by can could did do does doing done down during
each either few for from further had has have having he her here hers him his how i
if in into is it its itself just let may me might more most must my no nor not now of
off on once only or other our out over own same shall she should so some such than
that the their them then there these they this those through to too under until up us
very via was we were what when where whether which while who whom why will with
within would yet you your
""".split())
# Shorter query words match only as whole words or stems, so "act" does not match "exact".
_SUBSTRING_MIN_LENGTH = 5


def _lexical_hit(word: str, name: str, statement: str, stems: set[str]) -> bool:
    """Whole word or inflection match; substring matching only for longer words."""
    if _stem(word) in stems:
        return True
    return len(word) >= _SUBSTRING_MIN_LENGTH and (word in name or word in statement)


def _match_content_words(
    words: tuple[str, ...], name: str, statement: str,
) -> tuple[str, ...]:
    """Return ordered matches using the same case-folded lexical text policy.

    Callers supply their own case-folded ID/name and searchable text, and
    filter function words before calling. Preserve input word order.
    """
    stems = {_stem(word) for word in _QUESTION_WORD.findall(f"{name} {statement}")}
    return tuple(word for word in words if _lexical_hit(word, name, statement, stems))
