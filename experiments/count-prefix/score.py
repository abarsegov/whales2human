"""FL241. Session centering versus forecasting each target as it arrives."""
import ast
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from datetime import datetime
from fractions import Fraction as Q
from hashlib import sha1, sha256
from io import StringIO
from itertools import combinations, pairwise
from math import isfinite
from pathlib import Path
from statistics import mean
import subprocess
import sys

PIN = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
PAIR = "e53c56648399f475e24362a5442157bb6596e90f"
PKEY = "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"
SENSOR = "0a6fc0e2dd61b680d58764960fd4912506855804"


def blob(oid):
    b = subprocess.check_output(["git", "cat-file", "blob", oid])
    assert sha1(b"blob %d\0" % len(b)+b).hexdigest() == oid
    return b


def table(data, key):
    assert sha256(data).hexdigest() == key
    return list(csv.DictReader(StringIO(data.decode("utf-8-sig"), newline="")))


def limits():
    node, = [x for x in ast.parse(blob(SENSOR)).body if isinstance(x, ast.Assign)
             and any(isinstance(t, ast.Name) and t.id == "END" for t in x.targets)]
    return {"sw"+k[5:]: v for k, v in ast.literal_eval(node.value).items()}


@dataclass(frozen=True)
class Mark:
    idx: int
    day: str
    tag: str
    bout: str
    wearer: bool
    n: int
    t: float
    end: float


@dataclass(frozen=True)
class Case:
    p: Mark
    a: Mark
    t: Mark

    @property
    def xyz(self):
        return self.p.n, self.a.n-self.p.n, self.t.n-self.p.n

    @property
    def session(self):
        return self.t.day, self.t.tag


def inputs(path):
    raw = dict(enumerate(table(Path(path).read_bytes(), PIN), 2))
    links = table(blob(PAIR), PKEY)
    assert len(raw) == 3933
    stop = limits()
    blocked = set()

    def key(r):
        return r["Tag"], round(float(r["TsTo"]), 6), int(r["nClicks"]), r["codaNUM2018"].strip()

    for r in links:
        if r["table"] != "S19A":
            continue
        i, j = int(r["line"]), int(r["other_line"])
        if raw[i]["Focal"] == raw[j]["Focal"] == "1.0":
            drop = int(r["click_twice"] or 0) or max(i, j)
            assert drop in (i, j)
            blocked.add(key(raw[drop]))
    seen = defaultdict(list)
    for i, r in raw.items():
        if r["Focal"] not in ("0.0", "1.0") or not r["Bout"].strip():
            continue
        w = r["Focal"] == "1.0"
        if w and key(r) in blocked:
            continue
        t, d, n = float(r["TsTo"]), float(r["Duration"]), int(r["nClicks"])
        date = r["Date"].replace("מרץ", "03").replace("מאי", "05")
        day = datetime.strptime(date, "%d-%m-%Y").date().isoformat()
        tag = r["Tag"]
        if not (0 <= t < stop.get(tag, float("inf")) and 0 < d and isfinite(d) and n >= 2):
            continue
        seen[day, tag].append(Mark(i, day, tag, r["Bout"].strip(), w, n, t, t+d))
    assert len({d for d, tag in seen}) == 14
    for rows in seen.values():
        last = {}
        for r in sorted(rows, key=lambda a: (a.t, a.idx)):
            if r.t-last.get((r.wearer, r.n), -1) > .002:
                last[r.wearer, r.n] = r.t
                yield r


def roster(path):
    groups, sessions = defaultdict(list), defaultdict(list)
    for r in inputs(path):
        groups[r.day, r.tag, r.bout].append(r)
    for rows in groups.values():
        own = [r for r in rows if r.wearer]
        for p, t in pairwise(own):
            if not 0 < t.t-p.end <= 20:
                continue
            avail = [a for a in rows if not a.wearer and a.t > p.end and a.end < t.t]
            if avail:
                a = max(avail, key=lambda r: (r.end, r.t, r.idx))
                assert p.end < a.t < a.end < t.t
                row = Case(p, a, t)
                sessions[row.session].append(row)
    return {k: sorted(v, key=lambda c: (c.t.t, c.t.idx)) for k, v in sorted(sessions.items())}


def fit(groups):
    # Pairwise integer cross products, divided by the group size.
    eq = [(0, 0), (0, 1), (1, 1), (0, 2), (1, 2)]
    moments, floating = [], []
    for v in groups:
        if len(v) < 2:
            continue
        pts = [c.xyz for c in v]
        delta = [tuple(x-y for x, y in zip(p, q)) for p, q in combinations(pts, 2)]
        moments.append([Q(sum(d[i]*d[j] for d in delta), len(v)) for i, j in eq])
        avg = [float(mean(s)) for s in zip(*pts)]
        floating.append([sum((a[i]-avg[i])*(a[j]-avg[j]) for a in pts) for i, j in eq])

    def regress(xx, xh, hh, xy, hy):
        det = xx*hh-xh*xh
        assert det > 0 and xx > 0
        return ((xy/xx, 0), ((xy*hh-hy*xh)/det, (hy*xx-xy*xh)/det))

    out = regress(*map(sum, zip(*moments)))
    check = regress(*map(sum, zip(*floating)))
    assert all(abs(i-j) < 1e-10 for a, b in zip(out, check) for i, j in zip(a, b))
    return out


