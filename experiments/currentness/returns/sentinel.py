"""Reject a reserved batch size using the library validator."""

import attrs

if hasattr(attrs.validators, "ne"):

    @attrs.define
    class Batch:
        size: int = attrs.field(validator=attrs.validators.ne(0))

    print(Batch(8))
    try:
        Batch(0)
    except ValueError:
        print("reserved size rejected")
    else:
        raise AssertionError("zero accepted")
else:
    print("no built-in ne")
