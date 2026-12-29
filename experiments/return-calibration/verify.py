"""Cross-check the exact optima against a second derivation and row scores."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from model import F, clip, compare, data, fits
from bounds import contrasts, designs, envelope, extrema
from width import check


def admissible(low, high, family):
    assert 0 <= low <= high <= 1
    if family == "fixed":
        p = high - F(1, 10) if low == 0 else low + F(1, 10)
        assert 0 <= p <= 1 and clip(p) == (low, high)


def verify(path):
    train, test = data(path)
    fitted = [{c: clip(x) for c, x in p.items()} for _, _, p in fits(train)]
    ncells = nwitness = nfits = 0
    for family in ("fixed", "free"):
        for e, l in ((-1, -1), (1, -1), (0, 0), (2, -7), (-13, 3)):
            limits = tuple(x for x, _ in extrema(F(e), F(l), family))
            assert limits == check(e, l, family)
            if (e, l) == (-1, -1):
                assert limits[0] < 0 and limits[1] <= 0
            if (e, l) == (1, -1):
                assert limits[0] < 0 < limits[1]
    print("Synthetic contrasts passed, including dominance and reversal.")
    for label, design, pairs in designs(test):
        swapped = [(r._replace(tempo=r.progress, progress=r.tempo), w) for r, w in pairs]
        for family in ("fixed", "free"):
            effects = contrasts(pairs)
            for e, l in effects.values():
                assert tuple(x for x, _ in extrema(e, l, family)) == check(e, l, family)
                ncells += 1
            limits = list(envelope(effects, family))
            opposite = list(envelope(contrasts(swapped), family))
            assert [v for v, _ in limits] == [-v for v, _ in opposite[::-1]]
            for score, rule in limits:
                for lo, hi in rule.values():
                    admissible(lo, hi, family)
                assert compare(pairs, rule) == score
                assert compare(swapped, rule) == -score
                nwitness += 1
            for rule in fitted:
                assert limits[0][0] <= compare(pairs, rule) <= limits[1][0]
                nfits += 1
            if label == "opposite" and design == "date":
                print(family, "maximum", limits[1][0], "low,high by cell",
                      *(f"{c}={l},{h}" for c, (l, h) in limits[1][1].items()))
    assert (ncells, nwitness, nfits) == (144, 72, 108)
    print(ncells, "cell bounds match the width derivation")
    print(nwitness, "admissible endpoints match direct and reversed scores")
    print(nfits, "fitted scores inside their bounds")


if __name__ == "__main__":
    verify(sys.argv[1])
