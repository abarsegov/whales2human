"""ECS-02. Score the additional second-click information on held groups and May."""
import sys

import numpy as np

from early_second import CUT, DATES, GROUPS, panel
from rmx_forecast import forecast, weights


def cue(cases, limit=CUT, clean=False):
    x = []
    for t in cases:
        heard = 0 < t.gap <= limit and not (clean and t.shared)
        x.append((int(heard), float(t.gap if heard else limit)))
    return np.array(x)


class Design:
    def __init__(self, cases, y=None):
        self.tags = np.array([r.tag for r in cases])
        self.groups = np.array([r.group for r in cases])
        self.context = np.array([r.x for r in cases])
        self.y = np.array([r.y for r in cases], dtype=float) if y is None else y
        self.dev = np.isin(self.groups, list(GROUPS))
        self.pool = weights(self.tags[self.dev])
        self.folds = []
        self.constant = np.full(len(cases), np.nan)
        self.parts = {}
        for name in DATES:
            idx = self.groups == name
            if not idx.any():
                continue
            self.parts[name] = (idx, weights(self.tags[idx]) if name in GROUPS else np.ones(idx.sum())/idx.sum())
        for name in (*GROUPS, "May"):
            test = ~self.dev if name == "May" else self.groups == name
            train = self.dev & ~test
            if not test.any():
                continue
            assert set(self.groups[train]) == set(GROUPS)-{name}
            assert not set(self.tags[train]) & set(self.tags[test])
            w = weights(self.tags[train])
            p = w @ self.y[train]
            self.folds.append((train, test, w, p))
            self.constant[test] = p
        assert np.isfinite(self.constant).all()
        self.base = self.predict(None, verify=True)
        self.loss = (self.y-self.base)**2

    def predict(self, add, verify=False):
        x = self.context if add is None else np.column_stack((self.context, add))
        y = self.y
        pred = np.full(len(y), np.nan)
        for train, test, w, p in self.folds:
            X = x[train]
            mu = w @ X
            scale = np.maximum(.1, np.sqrt(w @ ((X-mu)**2)))
            z = (X-mu)/scale
            a = (x[test]-mu)/scale
            k = x.shape[1]
            coef = np.linalg.solve((z.T*w) @ z+.02*np.eye(k), z.T @ (w*(y[train]-p)))
            raw = p+a @ coef
            if verify:
                lhs = np.vstack((np.sqrt(w)[:, None]*np.column_stack((np.ones(len(w)), z)),
                                 np.sqrt(.02)*np.eye(k+1)[1:]))
                rhs = np.r_[np.sqrt(w)*y[train], np.zeros(k)]
                alt = np.linalg.lstsq(lhs, rhs, rcond=None)[0]
                assert np.max(abs(raw-(alt[0]+a @ alt[1:]))) < 1e-9
            pred[test] = raw.clip(0, 1)
        assert np.isfinite(pred).all()
        if verify:
            mask = self.dev
            alt, mean = forecast(x[mask], y[mask], self.tags[mask], self.groups[mask], True)
            assert np.max(abs(pred[mask]-alt)) < 1e-9
            assert np.max(abs(self.constant[mask]-mean)) < 1e-9
        return pred

    def summarize(self, columns):
        return {key: w @ columns[use] for key, (use, w) in
                {"S19A": (self.dev, self.pool), **self.parts}.items()}

    def gains(self, add, verify=False):
        return self.summarize(self.loss-(self.y-self.predict(add, verify))**2)


def report(path, root):
    cases, _ = panel(path, root)
    d = Design(cases)
    x = cue(cases)
    full = d.predict(x, True)
    bit = d.predict(x[:, :1], True)
    losses = np.column_stack(((d.constant-d.y)**2, d.loss, (bit-d.y)**2, (full-d.y)**2))
    stats = d.summarize(losses)
    print("group weighted_rate mean_loss context_loss bit_loss full_loss bit_gain full_gain")
    rates = d.summarize(d.y)
    for name, (m, b, c, f) in stats.items():
        print(name, *("%.9f" % z for z in (rates[name], m, b, c, f, b-c, b-f)))
    print("S19A gain threshold, four signs, beats mean",
          stats["S19A"][1]-stats["S19A"][3] >= .005,
          all(stats[g][1] > stats[g][3] for g in GROUPS),
          stats["S19A"][0] > stats["S19A"][3])
    for day in ("May20", "May23"):
        m, b, c, f = stats[day]
        print(day, "gain threshold, beats mean", b-f >= .005, m > f)
    print("PASS disjoint groups, fixed S19A to May fit, two ridge solvers and RMX replay")


if __name__ == "__main__":
    report(*sys.argv[1:])
