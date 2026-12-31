"""Known arrivals in archived 16 kHz four-channel backgrounds. No playback."""
from collections import Counter, defaultdict
import csv
import hashlib
import io
from itertools import product
from pathlib import Path
import subprocess
import sys
from types import ModuleType, SimpleNamespace

import numpy as np

HERE = Path(__file__).resolve().parent
LOADER = "6ad2a8028f27278e81b8277195685e7857de9a3b"
DETECTOR = "346e654a2ea85ca32ec6a45d89ea78a90bd032c5"
LINKS = "c12d3a126acb2a96867c1b625402abc8a58274ad"
SOUND = "6f8ce04fe24fd6d925091582d107a42faba6ae41"
GEOMETRY = "81de44d722e6a352e6da16a04977ead5bdae4397"
NAMES = {"504": "WIL2018-504", "509": "SAV2018-509", "679": "SAV2019-679"}
DELAYS = (-12, -6, -4, -3, -1, 1, 3, 4, 6, 12)
GRID = tuple(product(range(0, 360, 90), (30, 90), (.5, 1, 2)))


def src(oid):
    b = subprocess.check_output(["git", "cat-file", "blob", oid])
    assert hashlib.sha1(b"blob %d\0" % len(b) + b).hexdigest() == oid
    return b.decode("utf8")


def module(name, code):
    m = sys.modules[name] = ModuleType(name)
    m.__file__ = str(HERE / (name+".py"))
    exec(compile(code, m.__file__, "exec"), vars(m))
    return m


def imports():
    # The parent injects NumPy kernels in place of all compiled kernels.
    sys.modules["numba"] = SimpleNamespace(njit=lambda **kw: lambda f: f)
    m = module("lander", src(LOADER))
    det = module("detector", src(DETECTOR))
    links = module("links", src(LINKS).split("def trains(")[0])
    assert links.lander is m and links.pick is det.pick and m.FS == 16000
    return m, links


def inputs(directory):
    names = (HERE / "files.txt").read_text().splitlines()
    assert len(names) == len({x[:16] for x in names}) == 34
    rows = list(csv.DictReader(io.StringIO(src(SOUND))))
    available = {r["name"].split("/")[-1]: r for r in rows if r["use"] == "sample"}
    geometry = {r["recorder"]: r for r in csv.DictReader(io.StringIO(src(GEOMETRY)))}
    data = []
    for name in names:
        r = available[name]
        code = name[4:7]
        d = geometry[NAMES[code]]
        assert d["amar"] == "AMAR"+code and d["samples_per_s"] == "16000"
        path = directory / name
        assert path.stat().st_size == int(r["size"])
        with path.open("rb") as f:
            assert hashlib.file_digest(f, "sha256").hexdigest() == r["sha256"]
        data.append((path, code, name[8:16], d))
    return data


def read(path):
    # Unresampled, native order. Signed little-endian PCM padded to 32 bits.
    raw = subprocess.check_output(["ffmpeg", "-nostdin", "-loglevel", "error",
                                   "-i", str(path), "-t", "6", "-f", "s32le",
                                   "-acodec", "pcm_s32le", "-"], timeout=60)
    x = np.frombuffer(raw, "<i4").reshape(-1, 4).T
    assert x.shape == (4, 96000)
    return np.ascontiguousarray(x, dtype="f4") / np.float32(2**31)


def vector(degrees):
    a = np.deg2rad(degrees)
    return np.array([np.cos(a), np.sin(a), 0.])


def pulse(m, cal, meta, direction):
    u = vector(direction)
    v = np.linalg.solve(cal["T"], u)
    delay = -(m.VERT @ v) * m.FS / m.C
    assert np.ptp(delay) < 9 and .4 < np.linalg.norm(v) < 1.6
    corner = int(meta["corner"])-1
    ends = [k for k in (1, 2, 3) if k != corner] + [0]
    arm = np.array([float(meta[x])*.01 for x in ("x_cm", "y_cm", "up_cm")])
    separate = np.zeros(4)
    separate[ends] = -arm*u*m.FS/1500
    assert np.max(abs(separate-separate.mean()-delay)) < 1e-12
    t = (np.arange(-24, 25)[None, :]-delay[:, None])/m.FS
    p = np.exp(-.5*(t/.00012)**2) * np.cos(2*np.pi*3400*t)
    return p.astype("f4"), u


def inject(x, m, links, meta):
    cal = links.calibration(meta)
    band = np.stack([links.band(c, m.SOS) for c in x])
    amp = 32*float(np.median(abs(band)))
    assert 0 < amp < np.inf
    signals = {angle:pulse(m, cal, meta, angle)
               for a, b, _ in GRID for angle in (a, a+b)}
    a = np.zeros_like(x)
    centers = 11200+3200*np.arange(24)
    unit = []
    for t, (az, delta, level) in zip(centers, GRID):
        p, u = signals[az]
        a[:, t-24:t+25] = p*amp
        unit.append(u)
    return cal, signals, amp, a, centers, np.array(unit)


def other(x, center, signals, amp, lag):
    b = np.zeros_like(x)
    unit = []
    for t, (az, delta, level) in zip(center+lag*16, GRID):
        p, v = signals[az+delta]
        b[:, t-24:t+25] = p*(amp*level)
        unit.append(v)
    return b, np.array(unit)


