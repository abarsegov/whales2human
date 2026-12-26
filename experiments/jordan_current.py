"""R13, Jordan Basin independent drift and shared-water checks. See jordan-current.md."""
import csv
from collections import defaultdict
from datetime import date
import gzip
import hashlib
from pathlib import Path
import sys
from types import ModuleType, SimpleNamespace

import numpy as np

TRACKS = {
    "inner": "43da6c1774b821b1cb6fa86f69531dfb85f053c60ff5d7c90a94ec5156e5d221",
    "course": "d68fa9327ff58471a70b4d43bb29fe94779dd5e9728674c5c5dc05199041cb7a",
    "again": "3e1404676c9a92e0b842f346b5a0be5c0c317e63e65caceb3f26dc8c67cfa065",
    "third": "23c94a1c56c89dac2f16a80880d654e05a21346332d7f1a9d69092135db6e289",
}
FLOW = "631bed71cc823ffcdbb733f0e60e0975ea0d4defe06bc4d8cdebd5b2f011a44b"
N, SEED, BATCH = 12000, 261226, 120
DEG = 60 * 180 / np.pi


def checked(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Input changed: {path}")
    with gzip.open(path, "rt", encoding="utf-8") as f:
        yield from csv.DictReader(f)


def line(points, first, last):
    t, y = np.array([(t, y) for t, y in points if first <= t <= last]).T
    if len(t) < 4:
        return None
    x = (t - t.mean()) / 60
    ss = np.sum(x**2)
    slope = np.sum(x * (y - y.mean())) / ss
    s2 = np.sum((y - y.mean() - slope*x)**2) / (len(t)-2)
    return y.mean(), slope, np.sqrt(2 * max(s2, .0025) / ss)


def pairs(root):
    records = {}
    for source, digest in TRACKS.items():
        tracks = defaultdict(lambda: defaultdict(list))
        for r in checked(root / "aeon" / (source + "-tracks.csv.gz"), digest):
            name, d = r["recording"], r["station_day"]
            if int(r["tilt"]) == 0 and d[:5] in ("aeon2", "aeon3", "aeon4", "aeon5"):
                tracks[name, d][int(r["whale"])].append((float(r["second"]), float(r["bearing"])))
        records.update(tracks)
    rows = []
    for key, tracks in records.items():
        for i, (u, a) in enumerate(tracks.items()):
            assert all(x[0] < y[0] for x, y in zip(a, a[1:]))
            for v, b in list(tracks.items())[:i]:
                first, last = max(a[0][0], b[0][0]), min(a[-1][0], b[-1][0])
                if last - first < 120:
                    continue
                p, q = line(a, first, last), line(b, first, last)
                if p and q:
                    gap = (p[0] - q[0] + 180) % 360 - 180
                    if abs(gap) >= 12:
                        rows.append((key, (u, v), np.cos(np.deg2rad(gap)), p, q))
    return rows


def reference(root, rows):
    # Bare import placeholder only for lander's unused audio extraction functions.
    sys.modules["lander"] = ModuleType("lander")
    sys.path.insert(0, str((root / "gulf-water").resolve()))
    import carry
    author = carry.Pairs(carry.INSIDE)
    assert len(rows) == len(author.rows)
    for (key, _, c, a, b), (k, co, p, q, _) in zip(rows, author.rows):
        assert key == k
        np.testing.assert_allclose([c, *a, *b], [co, *p, *q], rtol=0, atol=1e-9)
    print("Source pair order, geometry, slopes and errors agree within 1e-9:", len(rows))


def ids(keys):
    index = {}
    return np.array([index.setdefault(k, len(index)) for k in keys], dtype=int)


def day(d):
    return date.fromisoformat(d[-8:])


def make(rows, verbose=False):
    all_obs = np.array([r[2] * np.prod(np.clip(np.array([r[3], r[4]])[:, 1] /
                                             np.array([r[3], r[4]])[:, 2], -3, 3)) for r in rows])
    pooled = all_obs.sum() / np.abs(all_obs).sum()
    assert len(rows) == 472 and round(pooled, 3) == .295
    rows = [r for r in rows if r[0][1].startswith("aeon4")]
    assert len(rows) == 363
    rec_keys = list(dict.fromkeys(r[0] for r in rows))
    days = sorted({d for _, d in rec_keys})
    runs, names, prev = {}, [], None
    for d in days:
        if prev is None or prev[:-8] != d[:-8] or (day(d)-day(prev)).days > 1:
            names.append(d)
        runs[d] = len(names)-1
        prev = d
    rec = ids(r[0] for r in rows)
    dep = ids(d[:-8] for _, d in rec_keys)
    block = np.array([runs[d] for _, d in rec_keys])
    run = block[rec]
    track = ids((k, t) for k, ts, *_ in rows for t in ts)
    g, rate, se = np.array([val for r in rows for val in r[3:]]).T
    c = np.array([r[2] for r in rows])
    z = np.clip(rate / se, -3, 3)
    y = c * z[::2] * z[1::2]
    a, b = np.bincount(run, y), np.bincount(run, abs(y))
    assert np.all(b > 0)
    obs = a.sum()/b.sum()
    quartiles = np.percentile(abs(rate), [25, 50, 75])
    if verbose:
        print(f"Interior {len(all_obs)} {pooled:+.8f} Jordan {len(y)} {obs:+.8f}")
        uses = np.bincount(track)
        print("deployments, runs, scored dates, recordings, different local tracks, reused, max uses",
              len(set(dep)), len(names), len(days), len(rec_keys), len(uses), sum(uses > 1), max(uses))
        print("absolute slope quartiles", fmt(quartiles))
        print(f"effective by weight {b.sum()**2/(b@b):.4f} largest {names[b.argmax()]} {b.max()/b.sum():.4%}")
        print("run-start,dates,pairs,weight,observed,without")
        for j, name in enumerate(names):
            print(f"{name},{list(runs.values()).count(j)},{sum(run==j)},{b[j]/b.sum():.6f},"
                  f"{a[j]/b[j]:+.6f},{(a.sum()-a[j])/(b.sum()-b[j]):+.6f}")
    return SimpleNamespace(**{k: v for k, v in locals().items()
                              if k in "rec dep block run track g rate se c z a b obs quartiles names rec_keys".split()})


def fmt(x):
    return " ".join(f"{v:.6f}" for v in x)


def project(east, north, b):
    return north * np.cos(b) - east * np.sin(b)


def flow(p, path):
    moments = []
    for row in checked(path, FLOW):
        if row["place"] == "jordan":
            dt = date.fromisoformat(row["time"][:10])
            assert dt.year == 2025 or row["time"] == "2024-12-31T21"
            moments.append([dt.timetuple().tm_yday] +
                           [float(row[k + "_" + v]) for k in ("mean", "top") for v in ("east", "north")])
    table = np.asarray(moments)
    assert len(table) == 734 and np.isfinite(table).all()
    print("Jordan water moments", len(table))

    def near(dates):
        doy = np.array([day(d).timetuple().tm_yday for d in dates])
        eligible = abs((table[:, 0] - doy[:, None] + 182) % 365 - 182) <= 45
        print("eligible 2024 boundary draws (pools)", int(eligible[:, table[:, 0] == 366].sum()))
        n = eligible.sum(1)
        assert min(n) > 0
        return np.argsort(~eligible, kind="stable"), n

    return table[:, 1:], near(d for _, d in p.rec_keys), near(p.names)


def draw_water(rng, table, near):
    ix, n = near
    k = rng.integers(n, size=(BATCH, len(n)))
    return table[ix[np.arange(len(n)), k]]


def summarize(p, scores, boot, omit):
    """One world per row. Keep graph and realized tracks intact in each sampled block."""
    order = np.argsort(p.run, kind="stable")
    start = np.r_[0, np.flatnonzero(np.diff(p.run[order])) + 1]
    x = scores[:, order]
    a, b = [np.add.reduceat(v, start, axis=1) for v in (x, abs(x))]

    def ratio(m):
        return np.sum(a * m, axis=1) / np.sum(b * m, axis=1)

    return np.column_stack([a.sum(1)/b.sum(1), ratio(boot), ratio(omit)])


def signs(v):
    return np.where(v < 0, -1., 1.)


def worlds(p, path):
    rng = np.random.default_rng(SEED)
    table, rec_near, run_near = flow(p, path)
    beta = np.radians(p.g)
    ids_rec = np.repeat(p.rec, 2)
    dep = p.dep[ids_rec]
    ntrack, nleg, nrec = p.track.max()+1, len(p.g), len(p.rec_keys)
    runs = len(p.b)
    kept = np.delete(np.arange(runs), p.b.argmax())
    estimates, sample = defaultdict(list), defaultdict(list)
    observed = []
    assert N % BATCH == 0
    unit = np.array([0, np.pi/2, np.pi])
    np.testing.assert_allclose(project(0., 1., unit), [1, 0, -1], atol=1e-15)
    np.testing.assert_allclose(project(1., 0., unit), [0, -1, 0], atol=1e-15)
    assert np.isclose(DEG * project(0., 1., 0.)/1000, 3.43774677)
    assert (p.se > 0).all()

    def angles(n):
        return rng.uniform(0, 2*np.pi, size=(BATCH, n))

    def ratio(m):
        return (m @ p.a)/(m @ p.b)

    def accumulate(key, z):
        y = p.c * z[:, ::2] * z[:, 1::2]
        estimates[key].append(summarize(p, y, boot, omit))

    for _ in range(N//BATCH):
        boot = rng.multinomial(runs, np.full(runs, 1/runs), size=BATCH)
        omit = np.zeros_like(boot)
        omit[:, kept] = rng.multinomial(runs-1, np.full(runs-1, 1/(runs-1)), size=BATCH)
        observed.append(np.column_stack((ratio(boot), ratio(omit))))
        q = beta + angles(p.dep.max()+1)[:, dep]
        heading = angles(ntrack)[:, p.track]
        rel = np.sin(heading-q)
        error = rng.normal(size=(BATCH, ntrack))[:, p.track]
        width = np.exp(.6*rng.normal(size=(BATCH, ntrack)))[:, p.track]
        v = draw_water(rng, table, rec_near)
        w = draw_water(rng, table, run_near)
        mean = project(v[:, ids_rec, 0], v[:, ids_rec, 1], q)
        top = project(v[:, ids_rec, 2], v[:, ids_rec, 3], q)
        persistent = project(w[:, p.block[ids_rec], 2], w[:, p.block[ids_rec], 3], q)

        def case(key, speed, water, r0=8000, swim=rel, err=error, scale=width):
            velocity = swim*speed + water
            distance = np.clip(r0*scale, 300, 10000)
            rate = DEG * velocity/distance + err*p.se
            accumulate(key + "-F", np.clip(rate/p.se, -3, 3))
            accumulate(key + "-S", signs(velocity)*abs(p.z))
            # Retain the full distribution of per-world quartiles, not raw synthetic tracks.
            sample[key + "-F"].append(np.percentile(abs(rate), [25, 50, 75], axis=1).T)

        case("still", 1, 0)
        case("mean", 1, mean)
        case("mean1.5", 1, 1.5*mean)
        case("top", 1, top)
        case("top1.5", 1, 1.5*top)
        case("slow0.6", .6, 1.5*top, 4800)
        case("slow0.3", .3, 1.5*top, 2400)
        case("near2km", 1, 1.5*top, 2000, scale=1.)
        case("oneFlowRun", 1, 1.5*persistent)
        case("newTrackLeg", 1, 1.5*top, swim=np.sin(angles(nleg)-q),
             err=rng.normal(size=error.shape), scale=np.exp(.6*rng.normal(size=width.shape)))
        case("sameCourse", 1, 0, swim=np.sin(angles(nrec)[:, ids_rec]-q))

    scores = {k: np.concatenate(v) for k, v in estimates.items()}
    assert all(np.isfinite(x).all() and (abs(x) <= 1+1e-12).all() for x in scores.values())
    np.testing.assert_array_equal(scores["top1.5-S"], scores["near2km-S"])
    return scores, np.concatenate(observed), {k: np.median(np.concatenate(v), axis=0) for k, v in sample.items()}


def simulate(p, path):
    scores, obs, q = worlds(p, path)
    print("worlds", N, "seed", SEED)
    print("observed bootstrap, observed without heaviest, central 95%")
    print(fmt(np.percentile(obs, [2.5, 97.5], axis=0).T.flatten()))
    print("key mean lo hi fixed unweightedSimVsBoot paired pairedSE omit omitSE deltaLo deltaHi "
          "simQ25 simQ50 simQ75 fit")
    for k, (fixed, both, omit) in ((name, val.T) for name, val in scores.items()):
        delta = obs[:, 0] - both
        a, b = (delta <= 0).mean(), (obs[:, 1] <= omit).mean()

        def mc(rate):
            return np.sqrt(rate * (1-rate) / N)

        vals = [fixed.mean(), *np.percentile(fixed, [2.5, 97.5]), (fixed >= p.obs).mean(),
                (fixed >= obs[:, 0]).mean(), a, mc(a), b, mc(b), *np.percentile(delta, [2.5, 97.5])]
        extra = "- - - -"
        if k in q:
            fits = np.all(abs(q[k]/p.quartiles - 1) <= .25)
            extra = fmt(q[k]) + (" yes" if fits else " no")
        print(k, fmt(vals), extra)
    good = all(abs(scores["still-"+s][:, 0].mean()) < .01 and
               scores["sameCourse-"+s][:, 0].mean() > .15 for s in ("F", "S"))
    print("control gates", "passed" if good else "failed")


def main():
    root = Path(sys.argv[2])
    rows = pairs(root)
    if sys.argv[1] == "reference":
        reference(root, rows)
    elif sys.argv[1] == "read":
        make(rows, True)
    elif sys.argv[1] == "water":
        simulate(make(rows), Path(sys.argv[3]))
    else:
        raise SystemExit("read ROOT | reference ROOT | water ROOT CURRENTS")


if __name__ == "__main__":
    main()
