"""Expected errors on a common product of candidate tracks. See plan.md."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cases import np, roster, groups, counts, gain, index, matched

TERMS = {"O": [0, 1], "OE": [0, 1, 2], "OC": [0, 1, 3], "OEC": [0, 1, 2, 3]}


class Design:
    def __init__(self, cases, unit):
        _, _, self.w = groups(cases, unit)
        _, self.day, _ = groups(cases, "day")
        self.y = np.array([x.y for x in cases])
        # Rows enumerate E x C. No substitution of the mean for a draw.
        self.X = np.array([(x.own, x.change, e, c) for x in cases for e in x.e for c in x.c])
        n = np.array([len(x.e) * len(x.c) for x in cases])
        self.g = np.repeat(np.arange(len(n)), n)
        self.weight = self.w[self.g] / n[self.g]
        np.testing.assert_allclose(np.bincount(self.g, self.weight), self.w)
        # Independent check: conditional first and second moments per case.
        self.mu = np.array([(x.own, x.change, x.e.mean(), x.c.mean()) for x in cases])
        self.var = np.array([(0., 0., x.e.var(), x.c.var()) for x in cases])

    def solve(self, k, y):
        a = np.sqrt(self.weight)
        beta, _, rank, _ = np.linalg.lstsq(self.X[:, k] * a[:, None], y * a, rcond=None)
        assert rank == len(k)
        return beta

    def controls(self):
        for plant in (0., .2):
            y = self.X[:, 0] + plant * self.X[:, 3]
            b = self.solve(TERMS["OEC"], y)
            np.testing.assert_allclose(b, [1., 0., 0., plant], atol=1e-10, rtol=0.)
            np.testing.assert_allclose(self.X @ b, y, atol=1e-8, rtol=0.)
            small = self.solve(TERMS["OE"], y)
            err = np.average((self.X[:, :3] @ small - y)**2, weights=self.weight)
            assert (err < 1e-15) if plant == 0 else (err > 1e-8)

    def fit(self, k):
        beta = self.solve(k, self.y[self.g])
        mean, w = self.mu[:, k], self.w
        gram = (mean.T * w) @ mean + np.diag(w @ self.var[:, k])
        alt = np.linalg.solve(gram, (mean.T * w) @ self.y)
        np.testing.assert_allclose(beta, alt, atol=1e-10, rtol=1e-10)
        return beta

    def loss(self, k, b):
        r = self.y[self.g] - self.X[:, k] @ b
        losses = np.bincount(self.g, self.weight * r**2)
        expected = (self.y - self.mu[:, k] @ b)**2 + self.var[:, k] @ (b**2)
        np.testing.assert_allclose(losses, self.w * expected, atol=1e-8, rtol=1e-10)
        return np.bincount(self.day, losses)


def show(x):
    return " ".join(f"{v:+.5f}" for v in x)


def compare(kind, label, dev, test, unit="rec"):
    assert {c.rec for c in dev}.isdisjoint(c.rec for c in test)
    a, b = Design(dev, unit), Design(test, unit)
    a.controls()
    print(kind, label, "dev/test (targets, recordings, days)", counts(dev), counts(test),
          "product rows", len(a.X), len(b.X))
    loss = {}
    for term, cols in TERMS.items():
        beta = a.fit(cols)
        loss[term] = b.loss(cols, beta)
        print(term, show(beta), "MSE", f"{loss[term].sum()/b.w.sum():.5f}")
    for term, base, full in (("C|OE", "OE", "OEC"), ("E|OC", "OC", "OEC")):
        r = gain(loss[base], loss[full], loss[base])
        print(term, show(r), "pass" if r[0] > 1 and r[1] > 0 and r[3] > 0 else "below rule")


def audit(old, new):
    a, b = index(old), index(new)
    both = a.keys() & b.keys()
    return (len(a.keys() - b.keys()), len(b.keys() - a.keys()), len(both),
            sum(a[k][0] != b[k][0] for k in both), sum(a[k][1] != b[k][1] for k in both))


def main(stress):
    print("Gain %, paired day 95%, leave-one-day range. Decision applies only to C|OE.")
    for kind in ("A", "B"):
        dev, test = (roster(t, kind) for t in ("development", "test"))
        assert counts(dev) == (698, 96, 18) and counts(test) == (1551, 138, 26)
        if not stress:
            compare(kind, "recording", dev, test)
            continue
        compare(kind, "day", dev, test, "day")
        d0, t0 = matched(dev, False), matched(test, False)
        d1, t1 = matched(dev, True), matched(test, True)
        assert index(d0) == index(d1) and index(t0) == index(t1)
        compare(kind, "matched-whole", d0, t0)
        compare(kind, "matched-past", d1, t1)
        dp, tp = (roster(t, kind, True) for t in ("development", "test"))
        print("Prefix (lost, new, common, changed C, changed E)", audit(dev, dp), audit(test, tp))
        compare(kind, "prefix", dp, tp)
    print("Full rank, product weights, moment checks and planted coefficients verified.")


if __name__ == "__main__":
    main(False)
