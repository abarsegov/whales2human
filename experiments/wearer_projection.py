"""Replay the paired midpoint and check the incremental forecast for B."""
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from hashlib import sha256
import importlib.util
from pathlib import Path
from statistics import mean, median
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import wearer_views as views

PARENT = "8c96d9386c3c6dffdd7544cd20a2a515f8624cf77eb2e189caa86def3b941f3f"
MS = 10**6


def load(file):
    assert sha256(file.read_bytes()).hexdigest() == PARENT
    spec = importlib.util.spec_from_file_location("clocks", file)
    m = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = m
    spec.loader.exec_module(m)
    assert m.DEV == views.DEV and m.LATE == views.LATE and m.PIN == views.PIN
    return m


@dataclass(frozen=True)
class Issue:
    pa: object
    pb: object
    a: object
    b: object
    last: int
    t: int

    @property
    def key(self):
        return self.b.tag, self.b.rec, self.last

    @property
    def stamps(self):
        return self.pa.t, self.pb.t, self.a.t, self.b.t

    @property
    def ids(self):
        return {z.line for z in (self.pa, self.pb, self.a, self.b)}

    @property
    def lag(self):
        return self.a.t-self.b.t

    @property
    def ap(self):
        return self.a.t-self.pa.t

    @property
    def bp(self):
        return self.b.t-self.pb.t

    def predict(self, period, shift=0):
        da, db = self.a.t+shift, self.b.t
        t = max(da, db)

        def project(n):
            return min(8000., max(100., (n-t)/MS))

        f, g = project(da+self.ap), project(db+self.bp)
        given = project(da+period)
        return g, g-max(0, g-f)/2, g-max(0, g-given)/2


def enroll(seq, why):
    """A forward scan. No current length or whole-file conflict check."""
    at = Counter(z.t for z in seq)
    prev = {}
    for i, v in enumerate(seq):
        if i:
            u = seq[i-1]
            a, b = (u, v) if v.wearer else (v, u)
            if (not a.other or not b.wearer or v.t-u.t > 1500*MS
                    or at[u.t] != 1 or at[v.t] != 1):
                why["pair"] += 1
            else:
                pa, pb = prev.get(a.role), prev.get(b.role)
                if (not pa or not pb or not pa.other or not pb.wearer
                        or any(at[p.t] != 1 or p.end is None or p.end >= z.t
                               or z.t-p.t > 12000*MS for p, z in [(pa, a), (pb, b)])):
                    why["prior"] += 1
                else:
                    why["issued"] += 1
                    yield Issue(pa, pb, a, b, v.line, v.t)
            prev[u.role] = u


def donor(q, dev):
    options = [(abs(z.lag-q.lag)+abs(z.bp-q.bp), z.key, z.ap)
               for z in dev if q.b.tag != z.b.tag]
    assert len(options) >= 25
    return median(p for _, _, p in sorted(options)[:25])


def hide_future(seq, t):
    # Erase all later onsets. Preserve incompleteness, with no visible
    # future interval retained. Current-call lengths are immaterial.
    out = []
    for z in seq:
        if z.t <= t:
            visible = tuple(x for x in z.marks if x <= t)
            out.append(replace(z, marks=visible, n=len(visible)+int(z.end is None or z.end > t)))
    return out


def panel(m, path, tags, known):
    streams, bad, close = m.read(path, tags)
    counts, why, pairs, roster = Counter(), Counter(), [], []
    for seq in streams.values():
        seq.sort(key=lambda z: (z.t, z.line))
        pairs.extend(q for q in m.select(seq, bad, counts) if q.key == "H2")
        roster.extend(enroll(seq, why))
    old = m.metrics(pairs)
    print("parent issues pairs midpoint", counts["issued"], old)
    assert (counts["issued"], old[0]) == known
    matched = {(q.day, q.rows[2].rec, max(q.rows[2:4], key=lambda z: z.t).line) for q in pairs}
    assert len(matched) == old[0]
    print("streams, screens, ties or missing prior included in screens", len(streams), dict(why))
    usable = [q for q in roster if not bad & {q.pb.line, q.b.line}]
    assert len(usable) == known[0] and matched <= {q.key for q in usable}
    assert len(roster) == len(set(q.key for q in roster))
    return roster, streams, bad, close, matched


