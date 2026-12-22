"""Factorial sensitivity for #1081. See listener-errors-plan.md."""
from collections import Counter
from fractions import Fraction
from hashlib import file_digest
from importlib.util import module_from_spec, spec_from_file_location
from itertools import permutations
from math import exp
from pathlib import Path
from statistics import median
import sys

import numpy as np
from scipy.optimize import root

SHA = "c502c7497a4c6455e106e7e53efa202fe67c46eaf1ba3b7e0fa54fedd0797ba2"
LABELS = "FCM"
EXPECTED = {
    "cluster": ((205, 34, 44), (541, .774966, 2.022480), (645, .733026, 1.432851)),
    "tag": ((447, 92, 123), (696, .920905, 1.949795), (842, .860981, 1.805803)),
}


def load(file):
    with file.open("rb") as f:
        if file_digest(f, "sha256").hexdigest() != SHA:
            raise ValueError("Expected listener_rule.py at b284c865")
    spec = spec_from_file_location("listener_rule", file)
    src = module_from_spec(spec)
    spec.loader.exec_module(src)
    return src


def context(lr, oc, rs, codas, days, cluster):
    for tag, cs in sorted(codas.items()):
        if not cluster:
            known = [c["ipi"] for c in cs if c["wearer"] and c["reliable"]]
            if len(known) >= lr.RULE[1]:
                yield tag, days[tag], cs, median(known)
            continue
        by_id = {c["row"]["line"]: c for c in cs}
        for k, (_, _, rows) in enumerate(oc.clusters([c["row"] for c in cs])):
            unit = [by_id[r["line"]] for r in rows]
            for centre, _ in rs.listeners(unit, lr.RULE):
                name = f"{tag}/{k} {float(centre):.4f}"
                orig = lr.stratum(name, days[tag], unit, lr.by_interval(rs, centre))
                if lr.share(orig) >= Fraction(1, 2):
                    yield name, days[tag], unit, centre


def assignments(lr, rs, units, mask):
    counts = Counter()
    listeners = []
    for name, day, cs, centre in units:
        anchor, blind = lr.by_label(rs, centre), lr.by_interval(rs, centre)

        def role(c):
            a, b = anchor(c), blind(c)
            if a == b:
                return a
            j = {("unknown", "own"): 0, ("own", "cue"): 1, ("own", "unknown"): 2}[a, b]
            assert c["wearer"] == (j != 0)
            counts[j] += 1
            return b if mask & (1 << j) else a

        listeners.append(lr.stratum(name, day, cs, role))
    return listeners, tuple(counts[k] for k in range(3))


def solve(events, joining):
    # Subtract each event vector from all alternatives. Solve the score
    # equations of sum log(sum exp((x-x_event) b)) + ||b||^2/2.
    design, weights, index = [], [], []
    for j, (_, rows, obs) in enumerate(events):
        if not joining:
            obs = rows[obs]
            rows = Counter(rows)
        for x, n in rows.items():
            design.append([v-y for v, y in zip(x, obs, strict=True)])
            weights.append(n)
            index.append(j)
    x = np.asarray(design, dtype=float)
    ix = np.asarray(index)
    lw = np.log(weights)
    start = np.r_[0, 1+np.where(np.diff(ix))[0]]

    def gradient(b):
        z = x @ b + lw
        w = np.exp(z - np.maximum.reduceat(z, start)[ix])
        return b + x.T @ (w / np.bincount(ix, w)[ix])

    fit = root(gradient, np.zeros(x.shape[1]), tol=1e-10)
    assert np.max(abs(gradient(fit.x))) < 1e-7
    return fit.x


def decompose(values):
    # Last axis is timing (end, onset). Entries in each order telescope.
    paths = []
    for order in permutations(range(3)):
        delta = np.zeros((3, 2))
        m = 0
        for j in order:
            prev, m = m, m | (1 << j)
            delta[j] = values[prev] - values[m]
        np.testing.assert_allclose(delta.sum(0), values[0]-values[7], atol=1e-12)
        paths.append(delta)
    return np.array(paths)


def report(name, days, fits):
    paths = decompose(fits[0])
    ad = paths.mean(0)
    loo = np.stack([decompose(f).mean(0) for f in fits[1:]])
    se = np.sqrt((len(days)-1)*np.mean((loo-loo.mean(0))**2, axis=0))
    for k, kind in enumerate(("end", "onset")):
        print("total", name, kind, fits[0, 0, k]-fits[0, 7, k], "dates", len(days))
        for j, label in enumerate(LABELS):
            vals = loo[:, j, k]
            wins = (vals > 0) & (vals > np.delete(loo[:, :, k], j, axis=1).max(1))
            main = ad[j, k] > max(0, np.delete(ad[:, k], j).max())
            print("part", name, kind, label, *[f"{x:.7f}" for x in (
                ad[j, k], paths[:, j, k].min(), paths[:, j, k].max(),
                se[j, k], vals.min(), vals.max())], int(wins.sum()), bool(main and wins.all()))
            if name == "cluster" and j == 1-k:
                print("exceptions", kind, [str(d) for d, ok in zip(days, wins) if not ok])


def main(file, modules, data):
    lr = load(file)
    oc, wj, rs = lr.modules(modules)
    assert oc.LAM == wj.LAM == 1
    rows, codas = lr.load(data, oc, rs)
    passed, flag, flag_j = lr.anchors(oc, wj, data, rows)
    if not passed:
        raise RuntimeError("Parent gate failed")
    dates = oc.tag_dates(rows)
    anchors = lr.strata(oc, rs, codas, dates)
    for name, labels in [("cluster", ("B on D's clusters", "D-wearer")), ("tag", ("B", "C"))]:
        units = list(context(lr, oc, rs, codas, dates, name == "cluster"))
        assert len(units) == (52 if name == "cluster" else 19)
        assert len({u[0] for u in units}) == len(units)
        days = sorted({u[1] for u in units})
        fits = np.empty((len(days)+1, 8, 2))
        designs = {}
        for mask in (0, 7, 1, 2, 4, 3, 5, 6):
            listeners, counts = assignments(lr, rs, units, mask)
            assert counts == EXPECTED[name][0]
            if mask in (0, 7):
                assert listeners == anchors[labels[int(mask == 7)]]
            p = lr.prepared(oc, wj, listeners, flag, flag_j)
            d, j = p["D"], p["J"]
            a, b = oc.fit_w(oc.compress(d)), wj.fit(j, wj.FULL)
            for k, (events, ref) in enumerate(((d, a), (j, b))):
                beta = solve(events, k == 1)
                np.testing.assert_allclose(beta, ref, atol=1e-7, rtol=0)
                fits[0, mask, k] = beta[0]
            if mask in (0, 7):
                n, end, onset = EXPECTED[name][1+int(mask == 7)]
                assert len(d) == len(j) == n
                np.testing.assert_allclose(np.exp(fits[0, mask]), [end, onset], atol=5.1e-7, rtol=0)
            print("row", name, mask, len(d), len(j), f"{exp(a[0]):.7f}", f"{exp(b[0]):.7f}")
            designs[mask] = d, j
        for i, day in enumerate(days, 1):
            for mask, pair in designs.items():
                for k, events in enumerate(pair):
                    fits[i, mask, k] = solve([r for r in events if r[0] != day], k == 1)[0]
        report(name, days, fits)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
