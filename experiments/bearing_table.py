"""BT. Run geometry, scores, checks separately with the original forecast directory."""
from collections import defaultdict
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import contextlib
import io
import sys
import warnings

import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "forecast"))
import forecast as F
import bt_reference as R

HASHES = {
    "forecast.py": "f034d8db6cb2cbc63780dd03dfd0c12d62046cc19411492a399e3a4ab66b26f0",
    "2017-2018.csv.gz": "06729f80ef6c5dec3c45b8c0662bc87da3d5834e38755fcf4b3bafbe293b8acf",
    "2018-2019.csv.gz": "68889e9ddad3e01be00f22817b2ff5504242648e23198a14a9b78940441da73c",
    "2019-2020.csv.gz": "b9ca061b65d40da193212dc7abe95c4c900007457bc58af1634baa7b7b4d91be",
}
KINDS = ("side", "depth", "rate")
DEV, TEST = F.FILES["development"][0], F.FILES["test"][0]
A, P, M, C = "original", "minutes", "tracks", "both"


def verify():
    for file, digest in HASHES.items():
        if sha256((F.HERE / file).read_bytes()).hexdigest() != digest:
            raise ValueError("Check source version and LF endings for " + file)


def window(b, start):
    n = b.shape[1]
    t = np.pad(b, ((0, 0), (2, 2)), constant_values=np.nan)
    x = t[:, 2+start:2+start+n]
    y = t[:, 3+start:3+start+n]
    z = np.where(np.isfinite(x), x, y)
    d = F.turn(np.where(np.isfinite(y), y, z) - z)
    opposed = np.abs(np.abs(d) - 180) <= 1e-12
    return z + np.where(opposed, 0, d / 2), int(opposed.sum())


def median(b):
    vals = np.full(len(b), np.nan)
    wide = tied = 0
    for i, row in enumerate(b):
        x = row[np.isfinite(row)]
        if not len(x):
            continue
        u = np.sort((x - x[0]) % 360)
        gaps = u - np.r_[u[-1] - 360, u[:-1]]
        cuts = np.flatnonzero(gaps.max() - gaps <= 1e-12)
        j = cuts[0]
        vals[i] = x[0] + np.median(np.r_[u[j:], u[:j] + 360])
        tied += int(len(cuts) > 1)
        wide += int(gaps.max() <= 180 + 1e-12)
    return vals, tied, wide


@lru_cache(None)
def data(kind, name):
    v, b, _, rec, site = F.table(kind, name)
    h = F.stamp(rec)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        if kind == "depth":
            v = v - F.usual(v, h, rec, site)[:, None]
        whole = np.nanmean(v, 1)
    return v, b, rec, site, h, whole, F.window(v, -2, -1), F.window(v, 1, 2)


def directions(b, mode, rotation):
    if rotation:
        b = F.turn(b + rotation)
    if mode in (P, C):
        bp, p = window(b, -2)
        bn, q = window(b, 1)
    else:
        bp, bn = F.window(b, -2, -1), F.window(b, 1, 2)
        p = q = 0
    if mode in (M, C):
        mid, ties, wide = median(b)
    else:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            mid = np.nanmedian(b, 1)
        ties = wide = 0
    return bp, bn, mid, (p, q, ties, wide)


def apart(d, rounded):
    a = abs(F.turn(d))
    return (np.round(a, 10) if rounded else a) >= F.APART