def build(data, dev):
    roster, streams, bad, close, matched = data
    used, cases = set(), []
    for q in sorted(roster, key=lambda q: (q.b.tag, q.t, q.last)):
        tag, rec, _ = q.key
        seq = streams[tag, rec]
        p = donor(q, dev)
        pred = q.predict(p)
        truncated = [z for z in enroll(hide_future(seq, q.t), Counter()) if z.t == q.t]
        assert len(truncated) == 1
        r = truncated[0]
        assert (r.key, r.ids, r.stamps) == (q.key, q.ids, q.stamps)
        assert r.predict(donor(r, dev)) == pred
        flags = {"Afirst" if q.lag < 0 else "Bfirst"}
        if not bad & {q.pb.line, q.b.line}:
            flags.add("screened")
        if q.key in matched:
            flags.add("paired")
        if not q.ids & close:
            flags.add("clear")
        if not q.ids & used:
            flags.add("disjoint")
            used.update(q.ids)
        later = [z for z in seq if q.t < z.t <= q.t+8000*MS]
        a = next((z for z in later if z.other and z.role == q.a.role), None)
        b = next((z for z in later if z.wearer), None)
        flags.add("A+" if a else "A-")
        flags.add("B+" if b else "B-")
        if b and b.line in bad:
            flags.add("target_disputed")
        if b and sum(z.t == b.t for z in later) > 1:
            flags.add("target_tied")
        if b is None or b.t-q.t > 100*MS:
            flags.add("guard")
        y = (b.t-q.t)/MS if b else 8000.
        cases.append((q, p, pred, flags, y))
    return cases


def balanced(pairs):
    groups = defaultdict(list)
    for day, vector in pairs:
        groups[day].append(vector)
    by_day = {day: tuple(mean(col) for col in zip(*rows)) for day, rows in groups.items()}
    return by_day, tuple(mean(col) for col in zip(*by_day.values()))


def score(case):
    q, _, (base, update, rival), flags, y = case
    def diff(x, other):
        return abs(x-other)-abs(x-update)

    gains = [diff(y, other) for other in [base, rival]]
    bounds = []
    for other, gain in zip([base, rival], gains):
        endpoints = [diff(0, other), diff(8000, other)] if "B-" in flags else [gain]
        bounds.extend([min(endpoints), max(endpoints)])
    return q.b.tag, [abs(y-x) for x in [base, update, rival]]+gains+bounds

def rounded(v):
    return " ".join(f"{x:.6f}" for x in v)


def report(cases):
    moves = [c for c in cases if c[2][0] != c[2][1]]
    days, avg = balanced([score(c) for c in cases])
    print("n, days, changed, changed days", len(cases), len(days), len(moves),
          len({c[0].b.tag for c in moves}))
    print("base update rival gains base bounds rival bounds", rounded(avg))
    for tag, row in sorted(days.items()):
        print("date", tag, sum(c[0].b.tag == tag for c in cases), rounded(row[:5]))
    deletes = []
    for tag in days:
        keep = [v for k, v in days.items() if k != tag]
        deletes.append([mean(row[i] for row in keep) for i in (3, 4)])
    print("delete one range", [(round(min(v), 6), round(max(v), 6)) for v in zip(*deletes)])
    print("pass", avg[3] >= 30 and avg[4] > 0 and min(map(min, deletes)) > 0
          and len({c[0].b.tag for c in moves}) >= 4)
    for flag in ("screened", "paired", "clear", "disjoint", "Afirst", "Bfirst",
                 "guard", "A+", "A-", "B+", "B-", "target_disputed", "target_tied"):
        sub = [c for c in cases if flag in c[3]]
        change = [c for c in moves if flag in c[3]]
        part, means = balanced([score(c) for c in sub])
        print("subset", flag, len(sub), len(part), len(change), rounded(means[3:5]))
    print("cross A B moved", sorted(Counter(("A+" in c[3], "B+" in c[3],
                                              c[2][0] != c[2][1]) for c in cases).items()))
    for shift in [-100*MS, 100*MS]:
        count = Counter()
        for q, period, pred, flags, y in cases:
            lag = q.lag+shift
            if lag*q.lag < 0:
                count["flip"] += 1
            if lag == 0:
                count["tie"] += 1
            if not 0 < abs(lag) <= 1500*MS:
                count["outside"] += 1
                continue
            count["eligible_spacing"] += 1
            z = q.predict(period, shift)
            if (z[0]-z[1]) != (pred[0]-pred[1]):
                count["different_advance"] += 1
            count["switch"] += int((z[0] > z[1]) != (pred[0] > pred[1]))
        print("fixed quartet spacing", shift/MS, dict(count))
    q, p, pred, flags, y = min(cases, key=lambda c: score(c)[1][3])
    print("worst", q.key, rounded(pred), y, sorted(flags))


def main(script, path):
    m = load(script)
    views.audit(path)
    d = panel(m, path, views.DEV, (431, 294))
    later = panel(m, path, views.LATE, (107, 77))
    for name, data in [("DEV", d), ("LATE", later)]:
        cases = build(data, d[0])
        print(name, "prefix checks passed", len(cases))
        report(cases)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
