"""MS-01. An outside switch and the count on the next listed wearer coda."""
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from hashlib import sha256
from math import isclose
from pathlib import Path
from statistics import mean
import sys

T = 1_000_000
DAYS = ("sw140", "sw143")


@dataclass(frozen=True)
class Coda:
    i: int
    b: bool
    clicks: tuple
    size: object
    disputed: bool = False

    @property
    def n(self):
        return len(self.clicks)

    @property
    def s(self):
        return self.clicks[0]

    @property
    def e(self):
        return self.clicks[-1]

    @property
    def gaps(self):
        return tuple(y-x for x, y in zip(self.clicks, self.clicks[1:]))

    @property
    def valid(self):
        return (not self.disputed and 2 <= self.n <= 41 and self.n == self.size
                and all(15000 <= g <= 600000 for g in self.gaps))


def match(x, y):
    return x.n == y.n and all(abs(g-h) <= 2000 for g, h in zip(x.gaps, y.gaps))


def conflict(x, rows):
    return any(y.i != x.i and ((abs(y.s - x.s) <= 2*T and match(x, y))
               or any(abs(a-b) <= 2000 for a in x.clicks for b in y.clicks)) for y in rows)


def read(folder, manifests):
    import xlrd
    def entries(file):
        for ln in (manifests/file).read_text().splitlines():
            if ln.strip() and not ln.startswith("#"):
                h, name = ln.split(None, 1)
                yield h, Path(name.strip())

    launch = {p.stem: h for h, p in entries("inputs.sha256")
              if p.parent.name == "S04" and p.suffix == ".xls"}
    others = {p.stem: h for h, p in entries("sensor-shape.sha256")
              if p.stem in {f"sw140b_Coda_{v}" for v in (19, 21, 26)} and p.suffix == ".xls"}
    assert len(launch) == 27 and len(others) == 3 and not set(launch) & set(others)
    streams, wearers = {}, defaultdict(list)
    stats = Counter()
    for name, h in sorted({**launch, **others}.items()):
        raw = (folder/(name+".xls")).read_bytes()
        assert sha256(raw).hexdigest() == h
        sheet = xlrd.open_workbook(file_contents=raw).sheet_by_index(0)
        assert sheet.cell_value(0, 1).strip() == "Focal"
        rows = []
        labels, placed = True, True
        for ix in range(1, sheet.nrows):
            a = sheet.row_values(ix)
            labels &= a[1] in (0, 1)
            times = tuple(round(float(v)*T) for v in a[4:] if v != "")
            if not times:
                placed = False
                continue
            c = Coda(ix+1, a[1] == 1, times, a[0])
            if c.b:
                wearers[name[:6]].append(c)
            rows.append(c)
        if name in launch:
            if not labels:
                stats["roles"] += 1
            elif not placed:
                stats["unplaced"] += 1
            else:
                streams[name] = sorted(rows, key=lambda c: (c.s, c.i))
    for name, rows in streams.items():
        other = [x for unit, group in wearers.items()
                 if name[:5] == unit[:5] and name[:6] != unit for x in group]
        for i, r in enumerate(rows):
            if r.b and any(match(r, x) for x in other):
                rows[i] = replace(r, disputed=True)
                stats["disputed"] += 1
    print("27 launch, 3 screen only. Missing roles, unplaced, retained sheets, flagged wearers",
          stats["roles"], stats["unplaced"], len(streams), stats["disputed"])
    return streams


def history(rows, v):
    j = rows.index(v)
    if v.b or not j or not rows[j-1].b:
        return None
    u = rows[j-1]
    q = next((r for r in reversed(rows[:j-1]) if r.b and r.s < u.s), None)
    w = next((r for r in reversed(rows[:j-1]) if not r.b and r.s < u.s), None)
    if q is not None and w is not None:
        return q, w, u, v


def primary(p):
    q, w, u, v = p
    return {w.n, v.n}.isdisjoint([q.n, u.n])


def forecast(p, rows):
    q, w, u, v = p
    if not all(c.valid for c in p):
        return "invalid", ()
    if not (u.e < v.s <= u.s+10*T and q.e < u.s <= q.s+15*T and w.e < v.s <= w.s+15*T):
        return "timing", ()
    seen = [r for r in rows if r.s < v.e+600000]
    if any(r != v and r.e >= v.s for r in seen):
        return "overlap", ()
    if any(conflict(c, seen) for c in p):
        return "conflict", ()
    f = Counter(c.n for c in seen if c.valid and c.e < v.s)
    h = {n: 0.5*(f[n]/sum(f.values()) + (2*(n == u.n)+(n == q.n))/3)
         for n in set(f) | {v.n}}
    def update(a):
        return {n: .9*b+.1*(a*(n == w.n)+(1-a)*(n == v.n)) for n, b in h.items()}
    models = h, update(1), update(0), update(.5)
    assert all(isclose(sum(m.values()), 1.) for m in models)
    return "issued", models


def losses(models, n):
    return tuple(1-2*m.get(n, 0)+sum(v*v for v in m.values()) for m in models)


def outcome(rows, t):
    x = next((r for r in rows if r.b and t <= r.s <= t+10*T), None)
    if x is None:
        return None, "unlisted-covered" if rows[-1].s >= t+10*T else "unlisted-short"
    return x, "scored" if x.valid and not conflict(x, rows) else "invalid"


def disjoint(windows):
    last = {}
    count = 0
    for name, lo, hi in sorted(windows, key=lambda w: w[-1]):
        if lo > last.get(name, -float("inf")):
            last[name] = hi
            count += 1
    return count


