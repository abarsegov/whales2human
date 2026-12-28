"""How far away and how fast are the whales at Clayoquot Slope? From the echo of their clicks off the surface.

    python3 distance.py look TABLE.csv.gz WORK [WORK ...]      WORK of ../pacific-boxes/together.py track, with its clicks. Writes a line for every track
    python3 distance.py speed TRACKS.csv.gz TABLE.csv.gz CURRENT
    python3 distance.py made TRACKS.csv.gz TABLE.csv.gz CURRENT
    python3 distance.py vote CURRENT TRACKS.csv.gz TABLE.csv.gz [TRACKS.csv.gz TABLE.csv.gz ...]      measure 3 of plan.md

A click comes in twice: straight, and off the surface, later and from higher up. The two heights and the delay give depth and distance. Rays bend, because sound is faster in deeper water
here, so they are traced through a sound speed profile: temperatures and salinities typical of this sea in this program, not measured on the day. `speed` tries others too.
Tracks without an echo have a distance from the height of the click alone, for a whale as deep as those with an echo."""
import csv
import gzip
import pickle
import sys
from pathlib import Path

import numpy as np

import lone
import together as T
from together import L, far
import archive as A
import box
import water
import beyond as B

DEEP, STEP = 1314.0, 2.0                                                     # m
Z = np.arange(0, DEEP + 400, STEP)
SEA = dict(z=[0, 50, 100, 200, 400, 600, 800, 1000, 1300, 1800], t=[10.5, 9.0, 8.0, 7.0, 5.4, 4.4, 3.8, 3.3, 2.7, 2.1], s=[32.3, 32.6, 33.2, 33.8, 34.05, 34.2, 34.3, 34.38, 34.46, 34.58])
KM = np.arange(0.5, 30.01, 0.1)
DEPTHS = np.arange(100, 1300, 25.0)


def sound(warmer=0.0):
    """speed of sound (Medwin). warmer: degrees added at the surface, less and less down to 1,000 m"""
    t = np.interp(Z, SEA["z"], SEA["t"]) + warmer * np.clip(1 - Z / 1000, 0, 1)
    s = np.interp(Z, SEA["z"], SEA["s"])
    return 1449.2 + 4.6 * t - 0.055 * t ** 2 + 0.00029 * t ** 3 + (1.34 - 0.010 * t) * (s - 35) + 0.016 * Z


def fan(c):
    """for rays that reach the recorder from `up` degrees: way along the ground and time from every depth, straight and off the surface.
    A ray from below the horizon went down past the recorder first and was bent up again, over deeper ground"""
    up = np.r_[np.arange(-3, 12, 0.05) + 0.025, np.arange(12, 80, 0.25)]
    k = int(DEEP / STEP)
    p = np.cos(np.radians(up)) / c[k]
    cm = (c[:k] + c[1:k + 1])[None] / 2
    q = 1 - (p[:, None] * cm) ** 2
    ok = np.cumprod((q > 0)[:, ::-1], 1)[:, ::-1].astype(bool)               # a ray that has turned back gets no higher
    q = np.sqrt(np.where(ok, q, np.nan))
    x, t = STEP * p[:, None] * cm / q, STEP / (cm * q)
    X, S = np.cumsum(x[:, ::-1], 1)[:, ::-1], np.cumsum(t[:, ::-1], 1)[:, ::-1]      # from depth i * STEP to the recorder
    g = (np.interp(DEEP + 300, Z, c) - c[k]) / 300
    low = np.radians(np.maximum(-up, 0))
    X, S = X + (2 * c[k] / g * np.tan(low))[:, None], S + (2 / g * np.arctanh(np.sin(low)))[:, None]
    X2, S2 = X[:, :1] + np.cumsum(x, 1), S[:, :1] + np.cumsum(t, 1)                  # off the surface, from depth (i + 1) * STEP
    return up, X, S, X2, S2