def residual(c, coef):
    x, h, y = c.xyz
    return y-coef[0]*x-coef[1]*h


def operational(row, coeff, cold, intercept):
    # Intercept uses only completed earlier rows on this session.
    return next_prediction(row.p.n, row.a.n, coeff,
                           mean(intercept) if intercept else cold)


def next_prediction(p, a, b, intercept):
    return b[0]*p + b[1]*(a-p) + intercept


def forecast(group, coeff, cold, outcomes):
    given, out = [], []
    for c, y in zip(group, outcomes, strict=True):
        hist = [v for z, v in given if z < c.t.t]
        pred = operational(c, coeff, cold, hist)
        out.append((pred, len(hist)))
        x, h, _ = c.xyz
        given.append((c.t.end, y-coeff[0]*x-coeff[1]*h))
    return out


def evaluate(group, coeff, cold):
    err = [residual(c, coeff) for c in group]
    centered = [v-mean(err) for v in err]
    weighted = [Q(0)] + [Q(i, i+1)*(v-mean(err[:i]))**2
                         for i, v in enumerate(err) if i]
    assert sum(weighted) == sum(u*u for u in centered)
    y = [r.xyz[2] for r in group]
    pred = forecast(group, coeff, cold, y)
    for i in range(len(y)):
        changed = y[:i]+[z+23 for z in y[i:]]
        assert forecast(group, coeff, cold, changed)[:i+1] == pred[:i+1]
    for i, (x, k) in enumerate(pred):
        if k == i:
            assert Q(i, i+1)*(y[i]-x)**2 == weighted[i]
    return [(u, w, z-f, k) for (f, k), u, w, z in zip(pred, centered, weighted, y)]


def score(sessions, *, verbose=True):
    dates = sorted({d for d, _ in sessions})
    panels = defaultdict(lambda: defaultdict(list))
    lagged = 0
    for d in dates:
        train = [v for (a, _), v in sessions.items() if a != d]
        own, both = fit(train)
        intercepts = [mean(residual(c, b) for g in train for c in g) for b in (own, both)]
        for (day, _), g in sessions.items():
            if day != d:
                continue
            u, v = [evaluate(g, b, r) for b, r in zip((own, both), intercepts)]
            for j, ((a, wa, e, k), (b, wb, f, m)) in enumerate(zip(u, v)):
                assert k == m
                lagged += (k < j)
                operational_loss = e*e, f*f, abs(e), abs(f)
                panels["all"][d].append(operational_loss)
                panels["later" if k else "cold"][d].append(operational_loss)
                if len(g) > 1:
                    panels["parent"][d].append((a*a, b*b, abs(a), abs(b)))
                    panels["weighted"][d].append((wa, wb, Q(0), Q(0)))
                    panels["same"][d].append(operational_loss)
    if verbose:
        print("sessions singletons earlier_targets_incomplete", len(sessions),
              sum(len(g) == 1 for g in sessions.values()), lagged)
    assert all(sum(r[0] for r in v) == sum(r[0] for r in panels["weighted"][d]) and
               sum(r[1] for r in v) == sum(r[1] for r in panels["weighted"][d])
               for d, v in panels["parent"].items())
    return panels


def summarize(values):
    bydate = {d: list(map(mean, zip(*v))) for d, v in values.items()}
    g = [a-b for a, b, _, _ in bydate.values()]
    drop = [(sum(g)-u)/(len(g)-1) for u in g] if len(g) > 1 else g
    a, b, u, v = map(mean, zip(*bydate.values()))
    return (sum(map(len, values.values())), len(g), sum(w > 0 for w in g),
            a, b, a-b, (a-b)/a if a else 0, u-v, min(drop), max(drop))


def fmt(row):
    return " ".join("%.8f" % float(z) for z in row)


def contributions(panels):
    gains = []
    for name in ("cold", "later"):
        gains.append(mean(sum((a-b for a, b, *_ in panels[name].get(day, [])), Q(0))/len(allrows)
                          for day, allrows in panels["all"].items()))
    assert sum(gains) == summarize(panels["all"])[5]
    print("cold later contributions to full gain", fmt(gains))


def main(path):
    sessions = roster(path)
    beta = fit(sessions.values())[1][1]
    print("full partner coefficient", fmt([beta]))
    panels = score(sessions)
    ref = summarize(panels["parent"])
    print("panel returns dates wins ownMSE bothMSE gain fraction MAE_gain omit_min omit_max")
    print("parent", *ref[:3], fmt(ref[3:]))
    assert ref[:2] == (244, 13) and abs(beta-.065940) < .00000051
    assert abs(ref[5]+.010606) < .00000051
    print("weighted exact centered SSE on each date")
    for name in ("same", "all", "cold", "later"):
        v = summarize(panels[name])
        print(name, *v[:3], fmt(v[3:]))
    contributions(panels)
    for d, vals in panels["all"].items():
        print("date", d, len(vals), fmt(summarize({d: vals})[3:6]))


if __name__ == "__main__":
    main(sys.argv[1])
