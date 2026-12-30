"""Sample a live feed before the next sampling request exists."""

from inspect import signature
from more_itertools import extract

ready = False


def indices():
    yield 2
    if not ready:
        raise RuntimeError("requested another index before first delivery")
    yield 5


kwargs = {"monotonic": True} if "monotonic" in signature(extract).parameters else {}
try:
    samples = extract(iter(range(10)), indices(), **kwargs)
    print(next(samples))
    ready = True
    print(next(samples))
except RuntimeError as error:
    print(error)
