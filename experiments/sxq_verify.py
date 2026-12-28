"""Verify native input, fixed forecast linkage and site-specific movement calls."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sxp_verify import reference_reader, links
from sxq_audio import b, fixture, depth, move


def bottom():
    from types import SimpleNamespace
    original = b.checks
    seen = []

    def mock(x, h, start, end, fn):
        seen.append((h, start, end))
        return .25, h/2

    try:
        b.checks = SimpleNamespace(range_before=lambda *a: lambda t: 1450., move=mock)
        for site, expected in (("sav", 790.), ("wil", 460.)):
            seen.clear()
            h = depth(dict(station=site+"/test"))
            z = move({"t": b.np.array([1., 2.])}, 240, h)
            assert z["depth"] == expected/2
            assert seen == [(expected, 174, 234), (expected, 114, 174)]
    finally:
        b.checks = original


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    fixture()
    reference_reader()
    links()
    bottom()
    print("Native channel order, boundary, role reversal, ambiguity and both site depths passed")