def report(streams, roster, cap, eligible, stats):
    print("day, two-history contexts, switches, disjoint-count switches, optimistic ceiling")
    for d in DAYS:
        print(d, *[stats[d, k] for k in ("contexts", "switch", "novel")],
              sum(name.startswith(d) for name, _ in cap))
    print("first exclusions among switches: invalid, timing, overlap, conflict, issued")
    for d in DAYS:
        print(d, *(stats[d, k] for k in ("invalid", "timing", "overlap", "conflict", "issued")))
    for label, only in (("primary", True), ("all", False)):
        records = {k: r for k, r in roster.items() if not only or r[4]}
        print(label, "issued, covered miss, short miss, invalid X, scored, unique X, disjoint,"
              " W hits, V hits, loss H W V split")
        samples = {}
        for d in DAYS:
            keys = [k for k in records if k[0].startswith(d)]
            states = Counter(records[k][5] for k in keys)
            scored = [k for k in keys if records[k][5] == "scored"]
            intervals, whits, vhits = [], 0, 0
            for k in scored:
                q, w, u, v, x = eligible[k]
                intervals.append((k[0], min(q.s, w.s), x.e))
                whits += w.n == x.n
                vhits += v.n == x.n
                if only:
                    assert k in cap
            samples[d] = scored
            print(d, len(keys), states["unlisted-covered"], states["unlisted-short"],
                  states["invalid"], len(scored), len({(k[0], records[k][3]) for k in scored}),
                  disjoint(intervals), whits, vhits, *means(records, scored))
        def gain(drop):
            daily = [[records[k][-1] for k in keys if k[0] != drop] for keys in samples.values()]
            if not all(daily):
                return None
            return tuple(mean(mean(r[i]-r[1] for r in day) for day in daily) for i in (0, 2, 3))
        result = gain(None)
        if result is None:
            print("no two-date score")
        else:
            print("two-date gain vs H, V, split", *(f"{x:+.6f}" for x in result))
            checks = [gain(n) for n in streams]
            print("sheet omissions undefined", checks.count(None))
            for i in range(3):
                valid = [g[i] for g in checks if g is not None]
                if valid:
                    print("range %+.6f %+.6f" % (min(valid), max(valid)))


def means(rows, keys):
    return [f"{mean(rows[k][-1][i] for k in keys):.6f}" for i in range(4)] if keys else ["NA"]


def analyze(streams):
    roster, cap, eligible, stats = {}, set(), {}, Counter()
    for name, rows in streams.items():
        d = name[:5]
        assert d in DAYS
        for v in rows:
            p = history(rows, v)
            if not p:
                continue
            stats[d, "contexts"] += 1
            q, w, u, v = p
            if w.n == v.n:
                continue
            key = name, v.i
            stats[d, "switch"] += 1
            if primary(p):
                stats[d, "novel"] += 1
                if any(r.b and r.s > v.s for r in rows):
                    cap.add(key)
            state, models = forecast(p, rows)
            stats[d, state] += 1
            if state != "issued":
                continue
            t = v.e + 600000
            prefix = [r for r in rows if r.s < t]
            for test in (prefix, prefix+[Coda(-1, True, (t, t+100000), 2)]):
                assert history(test, v) == p and forecast(p, test) == (state, models)
            x, disposition = outcome(rows, t)
            score = losses(models, x.n) if disposition == "scored" else ()
            roster[key] = (q.i, w.i, u.i, x.i if x else 0, primary(p), disposition, score)
            eligible[key] = *p, x
    return roster, cap, eligible, stats


def synthetic():
    def c(i, b, s, n, g):
        return Coda(i, b, tuple(s+j*g for j in range(n)), n)
    q, w, u, v = p = [c(2, True, 0, 3, 180000), c(3, False, 2*T, 4, 130000),
                      c(4, True, 4*T, 3, 230000), c(5, False, 6*T, 5, 110000)]
    t = v.e+600000
    x = c(6, True, t, 4, 160000)
    rows = p+[x]
    assert primary(p) and history(rows, v) == tuple(p)
    state, models = forecast(p, rows)
    assert state == "issued" and outcome(rows, t) == (x, "scored")
    h, old, new, split = losses(models, 4)
    assert old < min(h, new, split)
    assert forecast(p, p+[c(7, True, q.e, 2, 150000)])[0] == "conflict"
    assert forecast(p, p+[c(7, True, t-1, 2, 150000)])[0] == "overlap"
    assert outcome(p+[replace(x, disputed=True), c(8, True, t+3*T, 3, 170000)], t)[1] == "invalid"
    assert outcome(p+[c(6, True, t+10*T, 4, 160000)], t)[1] == "scored"
    assert not primary((replace(q, clicks=w.clicks), w, u, v))
    assert disjoint([("s", 0, 7), ("s", 2, 4), ("s", 4, 6), ("s", 5, 7)]) == 2


def main(folder, manifests, library=None):
    if not __debug__:
        raise ValueError("Enable assertions")
    if library:
        sys.path.insert(0, str(library))
    from may_switch_check import verify
    synthetic()
    streams = read(folder, manifests)
    roster, cap, eligible, stats = analyze(streams)
    other, high = verify(folder, manifests)
    assert cap == high and roster.keys() == other.keys()
    for k, r in roster.items():
        assert r[:-1] == other[k][:-1]
        assert len(r[-1]) == len(other[k][-1])
        assert all(abs(a-b) < 1e-10 for a, b in zip(r[-1], other[k][-1]))
    report(streams, roster, cap, eligible, stats)
    print("Prefix, synthetic, independent roster, ceiling and score checks passed.")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