def tables(c):
    """height of the click, height of the echo and delay for every depth and distance"""
    up, X, S, X2, S2 = fan(c)
    e1, e2, lag = (np.full((len(DEPTHS), len(KM)), np.nan) for _ in range(3))
    for n, d in enumerate(DEPTHS):
        i = int(d / STEP)
        for y, (x, t), e in ((0, (X[:, i], S[:, i]), e1), (1, (X2[:, i - 1], S2[:, i - 1]), e2)):
            m = np.isfinite(x)
            o = np.argsort(x[m])
            e[n] = np.interp(KM * 1000, x[m][o], up[m][o], left=np.nan, right=np.nan)
            lag[n] = np.interp(KM * 1000, x[m][o], t[m][o], left=np.nan, right=np.nan) - (lag[n] if y else 0)
            if not y:
                lag[n] = np.interp(KM * 1000, x[m][o], t[m][o], left=np.nan, right=np.nan)
    return e1, e2, lag


def fit(tab, a, b, late):
    """depth, distance in km, misfit (sum of three squares) for one track. Heights are good to about half a degree, delays to 5 ms"""
    m = ((tab[0] - a) / 0.5) ** 2 + ((tab[1] - b) / 0.5) ** 2 + ((tab[2] - late) / 0.005) ** 2
    if not np.isfinite(m).any():
        return np.nan, np.nan, np.nan
    i, j = np.unravel_index(np.nanargmin(m), m.shape)
    return DEPTHS[i], KM[j], m[i, j]


