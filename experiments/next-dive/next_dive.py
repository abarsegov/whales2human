"""Do another whale's clicks tell how fast a whale will click in its next dive, beside its own last dive? Box arrays off Canada.

    python3 next_dive.py cases WORK CASES.csv        WORK as made by ../pacific-boxes/hear.py and together.py track. Prints counts, no pace
    python3 next_dive.py count CASES.csv [CASES ...]         cases and runs of dates, no pace
    python3 next_dive.py learn CASES.csv [CASES ...]         the two formulas, from the development year
    python3 next_dive.py score FORMULAS.json CASES.csv [CASES ...]   the frozen formulas on other years

A whale is followed over its pauses by its bearing alone. A dive is a row of its clicks without a hole of 4 minutes. For every pair of dives in a row of one whale, the pace (median
interval) of the second is foretold from the first, and from the first together with the whales heard elsewhere between the start of the first and the start of the second. Every click
of those other whales that is used came before the second dive began."""
import csv
import json
import pickle
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pacific-boxes"))

PAUSE, NEAR, DRIFT = 2400.0, 3.0, 0.08                                       # longest pause (s), and how far from its line (degrees, degrees a minute) a whale may come back
BEAM, HOLE, CLICKS, LAST = 2.0, 240.0, 100, 360.0                            # clicks within 2 degrees of the track. A dive has 100 clicks and 6 minutes
SLOW, FAST, SCATTER = 2.2, 0.3, 0.25                                         # intervals (s) that count, and the widest spread of a steady dive
APART, REPS = 5.0, 10000                                                     # another whale is 5 degrees away in both dives
PART = 0.5                                                                   # the formula with the others goes half of the way from the own one to the fitted one, see power.py
turn = lambda x: (np.asarray(x) + 180) % 360 - 180                           # noqa: E731


def pieces(tracks):
    """tracks of together.py, each at most ten minutes, as rows of time and bearing"""
    out = []
    for k, whales in tracks["files"].items():
        t0 = datetime.strptime(k[:15], "%Y%m%dT%H%M%S").replace(tzinfo=timezone.utc).timestamp()
        out += [np.column_stack([t0 + w[:, 0], w[:, 1]]) for w in whales]
    return sorted(out, key=lambda p: p[0, 0])


def ahead(w, t):
    """bearing at a later time, from the line through the last 40 minutes, its slope held small where it is badly known"""
    q = np.concatenate(w)
    q = q[q[:, 0] > q[-1, 0] - 2400]
    b, x = q[-1, 1], (q[:, 0] - q[-1, 0]) / 60
    y = b + turn(q[:, 1] - b)
    if len(q) < 6 or np.ptp(x) < 4:
        return y[-3:].mean()
    X = np.column_stack([np.ones(len(x)), x])
    c = np.linalg.solve(X.T @ X / 0.09 + np.diag([1e-6, 25.0]), X.T @ (y - b) / 0.09)
    return b + c[0] + c[1] * (t - q[-1, 0]) / 60


def follow(parts):
    whales = []
    for p in parts:
        t, near = p[0, 0], []
        for w in whales:
            gap = t - w[-1][-1, 0]
            if -30 < gap <= PAUSE:
                off = abs(float(turn(p[:3, 1].mean() - ahead(w, t))))
                if off < NEAR + DRIFT * max(gap, 0) / 60:
                    near.append((off, w))
        if near:
            min(near, key=lambda q: q[0])[1].append(p)
        else:
            whales.append([p])
    out = []
    for w in whales:
        q = np.concatenate(w)
        out.append(q[np.argsort(q[:, 0])])
    return out


class Sound:
    """clicks with their bearings, read when asked for"""
    def __init__(self, work):
        import archive
        import box
        import together
        self.T, self.box = together, box
        r = pickle.load(open(Path(work) / "together.pkl", "rb"))
        self.tracks, self.cal = r, r["cal"]
        box.use(archive.PLACES[r["place"]])
        self.files = sorted((together.begin(p.stem), p) for p in (Path(work) / "clicks").glob("*.npz") if ".tmp" not in p.name)
        self.at, self.kept = np.array([t for t, _ in self.files]), {}

    def one(self, k):
        if k not in self.kept:
            t, p = self.files[k]
            with np.load(p) as z:
                d = z["d"].astype(float)
            out = np.zeros((0, 2))
            if len(d) >= 4:
                d, u = self.box.L.directions(d, self.cal, self.box.SNR)
                m = d[:, 8] < self.T.far.KHZ
                if m.any():
                    out = np.column_stack([t + d[m, 0], self.T.far.turn(self.box.bearing(u[m], self.cal["up"]))])
            self.kept[k] = out
        return self.kept[k]

    def of(self, track, lo, hi):
        """times of the clicks of one track between two times. Two within 0.12 s count once"""
        c = [self.one(k) for k in range(np.searchsorted(self.at, lo - 300), np.searchsorted(self.at, hi))]
        c = np.concatenate(c) if c else np.zeros((0, 2))
        c = c[(c[:, 0] >= lo) & (c[:, 0] <= hi)]
        if not len(c):
            return c[:, 0]
        way = np.interp(c[:, 0], track[:, 0], np.degrees(np.unwrap(np.radians(track[:, 1]))))
        t = np.sort(c[abs(turn(c[:, 1] - way)) < BEAM, 0])
        return t[np.r_[True, np.diff(t) > 0.12]] if len(t) else t


