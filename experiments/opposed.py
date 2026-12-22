"""93df71a4. See opposed-plan.md. Inputs are pinned before loading."""
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from fractions import Fraction as F
from hashlib import sha256
from io import StringIO
from itertools import product, pairwise
from pathlib import Path
from statistics import mean
from typing import NamedTuple
import runpy
import sys

import soundfile as sf


class Event(NamedTuple):
    date: str
    rec: str
    rows: tuple
    errors: tuple

    @property
    def edge(self):
        return tuple((self.rec, r.line) for r in self.rows[:2])

    @property
    def conflict(self):
        p, w = self.rows[:2]
        return contrast(p)*contrast(w) < 0


def contrast(r):
    return r.gaps[1]-r.gaps[0]


def inputs(parent, roles, audio):
    for f, digest in [
            (parent, "1c521678eba929222e48d12b93c1909dd4359f8714299d6ce98128453a95b8b9"),
            (audio, "b50a6c6d7ffeb60ee0d09e9c2e36db95ccdfe2260c5f4298134ba12357bca794")]:
        if sha256(f.read_bytes()).hexdigest() != digest:
            raise ValueError(f.name)
    old = sys.argv
    try:
        sys.argv = [str(parent), str(roles)]
        with redirect_stdout(StringIO()):
            source = runpy.run_path(str(parent))
    finally:
        sys.argv = old
    return source, runpy.run_path(str(audio))


def collect(src, audio, pin, root):
    records = defaultdict(lambda: defaultdict(list))
    for tag, date, segments in src["read"]():
        panel = "early" if tag in src["EARLY"] else "later"
        for i, seg in enumerate(segments):
            records[panel][date].append((f"{tag}-{i}", seg))

    views = audio["load"](pin, root)
    assert len(views) == 11 and sum(len(rows) for _, rows in views.values()) == 327
    for name, (_, rows) in sorted(views.items()):
        seq = [src["Row"](r.row, r.role, F(r.times[0], 60000), len(r.times),
                          tuple(F(b-a, 60000) for a, b in pairwise(r.times))) for r in rows]
        seq.sort(key=lambda r: (r.t, r.line))
        date = "2018-05-20" if name.startswith("sw140") else "2018-05-23"
        records["May"][date].append((name, seq))

    panels = {}
    for panel, grouped in records.items():
        out, total = [], Counter()
        for day, recs in sorted(grouped.items()):
            local = Counter()
            for rec, seq in recs:
                index = {r.line: r for r in seq}
                assert len(index) == len(seq)
                for event in src["evaluate"](seq, "main"):
                    if isinstance(event, str):
                        local[event] += 1
                        continue
                    kind, lines, errors = event
                    obj = Event(day, rec, tuple(index[x] for x in lines), errors)
                    assert obj.conflict == (kind == "conflict")
                    p, w, a, r = obj.rows
                    assert p.end < w.t < w.t+sum(w.gaps[:2]) < a.t < w.end
                    assert 0 < r.t-max(a.end, w.end) <= 10
                    assert p.role == w.role == r.role != a.role
                    local[kind+"Scored"] += 1
                    out.append(obj)
            total.update(local)
            print(day, "marks, pre-all, pre-opposed, scored-all, scored-opposed",
                  sum(local.values()), sum(v for k, v in local.items() if k.startswith(("other", "conflict"))),
                  sum(v for k, v in local.items() if k.startswith("conflict")),
                  local["conflictScored"]+local["otherScored"], local["conflictScored"])
        print(panel, "flow", dict(sorted(total.items())))
        panels[panel] = out
    assert [len(panels[k]) for k in ("early", "later")] == [81, 17]
    assert [sum(e.conflict for e in panels[k]) for k in ("early", "later")] == [20, 1]
    return panels, views


def signs(r, radius):
    v = contrast(r)
    return tuple(s for s, b in [(-1, v < 4*radius), (0, abs(v) <= 4*radius),
                                (1, v > -4*radius)] if b)


def stable(e, radius):
    return e.conflict and all(abs(contrast(r)) > 4*radius for r in e.rows[:2])


def maximum(edges, radius):
    nxt, opts, targets = {}, {}, set()
    for e in edges:
        a, b = e.edge
        assert a not in nxt and b not in targets and a != b
        nxt[a] = b
        targets.add(b)
        for k, row in zip((a, b), e.rows):
            assert opts.setdefault(k, signs(row, radius)) == signs(row, radius)
    size, used = 0, 0
    for u in set(nxt)-targets:
        choices = [opts[u]]
        best = {s: 0 for s in opts[u]}
        while u in nxt:
            u = nxt[u]
            best = {s: max(n+(s*t < 0) for t, n in best.items()) for s in opts[u]}
            choices.append(opts[u])
            used += 1
        if len(choices) <= 9:
            assert max(best.values()) == max(sum(a*b < 0 for a, b in pairwise(v))
                                            for v in product(*choices))
        size += max(best.values())
    assert used == len(edges)
    return size