def draw(candidates, rng, shared, key):
    if not len(candidates):
        return -1
    if not shared:
        return rng.choice(candidates)
    # One deterministic uniform quantile per forecast and type, shared by variants.
    u = int.from_bytes(sha256(key.encode("utf8")).digest()[:8], "big")
    return candidates[u * len(candidates) // 2**64]


@lru_cache(None)
def cases(kind, names, mode, rotation=0, shared=False, exact=False):
    out = []
    for name in names:
        v, b, rec, site, hour, whole, past, nxt = data(kind, name)
        bp, bn, mid, _ = directions(b, mode, rotation)
        rounded = mode in (C, M) and not exact
        rng = np.random.default_rng(1)
        for s in np.unique(site):
            S = np.flatnonzero((site == s) & np.isfinite(whole))
            for i in S:
                sep = apart(mid[S] - mid[i], rounded)
                here = S[(rec[S] == rec[i]) & (S != i) & sep]
                times = np.flatnonzero(np.isfinite(past[i]) & np.isfinite(nxt[i]))
                if not len(here) or not len(times):
                    continue
                back = hour[i] - hour[S]
                old = S[(back >= F.HOUR[0]) & (back <= F.HOUR[1]) & sep]
                far = S[abs(back) >= 72]
                day = s + rec[i].split(".")[1][:8]
                for m in times:
                    J = here[np.isfinite(past[here, m])]
                    if not len(J):
                        continue
                    key = f"BT03/{kind}/{name}/{rec[i]}/{i}/{m}/"
                    h = draw(old, rng, shared, key + "hour")
                    f = draw(far, rng, shared, key + "far")

                    def see(x, a):
                        if kind == "side":
                            return x * np.cos(np.radians(a - bn[i, m]))
                        return x

                    other = see(past[J, m], bp[J, m])
                    group = np.mean(other)
                    for j, val in zip(J, other):
                        out.append((name, rec[i], day, hour[i], i, m, 1 / len(J), nxt[i, m],
                                    val, group, past[i, m],
                                    see(whole[h], mid[h]) if h >= 0 else np.nan,
                                    see(whole[f], mid[f]) if f >= 0 else np.nan, j, h, f))
    fields = "name rec day hour whale minute share y another group own hour_mate stranger j h f"
    return {k: np.array(x) for k, x in zip(fields.split(), zip(*out))}


def ids(c):
    out = {(name, i, m, j): z for z, (name, i, m, j) in
           enumerate(zip(c["name"], c["whale"], c["minute"], c["j"]))}
    assert len(out) == len(c["y"])
    return out


def overlap(x, y):
    a, c = ids(x), ids(y)
    keys = sorted(a.keys() & c.keys())
    return np.array([a[k] for k in keys]), np.array([c[k] for k in keys])


def equal(x, y):
    for col, v in x.items():
        if v.dtype.kind == "f":
            np.testing.assert_allclose(v, y[col], rtol=0, atol=1e-9, equal_nan=True, err_msg=col)
        else:
            np.testing.assert_array_equal(v, y[col], err_msg=col)


def geometry():
    print("kind season tracks valid changed_mid changed_bp changed_bn antipodal_bp bn ties wide",
          "original both lost gained changed_another sign_flips threshold_links")
    for kind in KINDS:
        for name in DEV + TEST:
            _, b, rec, site, _, _, past, nxt = data(kind, name)
            a = directions(b, A, 0)
            bp, bn, mid, desc = directions(b, C, 0)
            assert R.check(b, bp, bn, mid)
            x, y = (cases(kind, (name,), mode) for mode in (A, C))
            equal(F.cases(kind, (name,)), x)
            for shift in (90, 180):
                dirs = directions(b, C, shift)
                for old, new in zip((bp, bn, mid), dirs):
                    assert np.array_equal(np.isfinite(new), np.isfinite(old))
                    assert np.nanmax(abs(F.turn(new - shift - old))) < 1e-8
                equal(y, cases(kind, (name,), C, shift))
            groups = defaultdict(list)
            for i, r in enumerate(rec):
                groups[(site[i], r)].append(i)
            keys = set()
            for group in groups.values():
                if len(group) >= 2:
                    for i, m, j in R.keys(mid[group], past[group], nxt[group], rec[group]):
                        keys.add((name, group[i], m, group[j]))
            assert keys == set(ids(y))
            l, r = overlap(x, y)
            u, v = x["another"][l], y["another"][r]
            changed = [int((abs(F.turn(a[k] - z)) > 1e-8).sum())
                       for k, z in ((2, mid), (0, bp), (1, bn))]
            threshold = len(set(ids(y)) ^ set(ids(cases(kind, (name,), C, exact=True))))
            print(kind, name, len(mid), np.isfinite(mid).sum(), *changed, *desc,
                  len(x["y"]), len(y["y"]), len(x["y"])-len(l), len(y["y"])-len(r),
                  (abs(u-v) > 1e-8).sum(), (u*v < 0).sum(), threshold)
    print("original columns, independent masks/directions/rosters and rotations passed")


if __name__ == "__main__":
    verify()
    if sys.argv[1] == "geometry":
        geometry()


LABELS = ("another", "group", "own", "joint", "hour", "far", "added")
CUTS = dict(side=9., depth=8.8, rate=5.1)
INDEX = {0: "recording", 1: "forecast", 2: "day"}


def subset(c, idx):
    return {k: v[idx] for k, v in c.items()}


def predict(train, test):
    betas = [F.fit(train, who, F.weights(train)) for who in F.WHO]
    return [F.design(test, who) @ beta for who, beta in zip(F.WHO, betas)]


def value(c, pred, col, how="recording", season=None):
    idx = slice(None) if season is None else c["name"] == season
    result = subset(c, idx)
    w = F.weights(result, how)
    a = pred[3 if col == 6 else col][idx]
    b = pred[2][idx] if col == 6 else np.zeros(len(a))
    s = F.skill(result, a, w, other=b if col == 6 else None)
    valid = np.isfinite(a) & np.isfinite(b)
    day = result["day"][valid]
    y = result["y"][valid]
    gain = w[valid] * ((y-b[valid])**2 - (y-a[valid])**2)
    total = w[valid] * y**2
    days, index = np.unique(day, return_inverse=True)
    vec = np.array([np.bincount(index, v) for v in (gain, total)]).T
    assert np.isclose(s[0], gain.sum()/total.sum(), atol=1e-12)
    return s, dict(zip(days, vec))


def paired(l, r):
    dates = sorted(set(l) | set(r))
    v = np.array([[s.get(d, np.zeros(2)) for d in dates] for s in (l, r)])
    draw = np.random.default_rng(0).integers(len(dates), size=(4000, len(dates)))

    def delta(t):
        return 100 * (t[1, ..., 0]/t[1, ..., 1] - t[0, ..., 0]/t[0, ..., 1])

    avg = v.sum(axis=1)
    draws = delta(v[:, draw, :].sum(2))
    return delta(avg), np.percentile(draws, [2.5, 97.5]), delta(avg[:, None, :] - v)


def triple(s):
    return " ".join(f"{n:+.5f}" for n in [100*s[0], *(100*s[1])])


def printed(kind, c, pred):
    target = (F.HERE / "test.txt").read_text(encoding="utf-8").splitlines()
    title = dict(side="SIDEWAYS SPEED", depth="DEPTH", rate="SPEED UP OR DOWN")[kind]
    k = target.index(next(line for line in target if line.startswith(title + " coefficients")))
    saved = []
    for line in target[k+1:]:
        if not line.startswith(" "):
            break
        if " forecasts," in line:
            saved.append(line.strip())
    printed_rows = io.StringIO()
    with contextlib.redirect_stdout(printed_rows):
        for how in INDEX.values():
            for col in range(7) if how == "recording" else (0, 6):
                label = F.WHO[col] if col < 6 else "what another whale adds to its own"
                F.say(label, value(c, pred, col, how)[0])
        for name in TEST:
            F.say("another whale, " + name, value(c, pred, 0, season=name)[0])
    actual = [line.strip() for line in printed_rows.getvalue().splitlines()]
    if saved != actual:
        raise ValueError((len(saved), len(actual), [(a,b) for a,b in zip(saved,actual) if a!=b][:2]))
    print(kind, "reproduced", len(saved), "printed held rows")


def plant(kind, c):
    # The original one-fifth decision benchmark is itself estimated on development.
    week = np.array([f"{a} {int(h // 168)}" for a, h in zip(c["name"], c["hour"])])
    good = np.isfinite(c["another"] + c["own"])
    d = subset(c, good)
    d["y"] = d["y"] + .2 * (d["another"] - d["own"])
    pred = {}
    for col in (2, 3):
        who = F.WHO[col]
        g = np.full(len(d["y"]), np.nan)
        for w in np.unique(week[good]):
            test = week[good] == w
            tr = subset(d, ~test)
            g[test] = F.design(d, who)[test] @ F.fit(tr, who, F.weights(tr))
        pred[col] = g
    return value(d, pred, 6)[0]


def scores():
    for kind in KINDS:
        for names in (DEV, TEST):
            equal(F.cases(kind, names), cases(kind, names, A))
        tr, c = (cases(kind, names, A) for names in (DEV, TEST))
        printed(kind, c, predict(tr, c))
    print("kind weighting source | A [95%] N | C [95%] N | delta [paired 95%] pp | CI_class_change")
    for kind in KINDS:
        saved = {}
        for mode in (A, P, M, C):
            tr, c = (cases(kind, names, mode) for names in (DEV, TEST))
            guess = predict(tr, c)
            saved[mode] = c, guess
            if mode == C:
                for rotation in (90, 180):
                    a, b = (cases(kind, names, mode, rotation) for names in (DEV, TEST))
                    equal(tr, a)
                    equal(c, b)
                    np.testing.assert_allclose(guess, predict(a, b), atol=1e-9, rtol=0)
            bs = plant(kind, tr)
            if mode == A:
                assert round(bs[0]*100, 1) == CUTS[kind]
            alone = value(c, guess, 0)[0]
            added = value(c, guess, 6)[0]
            print(kind, mode, "another", triple(alone), "added", triple(added),
                  "plant20", triple(bs), "tells", bool(alone[1][0] > 0),
                  "below20", bool(added[1][1] < bs[0]))
        tasks = [(how, col, None) for how in INDEX.values()
                 for col in (range(7) if how == "recording" else (0, 6))]
        for how, col, season in tasks + [("recording", 0, s) for s in TEST]:
            (a, old), (b, new) = (value(*saved[m], col, how, season) for m in (A, C))
            diff, ci, _ = paired(old, new)
            status = lambda s: (s[1][0] > 0, s[1][1] < 0)
            assert abs(diff-100*(b[0]-a[0])) < 1e-9
            print(kind, season or how, LABELS[col], triple(a), a[2], triple(b), b[2],
                  f"{diff:+.5f} {ci[0]:+.5f} {ci[1]:+.5f}", status(a) != status(b))
    print("rotated held and development tables and all predictions agree")


if __name__ == "__main__" and sys.argv[1] == "scores":
    scores()


def fixtures():
    toy = np.full((4, 30), np.nan)
    toy[0, :2] = (179, -179)
    toy[1, 3:5] = (159, 161)
    toy[2] = -170
    toy[3, :2] = (0, 180)
    bp, bn, mid, _ = directions(toy, C, 0)
    assert R.check(toy, bp, bn, mid)
    assert abs(F.turn(mid[0] - 180)) < 1e-10
    assert np.isclose(bp[1, 5], 160) and np.isclose(bn[1, 2], 160)
    assert np.isclose(bp[3, 2], 0)
    assert np.isclose(abs(F.turn(mid[0] - mid[1])), 20)
    assert apart(mid[0] - mid[1], True) and not apart(mid[0] - mid[2], True)
    assert np.isclose(np.cos(np.radians(bp[0, 2] - bn[1, 2])), 0.9396926207859084)
    ordinary = directions(toy, A, 0)
    assert np.isclose(np.cos(np.radians(ordinary[0][0, 2] - bn[1, 2])), -0.9396926207859084)
    assert mid[2] == -170 and np.all(bp[2, 1:] == -170) and np.all(bn[2, :-1] == -170)
    print("seam, finite pair, repeated direction, antipodes, projection and threshold passed")


def common(x, y):
    pair = []
    for z, idx in zip((x, y), overlap(x, y)):
        d = subset(z, idx)
        group = defaultdict(list)
        for k, target in enumerate(zip(d["name"], d["whale"], d["minute"])):
            group[target].append(k)
        for rows in group.values():
            d["share"][rows] = 1 / len(rows)
            d["group"][rows] = d["another"][rows].mean()
        pair.append(d)
    for col in ("name", "rec", "whale", "minute", "j", "share", "y", "own"):
        np.testing.assert_array_equal(pair[0][col], pair[1][col])
    return pair


def compare(x, y, col):
    (a, left), (b, right) = [value(*u, col) for u in (x, y)]
    d, ci, leave = paired(left, right)
    print(LABELS[col], a[2], b[2], triple(a), triple(b),
          f"change {d:+.5f} [{ci[0]:+.5f}, {ci[1]:+.5f}]",
          f"omit_day {leave.min():+.5f} {leave.max():+.5f}")


def checks():
    fixtures()
    for kind in KINDS:
        print(kind)
        for shared in (False, True):
            tr, te = ([cases(kind, split, m, shared=shared) for m in (A, C)] for split in (DEV, TEST))
            if not shared:
                comp = [(t, predict(r, t)) for r, t in zip(tr, te)]
                print("native main and added")
                for col in (0, 6):
                    compare(*comp, col)
                same_train, same_test = common(*tr), common(*te)
                print("common links development", len(same_train[0]["y"]), "held", len(same_test[0]["y"]))
                comp = [(t, predict(r, t)) for r, t in zip(same_train, same_test)]
                for col in (0, 6):
                    compare(*comp, col)
            comp = [(t, predict(r, t)) for r, t in zip(tr, te)]
            print("controls", "keyed" if shared else "native", "different sources on common links")
            for d1, d2 in (tr, te):
                i, j = overlap(d1, d2)
                print(len(i), "hour", (d1["h"][i] != d2["h"][j]).sum(),
                      "far", (d1["f"][i] != d2["f"][j]).sum())
                if shared:
                    assert np.array_equal(d1["f"][i], d2["f"][j])
            for col in (4, 5):
                compare(*comp, col)


if __name__ == "__main__" and sys.argv[1] == "checks":
    checks()