def pace(t):
    """median interval, and the spread of the intervals over it"""
    g = np.diff(t)
    g = g[(g > FAST) & (g < SLOW)]
    if len(g) < CLICKS // 2:
        return np.nan, np.nan
    m = np.median(g)
    return m, 1.4826 * np.median(abs(g - m)) / m


def dives(sound, track):
    """rows of clicks without a hole of four minutes, with the mean bearing"""
    t = sound.of(track, track[0, 0] - 600, track[-1, 0] + 600)
    out = []
    for x in np.split(t, np.flatnonzero(np.diff(t) > HOLE) + 1):
        if len(x) >= CLICKS and np.ptp(x) >= LAST:
            m = (track[:, 0] >= x[0] - 60) & (track[:, 0] <= x[-1] + 60)
            if m.sum() >= 8:
                out.append((x, np.degrees(np.unwrap(np.radians(track[m, 1]))).mean()))
    return out


def cases(work, path):
    sound = Sound(work)
    whales = follow(pieces(sound.tracks))
    every = [(n, x, b) for n, w in enumerate(whales) for x, b in dives(sound, w)]
    rows, places = [], sound.tracks["place"]
    for n in sorted({e[0] for e in every}):
        mine = sorted((e for e in every if e[0] == n), key=lambda e: e[1][0])
        for k, (a, b) in enumerate(zip(mine, mine[1:])):
            start, end = b[1][0], a[1][-1]
            pa, sa = pace(a[1])
            pb, sb = pace(b[1])
            if start - end > PAUSE + 600 or not (sa < SCATTER and sb < SCATTER):
                continue
            before = [pace(m[1])[0] for m in mine[:k]]
            told, later, both = [], [], []
            for m, x, way in every:
                if m == n or min(abs(turn(way - a[2])), abs(turn(way - b[2]))) < APART:
                    continue
                early = x[x < start]
                if len(early) >= CLICKS and early[-1] > a[1][0]:
                    p, s = pace(early)
                    if s < SCATTER:
                        told.append((p, min(abs(turn(way - a[2])), abs(turn(way - b[2])))))
                        both.append(bool(early[0] < end and x[-1] > start + 120))
                elif x[0] >= start and x[0] < b[1][-1] + 1800:
                    p, s = pace(x)
                    if s < SCATTER:
                        later.append(p)
            if told or later:
                rows.append(dict(place=places, whale=n, start=round(start, 1), pause=round(start - end), last=pa, next=pb, before=np.nanmean(before) if before else np.nan,
                                 others=np.exp(np.mean(np.log([p for p, _ in told]))) if told else np.nan, n=len(told), nearest=min([g for _, g in told], default=np.nan),
                                 surely=np.exp(np.mean([np.log(p) for (p, _), q in zip(told, both) if q])) if any(both) else np.nan,
                                 later=np.exp(np.mean(np.log(later))) if later else np.nan))
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, "place whale start pause last next before others n nearest surely later".split(), lineterminator="\n")
        w.writeheader()
        w.writerows({k: (f"{v:.4f}" if isinstance(v, float) and k not in ("start",) else v) for k, v in r.items()} for r in rows)
    use = [r for r in rows if r["n"]]
    print(f"{places}: {len(whales)} whales followed, {len(every)} dives, {len(use)} next dives with another whale heard before, of {len({r['whale'] for r in use})} whales, "
          f"{len({int(r['start'] // 86400) for r in use})} dates in {len(set(runs(np.array([r['start'] for r in use]), [places] * len(use))))} runs")


def runs(start, place):
    """dates that follow each other at one place are one run"""
    day, out, last = np.asarray(start) // 86400, {}, {}
    for p, d in sorted({(p, d) for p, d in zip(place, day)}):
        k = out[last[p]] if p in last and d - last[p][1] <= 1 else len(set(out.values()))
        out[p, d], last[p] = k, (p, d)
    return np.array([out[p, d] for p, d in zip(place, day)])


def table(paths):
    r = [q for p in paths for q in csv.DictReader(open(p))]
    d = {k: np.array([float(q[k]) for q in r]) for k in r[0] if k != "place"}
    use = np.isfinite(d["others"])
    d["run"] = np.full(len(r), -1)
    d["run"][use] = runs(d["start"][use], [q["place"] for q, u in zip(r, use) if u])
    d["run"][~use] = d["run"].max() + 1 + runs(d["start"][~use], [q["place"] for q, u in zip(r, use) if not u]) if (~use).any() else 0
    return d


def fit(y, F, w):
    X = np.column_stack([np.ones(len(y))] + F)
    return np.linalg.lstsq(np.sqrt(w)[:, None] * X, np.sqrt(w) * y, rcond=None)[0]