def look(table, *works):
    out = []
    for work in map(Path, works):
        r = pickle.load(open(work / "together.pkl", "rb"))
        box.use(A.PLACES[r["place"]])
        parts, cal = dict(T.blocks(work)), r["cal"]
        for stamp, whales in r["files"].items():
            d = T.rows(parts[stamp])
            d = d[d[:, 8] < far.KHZ]
            got, pairs = L.whales(d, cal, DEEP, snr=box.SNR)
            d, u = L.directions(d, cal, box.SNR)
            t, az, el = d[:, 0], far.turn(box.bearing(u, cal["up"])), np.degrees(np.arcsin(np.clip(u @ cal["up"], -1, 1)))
            at = {x.tobytes(): n for n, x in enumerate(u)}
            hit = np.array([at[x.tobytes()] for x in pairs["direct"]], int) if pairs else np.zeros(0, int)
            high = np.degrees(np.arcsin(np.clip(pairs["echo"] @ cal["up"], -1, 1))) if len(hit) else np.zeros(0)
            for i, w in enumerate(whales):
                on = lambda k: (t[k] > w[0, 0] - 30) & (t[k] < w[-1, 0] + 30) & (abs(far.turn(az[k] - np.interp(t[k], w[:, 0], w[:, 1]))) < T.HALF)
                m, e = on(np.arange(len(t))), on(hit) if len(hit) else np.zeros(0, bool)
                row = [T.name(r["place"], stamp)[0], i, m.sum(), f"{np.median(el[m]):.2f}" if m.any() else "", e.sum()]
                if e.sum() >= 8:
                    late = pairs["delay"][e]
                    keep = abs(late - np.median(late)) < 0.03
                    row += [f"{np.median(el[hit[e]][keep]):.2f}", f"{np.median(high[e][keep]):.2f}", f"{np.median(late[keep]):.4f}", keep.sum()]
                out.append(row + [""] * (9 - len(row)))
    with gzip.open(table, "wt", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("recording,whale,clicks,height,with_echo,height_of_these,height_of_echo,delay,agree".split(","))
        w.writerows(out)


def ranges(rows, tab, depth):
    """distance in km from the height of the click alone, for a whale at this depth"""
    e = tab[0][np.argmin(abs(DEPTHS - depth))]
    m = np.isfinite(e)
    o = np.argsort(e[m])
    return np.interp(rows, e[m][o], KM[m][o])


def own(way, run, reps=2000, seed=1):
    """middle, with 95% from drawing runs of dates again"""
    of = [np.flatnonzero(run == k) for k in np.unique(run)]
    rng = np.random.default_rng(seed)
    q = [np.median(way[np.concatenate([of[k] for k in rng.integers(len(of), size=len(of))])]) for _ in range(reps)]
    return np.median(way), *np.percentile(q, [2.5, 97.5])


SPEEDS = np.r_[0, np.geomspace(0.05, 3, 40)]


def swim(k, err, R, cur, run, reps=400, sims=40, seed=2):
    """The own speed that gives drifts as large as those heard, if every way is as likely as another: made-up whales with the same distances, errors of the drift and current.
    Single whales differ from it by a factor of 1.65 up or down (one standard deviation). With 95% from drawing runs of dates again"""
    rng, m = np.random.default_rng(seed), np.isfinite(cur)
    k, err, R, cur, run = k[m], err[m], R[m], cur[m], run[m]
    one = np.sin(rng.uniform(0, 2 * np.pi, (sims, len(k)))) * np.exp(rng.normal(0, 0.5, (sims, len(k))))
    noise, unit = rng.normal(0, 1, (sims, len(k))) * err, np.degrees(1) * 60 / (R * 1000)
    made = np.array([abs((v * one + cur) * unit + noise) * R for v in SPEEDS])       # speed, try, track. Times R, so that far whales do not weigh less
    heard, of = abs(k) * R, [np.flatnonzero(run == q) for q in np.unique(run)]

    def ask(i):
        y = np.median(made[:, :, i].reshape(len(SPEEDS), -1), 1)
        return float(np.interp(np.median(heard[i]), np.maximum.accumulate(y), SPEEDS))
    q = [ask(np.concatenate([of[j] for j in rng.integers(len(of), size=len(of))])) for _ in range(reps)]
    return ask(np.arange(len(k))), *np.percentile(q, [2.5, 97.5])


def speed(tracks, table, folder):
    H = {(r["recording"], int(r["whale"])): r for r in csv.DictReader(gzip.open(table, "rt"))}
    now, every = water.current(folder), {x[0]: x for x in lone.every([tracks])}
    seas = {"typical sea": tables(sound()), "surface 3 degrees warmer": tables(sound(3)), "surface 3 degrees colder": tables(sound(-3)), "straight rays": tables(np.full(len(Z), 1480.0) + 1e-6 * Z)}
    E = [(k, *(float(r[c]) for c in ("height_of_these", "height_of_echo", "delay"))) for k, r in H.items() if r["delay"] and k in every]
    print(f"{len(E)} of {len(every)} tracks have at least 8 clicks with their echo")
    for name, tab in seas.items():
        f = np.array([fit(tab, a, b, d) for _, a, b, d in E])
        ok = f[:, 2] < 12
        print(f"{name}: {ok.sum()} fit. Depth in the middle {np.median(f[ok, 0]):.0f} m (80% {np.percentile(f[ok, 0], 10):.0f} to {np.percentile(f[ok, 0], 90):.0f}), distance {np.median(f[ok, 1]):.1f} km (80% {np.percentile(f[ok, 1], 10):.1f} to {np.percentile(f[ok, 1], 90):.1f}), misfit {np.median(f[ok, 2]):.1f}")
        if name == "typical sea":
            fits = {k[0]: x for k, x, y in zip(E, f, ok) if y}
    x = [every[k] for k in H if k in every and H[k]["height"]]
    el, k, err, run, company = (np.array(q) for q in ([float(H[y[0]]["height"]) for y in x], [y[3] for y in x], [y[2] for y in x], [y[6] for y in x], [y[7] for y in x]))
    cur = np.array([now.get(y[4], (np.nan, np.nan)) for y in x])
    signed = B.across(cur[:, 0], cur[:, 1], np.array([y[1] for y in x]))
    across = abs(signed)
    print(f"\nThe current across the line of sight: {np.nanmedian(across):.3f} m/s in the middle, one of ten hours above {np.nanpercentile(across, 90):.3f}")
    print("\nSpeed over ground across the line of sight, m/s, middle of the tracks. In brackets behind it the own speed that this takes, with 95%")
    for name, tab in seas.items():
        for depth in (400, 600, 800, 1000):
            R = ranges(el, tab, depth)
            line = []
            for who, m in (("company", company), ("alone", ~company)):
                v = np.radians(abs(k[m])) / 60 * R[m] * 1000
                line.append(f"{who} at {np.median(R[m]):4.1f} km {np.median(v):.2f} [{'%.2f, %.2f to %.2f' % swim(k[m], err[m], R[m], signed[m], run[m])}]")
            print(f"  {name:25s} {depth:4d} m deep: " + ", ".join(line))
    tab = seas["typical sea"]
    print("\nThe vertical of the array off by so many degrees, typical sea, 600 m deep, whales in company:")
    for off in (-1, -0.5, 0.5, 1):
        R = ranges(el + off, tab, 600)
        print(f"  {off:+.1f}: {np.median(R[company]):4.1f} km, own speed {'%.2f, %.2f to %.2f' % swim(k[company], err[company], R[company], signed[company], run[company])}")
    print("\nDo clicks from higher up, so from nearer whales, come from whales that drift faster? If the distances are right the speed is the same")
    cut = np.percentile(el, [0, 25, 50, 75, 100])
    R = ranges(el, tab, 600)
    for lo, hi in zip(cut[:-1], cut[1:]):
        m = (el >= lo) & ((el < hi) | (hi == cut[-1]))
        print(f"  {lo:+5.1f} to {hi:+5.1f} degrees, {np.median(R[m]):4.1f} km: drift {np.median(abs(k[m])):.3f} degrees a minute, error of it {np.median(err[m]):.3f}, own speed {'%.2f, %.2f to %.2f' % swim(k[m], err[m], R[m], signed[m], run[m])}")
    print("\nOnly tracks with an echo, own distance: " + ", ".join(f"{who} {'%.2f (%.2f to %.2f)' % own(v[m], r_[m])} on {m.sum()} tracks" for v, r_, c in
          [(np.array([np.radians(abs(every[q][3])) / 60 * f[1] * 1000 for q, f in fits.items()]), np.array([every[q][6] for q in fits]), np.array([every[q][7] for q in fits]))] for who, m in (("company", c), ("alone", ~c))))
    print("\nOne whale from one recording to the next: change of distance, m/s")
    last, got = {}, []
    for q, f in sorted(fits.items(), key=lambda z: (z[0][0], z[0][1])):
        t = water.begin(q[0])
        w = every[q][5]
        if w in last and t - last[w][0] <= 1800:
            got.append((f[1] - last[w][1]) * 1000 / (t - last[w][0]))
        last[w] = (t, f[1])
    print("  " + " ".join(f"{g:+.1f}" for g in got))


def made(tracks, table, folder, tries=4000):
    """how alike the measured water makes whales that swim each its own way, now with the distance of every whale from the height of its clicks. Half: half of the variance of the water is that of another moment"""
    H = {(r["recording"], int(r["whale"])): r for r in csv.DictReader(gzip.open(table, "rt"))}
    files, now, who = {k: v for k, v in T.read(tracks).items() if k[1].startswith("CQSH")}, water.current(folder), []
    for (rec, day), w in sorted(files.items(), key=lambda f: f[0][0]):
        if int(water.begin(rec) // 3600) in now:
            who += [((rec, i), (rec, j)) for i in range(len(w)) for j in range(i) if len(far.pairs({(rec, day): [w[i], w[j]]})[1])]
    r, day = B.dated([tracks], folder)
    assert len(r) == len(who)
    c, ba, ea, da, bb, eb, db, u, v, na, nb, ta, tb = r.T
    na, nb, ta, tb = (x.astype(int) for x in (na, nb, ta, tb))
    run, sea, rng = np.r_[0, np.cumsum(np.diff(day) > 1)], np.array(list(now.values())), np.random.default_rng(4)
    heard = B.judge(B.rest(c, da, db, ea, eb, 0 * ba, 0 * bb), na, nb, 10)[0][-1]
    print(f"Heard {heard:+.2f}. Whales that swim each its own way in the measured water, 600 m deep in the typical sea: middle likeness, and how often it is as large as the one heard")
    R = [ranges(np.array([float(H[p[n]]["height"]) for p in who]), tables(sound()), 600) for n in (0, 1)]
    for half in (False, True):
        for speed in (0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.8, 1.0):
            L = []
            for _ in range(tries):
                m = max(na.max(), nb.max(), ta.max(), tb.max()) + 1
                way, own_, e = rng.uniform(0, 2 * np.pi, m), speed * np.exp(rng.normal(0, 0.5, m)), rng.normal(0, 1, m)
                x, y = u, v
                if half:
                    o = sea[rng.integers(len(sea), size=run[-1] + 1)][run]
                    x, y = np.sqrt(0.5) * (u + o[:, 0]), np.sqrt(0.5) * (v + o[:, 1])
                a = (B.across(x, y, ba) + own_[na] * np.sin(way[na] - np.radians(ba))) * np.degrees(1) * 0.06 / R[0] / ea + e[ta]
                b = (B.across(x, y, bb) + own_[nb] * np.sin(way[nb] - np.radians(bb))) * np.degrees(1) * 0.06 / R[1] / eb + e[tb]
                q = c * np.clip(a, -far.CUT, far.CUT) * np.clip(b, -far.CUT, far.CUT)
                L.append(q.sum() / abs(q).sum())
            L = np.array(L)
            print(f"  own speed {speed:.1f} m/s{', half other water' if half else '':18s} {np.median(L):+.2f}   {(L >= heard).mean():6.1%}")


def vote(folder, *files):
    """own speed of whales in company: typical sea, depth in the middle of the tracks with an echo (525 m, as in 2024, if fewer than 20 have one), and 800 m.
    The bar: four times the water across the line of sight from 620 to 800 m in the hours of these tracks, at least 0.3 m/s (asked for by @sergey-nechaev)"""
    now, tab = water.current(folder), tables(sound())
    H = {(r["recording"], int(r["whale"])): r for t in files[1::2] for r in csv.DictReader(gzip.open(t, "rt"))}
    every = {x[0]: x for x in lone.every(files[::2])}
    f = np.array([fit(tab, *(float(H[k][c]) for c in ("height_of_these", "height_of_echo", "delay"))) for k in every if k in H and H[k]["delay"]] or [[0, 0, 99]])
    ok = f[:, 2] < 12
    depth = np.median(f[ok, 0]) if ok.sum() >= 20 else 525.0
    print(f"{ok.sum()} tracks with an echo that fits. Depth taken: {depth:.0f} m")
    main_layer, water.TOP, water.BOTTOM = (water.TOP, water.BOTTOM), 620.0, 800.0
    above = water.current(folder)
    water.TOP, water.BOTTOM = main_layer
    for name, want in (("company", True), ("alone", False)):
        x = [every[k] for k in every if k in H and H[k]["height"] and every[k][7] == want]
        b, err, k = np.array([y[1:4] for y in x]).T
        cur, up = (np.array([w.get(y[4], (np.nan, np.nan)) for y in x]) for w in (now, above))
        a = np.nanmedian(abs(B.across(up[:, 0], up[:, 1], b)))
        print(f"{name}: {len(x)} tracks. Water across the line of sight, 620 to 800 m: {a:.3f} m/s, so the bar is {max(0.3, 4 * a):.2f} m/s")
        for z in (depth, 800.0):
            R = ranges(np.array([float(H[y[0]]["height"]) for y in x]), tab, z)
            print(f"  {z:.0f} m deep, {np.median(R):.1f} km away: own speed {'%.2f m/s (%.2f to %.2f)' % swim(k, err, R, B.across(cur[:, 0], cur[:, 1], b), np.array([y[6] for y in x]))}")


if __name__ == "__main__":
    if sys.argv[1] == "look":
        look(*sys.argv[2:])
    else:
        dict(speed=speed, made=made, vote=vote)[sys.argv[1]](*sys.argv[2:])
