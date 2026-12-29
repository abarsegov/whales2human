"""FL30. Fixed change forecasts on the T-4784 rows with current depth."""
import sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from roster import tables, assemble, sample, support, digest


class Panel:
    def __init__(self, rows):
        self.rows = rows
        self.x = np.array([r["x"] for r in rows], dtype=float)
        self.a = np.array([r["a"] for r in rows])
        self.y = np.array([r["y"] for r in rows]) - self.x[:,0]
        files = [r["rec"] + "/" + r["file"] for r in rows]
        names, self.file, self.size = np.unique(files, return_inverse=True, return_counts=True)
        self.w = 1. / (len(names)*self.size[self.file])
        self.block = np.array([r["block"] for r in rows])
        self.rec = np.array([r["rec"] for r in rows])
        self.lag = np.array([r["lag"][1] if r["lag"] else np.nan for r in rows])
        assert np.isclose(self.w.sum(), 1)

    def design(self, full):
        return np.column_stack((self.x, self.a)) if full else self.x


class Regression:
    def __init__(self, train, full):
        self.full = full
        x = train.design(full)
        self.keep = np.ptp(x, axis=0) > 0
        x = x[:, self.keep]
        self.mu = train.w @ x
        self.sd = np.sqrt(train.w @ ((x-self.mu)**2))
        self.root = np.sqrt(train.w)
        self.mat = self.transform(train)*self.root[:,None]
        assert np.linalg.matrix_rank(self.mat) == self.mat.shape[1]

    def transform(self, panel):
        x = panel.design(self.full)[:, self.keep]
        return np.column_stack((np.ones(len(x)), (x-self.mu)/self.sd))

    def fit(self, outcome):
        scale = self.root if outcome.ndim == 1 else self.root[:,None]
        return np.linalg.lstsq(self.mat, scale*outcome, rcond=None)[0]


def predict(train, test):
    own, full = Regression(train, False), Regression(train, True)
    b, c = own.fit(train.y), full.fit(train.y)
    assert full.keep[-1]
    rate = c[-1]/full.sd[-1]
    o, f = own.transform(test) @ b, full.transform(test) @ c
    return o, f, f + rate*(test.lag-test.a), rate


def means(panel, loss, mask=None):
    if mask is None:
        mask = np.ones(len(loss), dtype=bool)
    files = panel.file[mask]
    _, ids, n = np.unique(files, return_inverse=True, return_counts=True)
    return (1./n[ids]) @ loss[mask] / len(n)


def saving(mse):
    return 1-mse[...,1]/mse[...,0]


def block_stats(panel, loss, seed, mask=None, show=False):
    if mask is None:
        mask = np.ones(len(loss), dtype=bool)
    accum = []
    labels = np.unique(panel.block[mask])
    for label in labels:
        part = mask & (panel.block == label)
        n = len(set(panel.file[part]))
        pair = means(panel, loss, part)
        accum.append([n, *(pair*n)])
        if show:
            print("block", label, part.sum(), n, *fmt(np.sqrt(pair)), pct(saving(pair)))
    sums = np.array(accum)
    assert np.isclose(sums[:,0].sum(), len(set(panel.file[mask])))
    rng = np.random.Generator(np.random.PCG64(seed))
    pick = rng.integers(len(labels), size=(20000, len(labels)))
    sim = saving(sums[pick,1:].sum(axis=1))
    lo, hi = np.quantile(sim, [.025,.975], method="linear")
    deleted = saving(sums[:,1:].sum(axis=0) - sums[:,1:])
    print("blocks", len(labels), "S", pct(saving(means(panel, loss, mask))),
          "CI", pct(lo), pct(hi), "delete range", pct(deleted.min()), pct(deleted.max()),
          "min on omitting", labels[deleted.argmin()])
    print("equal block S", pct(saving((sums[:,1:]/sums[:,:1]).mean(axis=0))))
    return lo, deleted.min(), len(labels)


def fmt(v):
    return [f"{a:.6f}" for a in v]


def pct(v):
    return f"{100*v:+.6f}%"


def panels():
    rows, _ = assemble(tables())
    ans = []
    for side in range(2):
        subset = sample(rows,side)
        print("split", side, *support(subset), digest(subset))
        ans.append(Panel(subset))
    return ans


def main():
    train, test = panels()
    o, f, earlier, rate = predict(train, test)
    err = np.stack((test.y, test.y-o, test.y-f), axis=1)
    loss = err**2
    mse = means(test, loss)
    print("slope", f"{rate:+.10f}")
    print("RMSE repeat O F", *fmt(np.sqrt(mse)))
    print("MAE repeat O F", *fmt(means(test, abs(err))))
    s = saving(mse[1:])
    print("MSE O minus F", f"{mse[1]-mse[2]:+.8f}", "S", pct(s))
    print("date block, cases, files, RMSE O F, S")
    lo, evalmin, _ = block_stats(test, loss[:,1:], 4784, show=True)
    for rec in np.unique(test.rec):
        ok = test.rec == rec
        risk = means(test, loss, ok)
        print(rec, ok.sum(), *fmt(np.sqrt(risk)), pct(saving(risk[1:])))
    changes = loss[:,2]-loss[:,1]
    for i in [changes.argmax(), changes.argmin()]:
        r = test.rows[i]
        print("file, minute, B, peers", r["rec"], r["file"], r["m"], r["b"], r["peers"],
              "D, A, y, O, F, F-O squared loss", *fmt([test.x[i,0],test.a[i],r["y"],
                                                        test.x[i,0]+o[i],test.x[i,0]+f[i],changes[i]]))
    sensitivity = []
    for b in np.unique(train.block):
        sub = Panel([r for r in train.rows if r["block"] != b])
        u, v, _, coef = predict(sub, test)
        val = saving(means(test, np.column_stack(((test.y-u)**2, (test.y-v)**2))))
        sensitivity.append(val)
        print("omit train", b, "slope", f"{coef:+.9f}", "S", pct(val))
    lag = np.isfinite(earlier)
    print("lag rows tracks files days blocks", *support([r for r in test.rows if r["lag"]]))
    lagloss = np.column_stack(((test.y-earlier)**2, loss[:,2]))
    compare = means(test, lagloss, lag)
    print("lag RMSE O F earlier", *fmt([np.sqrt(means(test,loss,lag)[1]), *np.sqrt(compare[::-1])]))
    laglo, _, num = block_stats(test, lagloss, 4785, lag)
    passed = (s >= .05 and min(lo, evalmin, rate, min(sensitivity), laglo, saving(compare)) > 0
              and mse[2] < mse[0] and num >= 10)
    print("decision", "lead" if passed else "retire this rule" if s <= 0 else "inconclusive")


if __name__ == "__main__":
    main()
