"""Verify both published one-source models, without fitting the extension."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cases import np, roster, groups, counts, gain, index

expected = {
    "A": ([.493, .275], [[19.5, 4.3, 34.8], [12.5, 5.4, 19.1], [7., -2.5, 16.8]]),
    "B": ([.447, .249], [[15.5, 1.6, 28.6], [11., 4.1, 18.0], [4.4, -4.7, 13.0]])
}


def one_source(cases, other, field):
    w = groups(cases, "rec")[2]
    x = [getattr(c, field) for c in cases]
    coef = (sum(u * v.mean() * c.y for u, v, c in zip(w, x, cases))
            / sum(u * (v**2).mean() for u, v in zip(w, x)))
    return coef, [np.mean((c.y - coef * getattr(c, field))**2) for c in other]


if __name__ == "__main__":
    for kind, (beta, values) in expected.items():
        dev, test = (roster(t, kind) for t in ("development", "test"))
        print(kind, "development, test (targets, recordings, days)", counts(dev), counts(test))
        assert counts(dev) == (698, 96, 18) and counts(test) == (1551, 138, 26)
        assert set(index(dev)).isdisjoint(index(test))
        if kind == "A":
            keys = index(dev), index(test)
        assert keys == (index(dev), index(test))
        assert all(c.day.startswith("ble") for c in test)
        _, days, _ = groups(test, "day")
        w = groups(test, "rec")[2]
        a, c = one_source(dev, test, "c")
        b, e = one_source(dev, test, "e")
        print("coefficients C E", f"{a:.6f} {b:.6f}")
        np.testing.assert_equal(np.round([a, b], 3), beta)
        z, lc, le = (np.bincount(days, w * v) for v in ([x.y**2 for x in test], c, e))
        got = [gain(z, lc, z), gain(z, le, z), gain(le, lc, z)]
        np.testing.assert_equal(np.round(got, 1)[:, :3], values)
        for k, res in zip(("C", "E", "C minus E"), got):
            print(k, "gain, 95%, leave-day extremes", " ".join(f"{x:+.4f}" for x in res))
    print("Published counts, coefficients, gains and day intervals match.")
