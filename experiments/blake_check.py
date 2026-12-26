"""Independent replay of the planned Blake primary comparison: python blake_check.py ways.csv."""
import csv
import datetime as dt
import sys
from collections import defaultdict

import numpy as np
from encounter_check import widen, draws, interval

SEASON = {"ble501": 0, "ble508": 0, "ble384": 1, "ble705": 2}


def main(path):
    records = defaultdict(dict)
    with open(path, newline="", encoding="utf-8") as f:
        for x in csv.DictReader(f):
            key = (x["deployment"], x["day"], float(x["hour"]))
            cov = np.array([[float(x["var_east"]), float(x["cov"])],
                            [float(x["cov"]), float(x["var_north"])]])
            records[key][int(x["whale"])] = (
                np.array([float(x["east"]), float(x["north"])]), cov,
                set(map(int, x["apart"].split())))
    keys = sorted(records, key=lambda r: r[2])
    n = len(keys)
    season = np.array([SEASON[k[0]] for k in keys])
    encounter, previous, eid = [], None, -1
    for _, day, _ in keys:
        date = dt.datetime.strptime(day, "%Y%m%d").date()
        if previous is None or (date - previous).days > 2:
            eid += 1
        encounter.append(eid)
        previous = date
    encounter = np.array(encounter)
    m = eid + 1
    group = np.empty((n, 2))
    weight = np.empty(n)
    company_w, company_s = np.zeros(m), np.zeros(m)
    company_by_season_w, company_by_season_s = np.zeros((3, m)), np.zeros((3, m))
    pair_count = 0
    for k, key in enumerate(keys):
        whales = records[key]
        precision, rhs = np.zeros((2, 2)), np.zeros(2)
        for velocity, covariance, _ in whales.values():
            p = np.linalg.solve(covariance + 0.4 * np.eye(2), np.eye(2))
            precision += p
            rhs += p @ velocity
        group[k] = np.linalg.solve(precision, rhs)
        weight[k] = 1 / (np.trace(np.linalg.solve(precision, np.eye(2))) / 2 + 0.25)
        pairs = [(i, j) for i in whales for j in whales if j < i and j in whales[i][2]]
        pair_count += len(pairs)
        for i, j in pairs:
            vi, ci, _ = whales[i]
            vj, cj, _ = whales[j]
            w = 1 / ((np.trace(ci) / 2 + 0.65) * (np.trace(cj) / 2 + 0.65) * np.sqrt(len(pairs)))
            s = w * (vi @ vj) / 2
            company_w[encounter[k]] += w
            company_s[encounter[k]] += s
            company_by_season_w[season[k], encounter[k]] += w
            company_by_season_s[season[k], encounter[k]] += s
    i, j = np.triu_indices(n, 1)
    cross = season[i] != season[j]
    hours = np.array([k[2] for k in keys])
    delta = np.abs((hours[i] - hours[j] + 12) % 24 - 12)
    use = cross & (delta <= 1)
    seconds = np.rint(hours * 3600).astype(np.int64)
    second_delta = np.abs((seconds[i] - seconds[j] + 43200) % 86400 - 43200)
    rounded = cross & (second_delta <= 3600)
    changed = np.flatnonzero(use != rounded)
    print(f"Boundary check (rounded seconds versus original hours): {len(changed)} changed pairs")
    for q in changed[:10]:
        print(f"  {keys[i[q]]} / {keys[j[q]]}: {delta[q] * 3600:.4f}s -> {second_delta[q]}s")
    i, j = i[use], j[use]
    pw = weight[i] * weight[j]
    ps = pw * np.einsum('ij,ij->i', group[i], group[j]) / 2
    # Store both orientations; this also handles a within-encounter diagonal correctly.
    index = np.r_[encounter[i] * m + encounter[j], encounter[j] * m + encounter[i]]
    a = np.bincount(index, weights=np.r_[pw, pw], minlength=m*m).reshape(m, m)
    s = np.bincount(index, weights=np.r_[ps, ps], minlength=m*m).reshape(m, m)
    active = (company_w + a.sum(axis=0)) > 0
    k = draws(active)
    cw, cs = company_w.sum(), company_s.sum()
    sw, ss = a.sum(), s.sum()
    if not cw or not sw:
        raise ValueError("Primary comparison has no company or cross-season pair weight")
    c, t = cs / cw, ss / sw
    cb = (k @ company_s) / np.maximum(k @ company_w, 1e-9)
    tb = np.einsum('bi,ij,bj->b', k, s, k) / np.maximum(np.einsum('bi,ij,bj->b', k, a, k), 1e-9)
    fc = widen(company_w[company_w > 0])
    margins = a.sum(axis=0)
    ft = widen(margins[margins > 0])
    print(f"Recordings {n}; whale rows {sum(map(len, records.values()))}; encounters {m}; company pairs {pair_count}; cross-season same-hour recording pairs {len(i)}")
    print(f"Active encounters: company {np.count_nonzero(company_w)}, strangers {np.count_nonzero(margins)}, union {np.count_nonzero(active)}; widening {fc:.3f}, {ft:.3f}")
    for name, point, samples, factor in (
        ("Company", c, cb, fc), ("Strangers", t, tb, ft),
        ("Company minus strangers", c-t, cb-tb, max(fc, ft)),
        ("Company/2 minus strangers", c/2-t, cb/2-tb, max(fc, ft))):
        point, lo, hi = interval(point, samples, factor)
        print(f"{name}: {point:+.4f} [{lo:+.4f}, {hi:+.4f}] widened")
    heavy = int(np.argmax(company_w))
    denom = cw - company_w[heavy]
    print(f"Company excluding heaviest encounter {heavy} ({company_w[heavy]/cw:.1%} of weight): " +
          (f"{(cs-company_s[heavy])/denom:+.4f}" if denom else "undefined"))
    for excluded in range(3):
        keep = (season[i] != excluded) & (season[j] != excluded)
        w = cw - company_by_season_w[excluded].sum()
        v = cs - company_by_season_s[excluded].sum()
        c_out = v / w if w else float('nan')
        t_out = ps[keep].sum() / pw[keep].sum() if np.any(keep) else float('nan')
        print(f"Exclude season {excluded}: recordings {(season != excluded).sum()}, stranger pairs {keep.sum()}, company {c_out:+.4f}, strangers {t_out:+.4f}, difference {c_out-t_out:+.4f}")


if __name__ == '__main__':
    main(sys.argv[1])