def replay(links, signal, cal, shift=False):
    ordinary = links.detect(signal, cal, 0)
    short = links.detect(signal, cal, 0, spacing=32)
    if not shift:
        return ordinary, short
    moved = links.detect(signal, cal, 0, pad=8000)
    return ordinary, short, moved


def near(marks, t, u):
    left, right = marks.t.searchsorted([t-16, t+17])
    ids = np.arange(left, right)
    return [int(i) for i in ids if marks.u[i] @ u >= np.cos(np.deg2rad(6))]


def paired(marks, t, s, u, v):
    a, b = near(marks, t, u), near(marks, s, v)
    joint = any(i != j and (marks.t[i]-marks.t[j])*(t-s) > 0 for i in a for j in b)
    # Recheck by a chronological scan and Euclidean chord lengths.
    start, stop = min(t, s)-16, max(t, s)+16
    if s < t:
        t, s, u, v = s, t, v, u
    first, second, ok = False, False, False
    for k in np.flatnonzero((marks.t >= start) & (marks.t <= stop)):
        clock = marks.t[k]
        if abs(clock-s) <= 16 and np.linalg.norm(marks.u[k]-v) <= 2*np.sin(np.deg2rad(3)):
            second = True
            ok |= first
        if abs(clock-t) <= 16 and np.linalg.norm(marks.u[k]-u) <= 2*np.sin(np.deg2rad(3)):
            first = True
    assert joint == ok and set(a).isdisjoint(b)
    return int(bool(a)), int(bool(b)), int(joint)


def collect(directory):
    m, links = imports()
    data = inputs(directory)
    out = []
    for path, code, day, meta in data:
        x = read(path)
        cal, signals, amp, a, centers, ua = inject(x, m, links, meta)
        bg, one = replay(links, x, cal), replay(links, x+a, cal)
        for lag in DELAYS:
            b, ub = other(x, centers, signals, amp, lag)
            two, both = replay(links, x+b, cal), replay(links, x+a+b, cal, True)
            for i, (t, u, v) in enumerate(zip(centers, ua, ub)):
                s = t+lag*16
                aok = all(near(d, t, u) for d in one)
                bok = all(near(d, s, v) for d in two)
                noise = any(near(d, t, u) or near(d, s, v) for d in bg)
                used = bool(aok and bok and not noise)
                metrics = tuple(k for d in both for k in paired(d, t, s, u, v))
                out.append((code, day, lag, i, used, aok, bok, bool(noise), metrics))
    assert len(out) == 34*24*10
    return out


def group(rows):
    bins = defaultdict(list)
    for code, day, lag, i, used, aok, bok, noise, metrics in rows:
        bins[code, day].append(metrics)
    return {k:(len(v), np.mean(v, axis=0)) for k, v in bins.items()}


def avg(days, omitted=None):
    mixes = defaultdict(list)
    for (code, day), (_, stats) in days.items():
        if day != omitted:
            mixes[code].append(stats)
    means = {k:np.mean(v, axis=0) for k, v in mixes.items()}
    return means, np.mean(list(means.values()), axis=0)


def show(x):
    return " ".join(f"{v*100:.3f}" for v in x)


def reliable(x):
    return x[5] >= .80 and min(x[5]-x[2], x[5]-x[8]) >= .50


def report(rows):
    print("files", sorted(Counter(r[0] for r in rows if r[2] == 1 and r[3] == 0).items()))
    print("all slots", len(rows), "A fails, B fails, background, eligible",
          sum(not r[5] for r in rows), sum(not r[6] for r in rows),
          sum(r[7] for r in rows), sum(r[4] for r in rows))
    print("lag eligible minimum-day-n ordinary(A B joint), short(A B joint), shift(A B joint), unfiltered short joint [%]")
    support = []
    main = []
    controls = []
    for lag in DELAYS:
        all_rows = [r for r in rows if r[2] == lag]
        sub = [r for r in all_rows if r[4]]
        days = group(sub)
        n = min((c for c, _ in days.values()), default=0) if len(days) == 34 else 0
        valid = Counter(k for (k, _), (nr, _) in days.items() if nr >= 12)
        support.append(all(valid[k] >= 4 for k in NAMES))
        if not sub:
            print(lag, "empty")
            continue
        means, pooled = avg(days)
        print(lag, len(sub), n, show(pooled), show([avg(group(all_rows))[1][5]]))
        if abs(lag) in (1, 3, 12):
            for k in sorted(means):
                print("  recorder", k, "qualifying days", valid[k], show(means[k]))
        if abs(lag) == 3:
            main.extend(reliable(x) for x in means.values())
            drop = [avg(days, day)[1] for day in sorted({d for _, d in days})]
            main.extend(reliable(x) for x in drop)
            print("  omit-date min/max short joint", show([min(m[5] for m in drop), max(m[5] for m in drop)]))
            for name, column in (("level", 2), ("angle", 1)):
                for j in sorted({c[column] for c in GRID}):
                    rr = [r for r in sub if GRID[r[3]][column] == j]
                    if rr:
                        print(" ", name, j, len(rr), show(avg(group(rr))[1][3:6]))
        if abs(lag) == 1:
            controls.extend(v[5] <= .10 for v in means.values())
        if abs(lag) == 12:
            controls.extend(v[2] >= .90 for v in means.values())
    print("support, primary, controls, joint", all(support), bool(main) and all(main),
          len(controls) == 12 and all(controls),
          all(support) and all(main) and len(controls) == 12 and all(controls))


if __name__ == "__main__":
    assert __debug__
    report(collect(Path(sys.argv[1])))