def say(b, F):
    return b[0] + sum(c * f for c, f in zip(b[1:], F))


def weight(run):
    """a run of dates counts with the root of its number of cases"""
    n = np.bincount(run)
    return 1 / np.sqrt(n[run])


def judge(e0, e1, run, rng):
    """how much smaller the squared error is, and how often chance does as well when the gain of every run of dates is turned round or not at random"""
    w = weight(run)
    g = np.bincount(run, w * (e0 ** 2 - e1 ** 2))
    a = np.bincount(run, w * e0 ** 2)
    g, a = g[a > 0], a[a > 0]
    p = (1 + (rng.choice([-1, 1], (REPS, len(g))) @ g >= g.sum() - 1e-12).sum()) / (REPS + 1)
    k = rng.integers(len(g), size=(REPS, len(g)))
    q = g[k].sum(1) / a[k].sum(1)
    return g.sum() / a.sum(), p, *np.percentile(q, [2.5, 97.5]), len(g), (g > 0).sum()


def learn(paths):
    d = table(paths)
    m = np.isfinite(d["others"])
    y, x, o = (np.log(d[k][m]) for k in ("next", "last", "others"))
    w = weight(np.unique(d["run"][m], return_inverse=True)[1])
    own, both = fit(y, [x], w), fit(y, [x, o], w)
    careful = np.append(own, 0) + PART * (both - np.append(own, 0))
    print(json.dumps(dict(own=own.round(4).tolist(), both=careful.round(4).tolist(), as_fitted=both.round(4).tolist())))


def score(formulas, paths):
    B, d, rng = json.load(open(formulas)), table(paths), np.random.default_rng(1)
    m = np.isfinite(d["others"])

    def line(name, m, other="others"):
        y, x, o = (np.log(d[k][m]) for k in ("next", "last", other))
        run = np.unique(d["run"][m], return_inverse=True)[1]
        if len(set(run)) < 5:
            return print(f"{name}: {m.sum()} cases, too few")
        g, p, lo, hi, n, good = judge(y - say(B["own"], [x]), y - say(B["both"], [x, o]), run, rng)
        w, near = weight(run), fit(y, [x, o], weight(run))
        print(f"{name}: {m.sum()} cases, {n} runs. Error {np.sqrt(np.average((y - say(B['own'], [x])) ** 2, weights=w)):.4f}, gain {g:+.1%} ({lo:+.1%} to {hi:+.1%}), chance {p:.2%}, better in {good} runs. Fitted here: own {near[1]:+.2f}, others {near[2]:+.2f}")
    line("frozen formulas", m)
    line("others 15 degrees away or more", m & (d["nearest"] >= 15))
    line("others heard in both dives", np.isfinite(d["surely"]), "surely")
    line("others first heard after the dive began", np.isfinite(d["later"]), "later")
    line("two others or more", m & (d["n"] >= 2))
    big = np.bincount(d["run"][m]).argmax()
    line("without the largest run", m & (d["run"] != big))
    y, x, o = (np.log(d[k][m]) for k in ("next", "last", "others"))
    run, got = np.unique(d["run"][m], return_inverse=True)[1], []
    w, e0 = weight(run), y - say(B["own"], [x])
    for _ in range(2000):                                                    # every case hears the others of a case of another run of dates
        i = rng.integers(len(y), size=len(y))
        while (run[i] == run).any():
            i = np.where(run[i] == run, rng.integers(len(y), size=len(y)), i)
        got.append(1 - np.average((y - say(B["both"], [x, o[i]])) ** 2, weights=w) / np.average(e0 ** 2, weights=w))
    real = 1 - np.average((y - say(B["both"], [x, o])) ** 2, weights=w) / np.average(e0 ** 2, weights=w)
    print(f"others of other dates in their place: gain {np.mean(got):+.1%}, as good as the real ones in {np.mean(np.array(got) >= real):.2%}")
    for name, keep, own in (("last dive", m, ["last"]), ("last dive and mean of all before it", m & np.isfinite(d["before"]), ["last", "before"])):
        run = np.unique(d["run"][keep], return_inverse=True)[1]
        F, y, w, K = [np.log(d[k][keep]) for k in (*own, "others")], np.log(d["next"][keep]), weight(run), run.max() + 1
        if K >= 5:
            q = [fit(y, F, w * np.bincount(rng.integers(K, size=K), minlength=K)[run] + 1e-9)[-1] for _ in range(2000)]
            print(f"share of the others beside the own {name}: {fit(y, F, w)[-1]:+.2f} ({np.percentile(q, 2.5):+.2f} to {np.percentile(q, 97.5):+.2f}), {keep.sum()} cases, {K} runs")


if __name__ == "__main__":
    what, *rest = sys.argv[1:]
    if what == "cases":
        cases(*rest)
    elif what == "count":
        d = table(rest)
        print(f"{np.isfinite(d['others']).sum()} cases in {len(set(d['run'][np.isfinite(d['others'])]))} runs of dates")
    elif what == "learn":
        learn(rest)
    else:
        score(rest[0], rest[1:])