def bydate(rows):
    days = defaultdict(list)
    for e in rows:
        days[e.date].append(e)
    return days


def ceiling(rows, d):
    possible = [maximum(v, d) for v in bydate(rows).values()]
    return sum(possible), sum(x > 0 for x in possible)


def enough(pair):
    return pair[0] >= 10 and pair[1] >= 3


def threshold(rows):
    if enough(ceiling(rows, 0)):
        return "already"
    cuts = sorted({abs(contrast(r))/4 for e in rows for r in e.rows[:2]})
    for k, v in enumerate(cuts):
        after = (v+cuts[k+1])/2 if k+1 < len(cuts) else v+1
        if enough(ceiling(rows, after)):
            assert not enough(ceiling(rows, v))
            return "strictly above %.9f ms" % float(1000*v)
    return "impossible"


def show(name, rows, omit=False):
    daily = {k: tuple(map(mean, zip(*(e.errors for e in v)))) for k, v in bydate(rows).items()}
    values = list(map(mean, zip(*daily.values())))
    print(name, len(rows), len(daily), *(f"{v:.8f}" for v in values))
    if omit and len(daily) > 1:
        passed = enough((len(rows), len(daily))) and values[0] <= .95*min(values[1:])
        for date in sorted(daily):
            w, *others = map(mean, zip(*(v for k, v in daily.items() if k != date)))
            passed &= w < min(others)
            print("omit", date, "gains P zero mid", *(f"{v-w:+.8f}" for v in others))
        print("panel criteria", passed)
    return values


def summarize(name, rows):
    print(name, "infimum", threshold(rows))
    if name != "later+May":
        show("all W P zero mid", rows)
        scores = show("opposed", [e for e in rows if e.conflict], True)
        if name == "early":
            assert [round(x, 4) for x in scores[:3]] == [.0992, .0785, .0669]
        if name == "later":
            assert [round(x, 5) for x in scores] == [.04751, .26645, .01343, .10947]
    for d in (F(0), F(1, 2000), F(1, 500)):
        keep = [e for e in rows if stable(e, d)]
        count, dates = ceiling(rows, d)
        print("ms", float(1000*d), "stable n dates, possible n dates", len(keep),
              len(bydate(keep)), count, dates)
        if not d:
            assert len(keep) == count == sum(e.conflict for e in rows)
        elif name != "later+May":
            show("stable", keep)


def check_audio(rows, views, peak):
    hist = Counter()
    for rec in sorted({e.rec for e in rows}):
        path, calls = views[rec]
        x, sr = sf.read(path, dtype="int16")
        assert sr == 60000 and x.ndim == 1
        index = {r.row: r for r in calls}
        for e in [r for r in rows if r.rec == rec]:
            hist["returns"] += 1
            hist["nominal opposed"] += int(e.conflict)
            changes = []
            supported = []
            clipped = False
            for role, r in zip("PWAR", e.rows):
                t = index[r.line].times[:1 if role == "A" else 3]
                probes = [peak(x, u) for u in t]
                ok = all(z[1] for z in probes)
                supported.append(ok)
                clipped |= any(z[2] for z in probes)
                hist["marks"] += len(probes)
                hist["unsupported"] += sum(int(not z[1]) for z in probes)
                hist["rail"] += sum(int(z[2]) for z in probes)
                if role != "A":
                    a, b, c = [u+z[0] for u, z in zip(t, probes)]
                    delta = a+c-2*b
                    changes.append(delta)
                    if ok:
                        hist[role+" sign changed"] += int((delta > 0)-(delta < 0) !=
                                                         (contrast(r) > 0)-(contrast(r) < 0))
            hist["rail cases"] += int(clipped)
            hist["all 10 supported"] += int(all(supported))
            if all(supported[:2]):
                hist["P W supported"] += 1
                new = changes[0]*changes[1] < 0
                hist[f"opposed {int(e.conflict)}->{int(new)}"] += 1
                if all(supported):
                    hist["all supported opposed at peak"] += int(new)
    print("May audio including repeated uses", dict(sorted(hist.items())))


def main(parent, roles, audio, pin, root):
    src, wave = inputs(parent, roles, audio)
    panels, views = collect(src, wave, pin, root)
    for name, rows in panels.items():
        summarize(name, rows)
    summarize("later+May", panels["later"]+panels["May"])
    check_audio(panels["May"], views, wave["peak"])


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
