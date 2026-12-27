"""Cross-tag pace and pressure. See pace-ascent-plan.md, preregistered in f4738f9b.

Reimplementation of @Waland2 T-3348 eligibility on the five S06 pairs.
No input records or individual predictions are written.
"""
from collections import defaultdict, Counter
from dataclasses import dataclass
import hashlib
from pathlib import Path
import sys

import numpy as np
from scipy.io import loadmat

S = 1_000_000
M = 60*S
CLICK = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
MAT = {
    "sw14_119a": "1b7cfcc18195c63bcd6e800f76269859ed84606be88e7f3a7a2a66c3b5648f48",
    "sw14_119b": "782295a97a144402a26f8b107704b21247c3b68ade1e96912a7e33f5c5942c4e",
    "sw15_061b": "3d3e087e4a81676b1d643f9f92687da0fd6879458521642f6cadafb7111f8861",
    "sw15_061c": "be609b63d2a8ba9a4d7e23b41a7eacd070009fd6d3e4eaf0a24536f62df9caa2",
    "sw15_078a": "d5ddb1935a153bfd8e9d95d2ba59e22f3a9465989e3c7f15a3b68f5ace7a011c",
    "sw15_078b": "d72d1eebd2433a8ec2594ce3c06d864895f837611302fbe4b8da32d82c13d2ef",
    "sw15_090a": "3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371",
    "sw15_090b": "277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8",
    "sw15_091a": "f8a49612a76605918ee1876c7d5b16911c81ad5a3e2c3ced080f019aa879d82e",
    "sw15_091b": "b7baa5cc481c90b2492d3cb0ade81c56fd33735ef0a8d885e965e5388c059853",
}
# Tag clock offset (centiseconds), earliest and latest allowed seconds.
CLOCK = {
    "sw14_119a": (0, 697, 33363), "sw14_119b": (187017, 0, 31572),
    "sw15_061b": (0, 0, 26738), "sw15_061c": (383384, 0, 21743),
    "sw15_078a": (0, 0, 35538), "sw15_078b": (122422, 642, 18930),
    "sw15_090a": (0, 0, 36851), "sw15_090b": (144972, 0, 32423),
    "sw15_091a": (0, 0, 31504), "sw15_091b": (201147, 5373, 29500),
}
DETACH = {"061b": 26830, "078a": 35600, "090b": 32485, "119a": 33470, "119b": 31620}


def check(path, expected):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    if h.hexdigest() != expected:
        raise ValueError(f"unexpected input {path}")


