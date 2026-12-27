"""Exhaustive four-corner verifier for the Peleng S64 binary square."""

from __future__ import annotations

import sys
from itertools import product


FIELDS = (
    "short",
    "long",
    "diagonal",
    "other",
    "short_only",
    "long_only",
    "checker",
    "isolated",
    "constant",
)


def square(calls: object) -> dict[str, int]:
    """Classify a binary square in corner order 0, 34, 6966, 7000."""
    if isinstance(calls, (str, bytes)):
        raise TypeError("calls must be a length-four vector, not text")
    try:
        values = tuple(calls)  # type: ignore[arg-type]
    except TypeError as exc:
        raise TypeError("calls must be an iterable of four binary values") from exc
    if len(values) != 4:
        raise ValueError("calls must contain exactly four values")
    if any(type(value) is not int or value not in (0, 1) for value in values):
        raise ValueError("calls values must be exactly integer 0 or 1")

    a, b, c, d = values
    short = (a != b) + (c != d)
    long = (a != c) + (b != d)
    diagonal = int(a != d)
    other = int(b != c)
    short_only = int(short == 2 and long == 0)
    long_only = int(long == 2 and short == 0)
    checker = int(short == 2 and long == 2)
    isolated = int(sum(values) in (1, 3))
    constant = int(a == b == c == d)
    return {
        "short": int(short),
        "long": int(long),
        "diagonal": diagonal,
        "other": other,
        "short_only": short_only,
        "long_only": long_only,
        "checker": checker,
        "isolated": isolated,
        "constant": constant,
    }


def _expected(bits: tuple[int, int, int, int]) -> dict[str, int]:
    """Independent truth-table definition used by the exhaustive audit."""
    a, b, c, d = bits
    short = int(a != b) + int(c != d)
    long = int(a != c) + int(b != d)
    return {
        "short": short,
        "long": long,
        "diagonal": int(a != d),
        "other": int(b != c),
        "short_only": int(bits in ((0, 1, 0, 1), (1, 0, 1, 0))),
        "long_only": int(bits in ((0, 0, 1, 1), (1, 1, 0, 0))),
        "checker": int(bits in ((0, 1, 1, 0), (1, 0, 0, 1))),
        "isolated": int(sum(bits) in (1, 3)),
        "constant": int(bits in ((0, 0, 0, 0), (1, 1, 1, 1))),
    }


def _verify() -> None:
    for bits in product((0, 1), repeat=4):
        got = square(bits)
        assert got == _expected(bits), (bits, got, _expected(bits))
        assert got["short"] - got["long"] == 2 * (
            got["short_only"] - got["long_only"]
        )
        # A 0--3 diagonal flip must occur on at least one of its two routes.
        if got["diagonal"]:
            assert got["short"] or got["long"]

    for bad in ((), (0, 1, 0), (0, 1, 0, 2), (False, 0, 0, 0), "0100"):
        try:
            square(bad)
        except (TypeError, ValueError):
            pass
        else:
            raise AssertionError(f"accepted invalid input: {bad!r}")

    fixtures = {
        (0, 0, 0, 0): {"constant": 1, "isolated": 0},
        (1, 0, 0, 0): {"isolated": 1, "diagonal": 1, "other": 0},
        (0, 1, 1, 0): {"checker": 1, "short_only": 0, "diagonal": 0},
        (0, 1, 0, 1): {"short_only": 1, "checker": 0, "diagonal": 1},
    }
    for bits, expected in fixtures.items():
        result = square(bits)
        assert all(result[key] == value for key, value in expected.items()), (bits, result)


if __name__ == "__main__":
    _verify()
    print("s64_square: exhaustive 16-pattern audit passed")