@dataclass
class Run:
    time: np.ndarray
    depth: np.ndarray
    prior: tuple

    def last_depth(self, stamps):
        ii = np.searchsorted(self.time, stamps, side="right") - 1
        if np.any(ii < 0) or np.any(stamps-self.time[ii] > 30*S):
            return None
        d = self.depth[ii]
        return d if np.isfinite(d).all() else None

    def past(self, cut, target):
        n = self.time.searchsorted(cut)
        age = cut-self.time[0]
        if n < 302 or not 10*M <= age <= 60*M+5*S or cut-self.time[n-1] > 15*S:
            return
        end = cut-20*S
        d = self.last_depth(end - np.arange(6)*M)
        if d is None or d[0] < 200:
            return
        sofar = self.depth[:self.time.searchsorted(end, side="right")]
        peak = np.max(sofar[np.isfinite(sofar)])
        if target and (d[0] < .8*peak or d[2]-d[0] >= 50):
            return
        pace = []
        for lag in (4, 3, 2, 1):
            a, b = self.time.searchsorted([cut-lag*M, cut-(lag-1)*M])
            gaps = np.diff(self.time[a:b])
            ordinary = gaps[(gaps >= S//4) & (gaps <= 5*S//2)]
            if len(ordinary) < 10:
                return
            pace.append(np.log(np.median(ordinary)/S))
        m = age/M
        return [m, *(np.maximum(0, m-np.arange(10, 61, 10))), d[0], peak,
                d[0]/peak, *(d[1:]-d[0]), *self.prior, *pace]


def tracks(file, roots):
    assert CLOCK.keys() == MAT.keys()
    check(file, CLICK)
    names = {f'"{tag}"'.encode(): tag for tag in CLOCK}
    obs = defaultdict(dict)
    with file.open("rb") as src:
        next(src)
        for row in src:
            _, tick, name, z = row.split()
            if name not in names:
                continue
            tag = names[name]
            offset, left, right = CLOCK[tag]
            local = round(float(tick)*S)
            if left*S <= local <= right*S:
                obs[tag].setdefault(local+offset*10000, np.nan if z == b"NA" else float(z))
    runs, p = {}, {}
    for tag, sha in MAT.items():
        ts = np.array(sorted(obs[tag]), dtype=np.int64)
        past = []
        runs[tag] = []
        for x in np.split(ts, 1 + np.nonzero(np.diff(ts) >= 480*S)[0]):
            prior = (np.mean(past), 0) if past else (0., 1)
            runs[tag].append(Run(x, np.array([obs[tag][t] for t in x]), prior))
            if len(runs[tag]) >= 2 and len(x) >= 302:
                past.append((x[-1]-x[0])/S)
        name = tag+"prh10.mat"
        path = next(d/name for d in roots if (d/name).is_file())
        check(path, sha)
        data = loadmat(path, variable_names=["fs", "p"], squeeze_me=True)
        assert data["fs"] == 10 and data["p"].ndim == 1
        p[tag] = data["p"].astype(float)
    return runs, p


def copied(a, b, t):
    left, right = t-330*S, t-90*S
    tol = 5*S//2
    aa = a[(a >= left) & (a < right)]
    bb = b[(b >= left-tol) & (b < t)]
    if min(len(aa), len(bb)) < 5:
        return False
    # Match possible start times first, then compare all four gaps.
    starts = aa[:-4]
    lo = bb[:-4].searchsorted(starts-tol)
    hi = bb[:-4].searchsorted(starts+tol, side="right")
    i = np.repeat(np.arange(len(lo)), hi-lo)
    j = lo[i] + np.arange(len(i)) - (np.cumsum(hi-lo)-(hi-lo))[i]
    u = np.diff(aa)[i[:, None]+np.arange(4)]
    v = np.diff(bb)[j[:, None]+np.arange(4)]
    return np.any(np.all((u >= S//4) & (u <= 5*S//2) & (abs(u-v) <= 2000), axis=1))


def on_track(tag, t, trace):
    offset, lo, hi = CLOCK[tag]
    local = t - offset*10000
    start, stop = local - 301*S, local + 600*S
    if start < lo*S or stop > hi*S or stop > (DETACH.get(tag[-4:], 99999)-30)*S:
        return None, "limits"
    if tag.endswith("091a") and stop >= 6432*S:
        if start <= 6443230000:
            return None, "skip"
        local -= 11230000
    if local < 301*S or local+600*S > (len(trace)-1)*(S//10):
        return None, "track"
    i = local//(S//10)
    span = trace[i-3009:i+6001]
    assert len(span) == 9010
    if not np.isfinite(span).all():
        return None, "missing"
    return i, "ok"


@dataclass
class Trigger:
    key: tuple  # B tag, B run, A run
    stamp: int
    index: int
    own: list
    partner: list
    recent: float
    older: float

    @property
    def block(self):
        return self.key[0][5:8].replace("091", "090")


def enroll(runs, p):
    rows, screen, original = [], Counter(), Counter()
    for tag, series in runs.items():
        peer, = [name for name in runs if name[:-1] == tag[:-1] and name != tag]
        others = runs[peer]
        starts = np.array([r.time[0] for r in others])
        for k, b in enumerate(series[1:], 2):
            for m in range(10, 61):
                tick = b.time[0] + m*M
                q = b.time.searchsorted(tick)
                if q == len(b.time):
                    break
                t = b.time[q]
                if t > tick+5*S:
                    continue
                own = b.past(t, True)
                if own is None:
                    continue
                cut = t - 90*S
                j = starts.searchsorted(cut)-1
                if j < 1:
                    continue
                a = others[j]
                head = a.past(cut, False)
                z = b.last_depth(cut-20*S)
                if head is None or z is None or abs(z-head[7]) < 25 or copied(a.time, b.time, t):
                    continue
                # Diagnostic only. Never used in a feature or to exclude a row.
                follow = series[-1].time[-1] >= t+1080*S
                if follow:
                    original[tag[5:8]] += 1
                i, reason = on_track(tag, t, p[tag])
                screen[reason if follow else "short_"+reason] += 1
                if i is not None:
                    rows.append(Trigger((tag, k, j+1), t, i, own,
                                        [*head[:-4], np.mean(head[-4:])],
                                        head[-2]-head[-1], head[-4]-head[-3]))
    print("PA-01 checked click file + 10 pressure files")
    print("parent", sum(original.values()), *sorted(original.items()))
    print("pre-pressure", sum(screen.values()), "kept", len(rows), *sorted(screen.items()))
    assert sum(original.values()) == 340
    assert len(set((r.key[0], r.stamp) for r in rows)) == len(rows)
    blocks = sorted(set(r.block for r in rows))
    supported = len(rows) >= 200 and len(blocks) == 4
    print("block triggers B-runs directions-by-tag")
    for name in blocks:
        part = [r for r in rows if r.block == name]
        tags = Counter(r.key[0][-4:] for r in part)
        nr = len(set(r.key[:2] for r in part))
        both = any(CLOCK[r.key[0]][0] == 0 for r in part) and any(CLOCK[r.key[0]][0] for r in part)
        supported &= len(part) >= 10 and nr >= 2 and both
        print(name, len(part), nr, *sorted(tags.items()))
    print("support", "pass" if supported else "STOP")
    return rows if supported else []


def pressure(trace, i):
    return np.median(trace[i-9:i+1])


def matrices(rows, p):
    own, y = [], []
    for row in rows:
        trace = p[row.key[0]]
        now, d1, d2, d5 = [pressure(trace, row.index-s*10) for s in (0, 60, 120, 300)]
        own.append([*row.own, now, d1-now, d2-now, d5-now])
        y.append(now-pressure(trace, row.index+6000))
    b = np.array(own)
    ctx = np.column_stack((b, [r.partner for r in rows]))
    recent = np.array([r.recent for r in rows])
    older = np.array([r.older for r in rows])
    group = np.array([r.block for r in rows])
    return b, ctx, recent, older, group, np.array(y)


def fit(x, y, group):
    # Each training block has mass one. Penalize only standardized slopes.
    labels, inverse, counts = np.unique(group, return_inverse=True, return_counts=True)
    weight = 1/counts[inverse]
    pred = np.full(y.shape, np.nan)
    slopes = []
    for held in labels:
        train = group != held
        w = weight[train]
        mu = np.average(x[train], axis=0, weights=w)
        sd = np.sqrt(np.average((x[train]-mu)**2, axis=0, weights=w))
        z = (x-mu)/np.maximum(sd, 1e-9)
        ym = np.average(y[train], weights=w)
        zx = z[train].T*w
        coef = np.linalg.solve(zx@z[train] + .1*np.eye(z.shape[1]), zx@(y[train]-ym))
        pred[~train] = ym + z[~train]@coef
        slopes.append(coef[-1])
    assert np.all(np.isfinite(pred))
    return (pred-y)**2, np.array(slopes)


def scores(err, group):
    return np.array([np.mean(err[group == name], axis=0) for name in np.unique(group)])


def gain(a, b):
    return 100*(1-np.mean(b)/np.mean(a))


def fmt(x):
    return " ".join(f"{v:.5f}" for v in x)


def evaluate(rows, p, controls):
    b, ctx, recent, older, group, y = matrices(rows, p)
    models = [b, ctx, np.c_[ctx, recent], np.c_[ctx, older], np.c_[b, recent]]
    results = [fit(x, y, group) for x in models]
    err = np.column_stack([a[0] for a in results])
    slopes = results[2][1]
    losses = scores(err, group)
    mse = losses.mean(axis=0)
    avg = gain(losses[:, 1], losses[:, 2])
    drop = np.array([gain(z[:, 1], z[:, 2]) for z in
                     (np.delete(losses, i, axis=0) for i in range(len(losses)))])
    print("PA-02 models B context recent older B+recent")
    print("MSE", fmt(mse))
    print("RMSE", fmt(np.sqrt(mse)))
    print("block context-MSE recent-MSE gain-percent slope-m-per-SD gain-omit-percent")
    for name, (_, a, q, _, _), sl, leave in zip(np.unique(group), losses, slopes, drop):
        print(name, fmt([a, q, gain(a, q), sl, leave]))
    primary = avg >= 3 and mse[2] < min(mse[0], mse[3]) and min(slopes) > 0 and min(drop) > 0
    print("gain-percent", fmt([avg]), "primary", bool(primary))
    if not controls:
        return

    selected = np.zeros(len(rows), dtype=bool)
    prev = {}
    for i in sorted(range(len(rows)), key=lambda i: rows[i].stamp):
        tag, t = rows[i].key[0], rows[i].stamp
        if tag not in prev or t-prev[tag] >= 600*S:
            selected[i] = True
            prev[tag] = t
    sparse = scores(err[selected], group[selected])
    assert len(sparse) == len(losses)
    thin = gain(sparse[:, 1], sparse[:, 2])
    print("PA-03 spaced counts", *np.unique(group[selected], return_counts=True)[1],
          "gain-percent", fmt([thin]))

    pairs = defaultdict(list)
    for j, row in enumerate(rows):
        pairs[row.key].append(j)
    index = [np.array(pairs[k]) for k in sorted(pairs)]
    assert all(all(rows[u].stamp < rows[v].stamp for u, v in zip(ix, ix[1:])) for ix in index)
    rng = np.random.default_rng(3348600)
    null = []
    for _ in range(199):
        shuffled = recent.copy()
        for ix in index:
            shuffled[ix] = np.roll(recent[ix], rng.integers(len(ix)))
        displaced, _ = fit(np.c_[ctx, shuffled], y, group)
        null.append(gain(losses[:, 1], scores(displaced, group)))
    ge = int(np.sum(np.asarray(null) >= avg))
    tail = (1+ge)/200
    print("rolls pairs", len(pairs), "ge", ge, "of", len(null), "tail", f"{tail:.3f}",
          "min/median/max", fmt([min(null), np.median(null), max(null)]))

    for x in models:
        assert np.max(fit(x, np.full_like(y, 42.), group)[0]) < 1e-18
    planted = 1000*recent
    base, _ = fit(ctx, planted, group)
    augmented, beta = fit(models[2], planted, group)
    positive = gain(scores(base, group), scores(augmented, group))
    ok = positive > 50 and min(beta) > 0
    print("constant pass planted-gain-percent", fmt([positive]), "min-slope", fmt([min(beta)]))
    print("all gates", "pass" if primary and thin > 0 and tail <= .05 and ok else "fail")


if __name__ == "__main__":
    args = sys.argv[1:]
    stage = int(args.pop(0)) if args[0] in ("1", "2", "3") else 3
    runs, p = tracks(Path(args[0]), list(map(Path, args[1:])))
    rows = enroll(runs, p)
    if rows and stage > 1:
        evaluate(rows, p, stage == 3)
