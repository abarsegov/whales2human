"""DN-01 to 03. Run support, score or checks against the unmodified files in this revision."""
import csv
import gzip
import hashlib
import os
import sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path
from statistics import fmean

for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[key] = "1"
import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from dn_reference import reference

SETS = {"2017-2018": "season", "2019-2020": "heading"}
ORDER = ("input", "valid", "speed", "neighbour", "past", "outcome", "two")
SEC = 60


def read(season):
    minute = ROOT / "forecast" / (season + ".csv.gz")
    edges = ROOT / "adeon" / (SETS[season] + "-pairs.csv")
    digest = {name: value for value, name in
              (line.split() for line in (ROOT / "depth-choice/inputs.sha256").read_text().splitlines())}
    for path in (minute, edges):
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest[path.name]:
            raise ValueError("Check source and LF line endings for " + path.name)
    with edges.open(encoding="utf-8") as f:
        pairs = {(r["recording"].removesuffix(".flac"), frozenset([int(r["whale_a"]), int(r["whale_b"])]))
                 for r in csv.DictReader(f)}
    dense = {}
    with gzip.open(minute, "rt", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            name, i, k = r["recording"], int(r["whale"]), int(r["minute"])
            assert (name, i, k) not in dense and "AMAR384" not in name
            dense[name, i, k] = r
    return dense, pairs


def available(r):
    return bool(r and r["depth"] and r["range"] and 250 < float(r["range"]) <= 3500)


def far(r, q):
    a, b = (round(100 * float(z["bearing"])) for z in (r, q))
    return abs((a-b+18000) % 36000 - 18000) >= 1500


def stamp(name):
    return datetime.strptime(name.split(".")[1], "%Y%m%dT%H%M%SZ")


def build(season, audit=False, verbose=False):
    raw, pairs = read(season)
    clocks = {r: stamp(r) for r, _, _ in raw}
    roster = defaultdict(list)
    files = defaultdict(set)
    max_minute = defaultdict(int)
    for (r, i, k), row in raw.items():
        max_minute[r] = max(k, max_minute[r])
        if available(row):
            roster[r, k].append(i)
            files[r.split(".")[0], row["site"], k].add(r)
    parent = {}

    def root(day):
        parent.setdefault(day, day)
        if parent[day] != day:
            parent[day] = root(parent[day])
        return parent[day]

    def join(x, y):
        a, b = sorted([root(x.date()), root(y.date())])
        parent[b] = a

    def add_file(r):
        join(clocks[r], clocks[r] + timedelta(seconds=SEC*(max_minute[r]+1)-1))

    count = Counter()
    keep = {}
    for (r, i, k), row in sorted(raw.items()):
        count["input"] += 1
        if not available(row):
            continue
        count["valid"] += 1
        if not row["rate"]:
            continue
        count["speed"] += 1
        here = [float(raw[r, j, k]["depth"]) for j in roster[r, k]
                if i != j and (r, frozenset([i, j])) in pairs and far(row, raw[r, j, k])]
        if not here:
            continue
        count["neighbour"] += 1
        early, late = {}, {}
        for s in sorted(files[r.split(".")[0], row["site"], k]):
            dt = (clocks[r]-clocks[s]).total_seconds()
            if 20*SEC <= abs(dt) <= 90*SEC:
                depths = [float(raw[s, j, k]["depth"]) for j in roster[s, k] if far(row, raw[s, j, k])]
                if depths:
                    pool = early if dt > 0 else late
                    pool[s] = fmean(depths)
        if not early:
            continue
        count["past"] += 1
        add_file(r)
        for s in [*early, *late]:
            join(clocks[r], clocks[s])
            add_file(s)
        previous = raw.get((r, i, k-1))
        measured = available(previous)
        now = float(row["depth"])
        target = [float(u["depth"]) for m in (k+2, k+3)
                  if (u := raw.get((r, i, m))) and u["depth"]]
        count["outcome"] += int(bool(target))
        count["two"] += int(len(target) == 2)
        keep[r, i, k] = dict(rec=r, track=i, k=k, own=now, rate=float(row["rate"]),
                             prior=int(measured), slope=now-float(previous["depth"]) if measured else 0.,
                             n=len(here), current=fmean(here), h=len(early), earlier=fmean(early.values()),
                             l=len(late), later=fmean(late.values()) if late else np.nan,
                             q=len(target), future=fmean(target) if target else np.nan)
    for (r, _, _), d in keep.items():
        d["date"] = str(root(clocks[r].date()))
    if audit:
        other = reference(ROOT, season)
        assert other.keys() == keep.keys(), (season, len(other), len(keep), sorted(set(other)^set(keep))[:2])
        for key, u in keep.items():
            values = [u[k] for k in ("n", "current", "h", "earlier", "l", "later", "own", "future", "q")]
            v = [np.nan if x is None else x for x in other[key]]
            np.testing.assert_allclose(values, v, atol=1e-8, rtol=0, equal_nan=True, err_msg=str(key))
    if not keep:
        raise ValueError("No matched targets")
    z = {k: np.array([d[k] for d in keep.values()]) for k in next(iter(keep.values()))}
    if verbose:
        print(season, " ".join(f"{k}={count[k]}" for k in ORDER))
        print("joined dates", sorted((str(x), str(root(x))) for x in parent if root(x) != x))
        print("outcome status | cases files tracks dates recorders")
        for label, a in (("all", z["q"] >= 0), ("seen", z["q"] > 0), ("missing", z["q"] == 0)):
            print(label, a.sum(), len(set(z["rec"][a])), len(set(zip(z["rec"][a], z["track"][a]))),
                  len(set(z["date"][a])), sorted(Counter(r.split(".")[0] for r in z["rec"][a]).items()))
        print("seen past recordings", sorted(Counter(z["h"][z["q"] > 0].tolist()).items()))
        print("seen current tracks", sorted(Counter(z["n"][z["q"] > 0].tolist()).items()))
        print("support", enough(z))
    return z


def enough(z):
    k = z["q"] > 0
    return bool(k.sum() >= 100 and len(set(z["rec"][k])) >= 20 and len(set(z["date"][k])) >= 8)


if __name__ == "__main__" and sys.argv[1] == "support":
    for name in SETS:
        build(name, audit=True, verbose=True)
    print("Four input hashes and two independent readers agree, including unmatched outcomes.")


OWN = ("own", "rate", "slope", "prior")
H = OWN + ("earlier",)
N = H + ("current",)


def select(z, k):
    return {key: x[k] for key, x in z.items()}


def forward(z, columns):
    return np.column_stack([z[key]-z["own"] if key in ("earlier", "current", "later")
                            else z[key] for key in columns])


def panels():
    raw = [build(name) for name in SETS]
    assert set(raw[0]["rec"]).isdisjoint(raw[1]["rec"])
    return [select(z, z["q"] > 0) for z in raw]


def block(z, by_file=False):
    dates, day = np.unique(z["date"], return_inverse=True)
    rec, f = np.unique(z["rec"], return_inverse=True)
    inv = 1. / np.bincount(f)[f]
    if by_file:
        return rec, f, inv / len(rec)
    w = inv / np.bincount(day, inv)[day] / len(dates)
    assert np.allclose(np.bincount(day, w), 1 / len(dates))
    return dates, day, w


def fit(x, y, test, w, check):
    assert np.isclose(w.sum(), 1.) and np.isfinite(x).all() and np.isfinite(test).all()
    mu = w @ x
    sd = np.sqrt(w @ (x-mu)**2)
    sd = np.where(sd < 1.e-10, 1., sd)
    z = (x - mu) / sd
    centred = (test - mu) / sd
    b = w @ y
    slopes = np.linalg.solve((z.T*w) @ z + 0.01*np.eye(z.shape[1]), (z.T*w) @ (y-b))
    pred = b + centred @ slopes
    if check:
        q = np.column_stack([np.ones(len(z)), z])
        penalty = np.diag([0.] + [.1]*z.shape[1])
        coef = np.linalg.lstsq(np.vstack((q*np.sqrt(w[:, None]), penalty)),
                               np.r_[y*np.sqrt(w), np.zeros(q.shape[1])], rcond=None)[0]
        np.testing.assert_allclose(pred, coef[0]+centred @ coef[1:], atol=1.e-8, rtol=1.e-10)
    return pred


def problem(a, b, base=H, control=N, mode="real", files=False):
    def response(z):
        y = z["future"] - z["own"]
        if mode == "current":
            return y + .20*(z["current"]-z["own"])
        if mode == "earlier":
            return z["earlier"]-z["own"]
        return y

    y, actual = response(a), response(b)
    designs = [[forward(z, cols) for z in (a, b)] for cols in (base, control)]
    u, i, w = block(a, files)
    v, j, t = block(b, files)

    def solve(tr=None, te=None, check=False):
        left = w if tr is None else w * tr[i]
        right = t if te is None else t * te[j]
        left = left / left.sum()
        right = right / right.sum()
        loss = np.array([(actual - fit(x, y, new, left, check))**2 for x, new in designs])
        return loss @ right, loss
    return u, v, solve


def gain(loss):
    return 100 * (1. - loss[1] / loss[0])


def compare(a, b, label, base=H, control=N, mode="real", files=False):
    u, v, solve = problem(a, b, base, control, mode, files)
    mse, _ = solve(check=True)
    print(label, "train test groups", len(a["k"]), len(b["k"]), len(u), len(v),
          "MSE", *(round(float(x), 5) for x in mse), f"gain {gain(mse):+.5f}")
    return gain(mse)


def score():
    a, b = panels()
    u, v, solve = problem(a, b)
    mse, per = solve(check=True)
    dates, groups, w = block(b)
    idx = block(a)[2]
    y = a["future"] - a["own"]
    target = b["future"] - b["own"]
    print("model MSE_m2 RMSE_m")
    for cols, label in [((), "zero"), (OWN, "own"), (H, "H"), (OWN+("current",), "own+current"), (N, "N")]:
        pred = fit(forward(a, cols), y, forward(b, cols), idx, True) if cols else 0.
        r = w @ (target - pred)**2
        print(label, f"{r:.6f} {r**.5:.6f}")
        if cols in (H, N):
            assert np.isclose(r, mse[int(cols == N)])
    print("date cases files H_mse N_mse saving_pct")
    wins = 0
    for n, d in enumerate(dates):
        keep = groups == n
        loss = per[:, keep] @ (w[keep] / w[keep].sum())
        wins += int(loss[1] < loss[0])
        print(d, keep.sum(), len(set(b["rec"][keep])),
              f"{loss[0]:.4f} {loss[1]:.4f} {gain(loss):+.5f}")
    print("primary saving percent", f"{gain(mse):+.6f}", "dates won", wins, "/", len(dates))
    equal = compare(a, b, "equal_files", files=True)
    drops = []
    for side, names in enumerate((u, v)):
        for j, d in enumerate(names):
            args = [None, None]
            args[side] = np.arange(len(names)) != j
            row = gain(solve(*args, check=True)[0])
            print(("omit_train", "omit_test")[side], d, f"{row:+.6f}")
            drops.append(row)
    rng = np.random.default_rng(23312097)
    draws = np.empty(4000)
    for r in range(len(draws)):
        left, right = [np.bincount(rng.integers(len(keys), size=len(keys)), minlength=len(keys))
                       for keys in (u, v)]
        draws[r] = gain(solve(left, right)[0])
    ci = np.percentile(draws, [2.5, 97.5])
    print("4000 refits seed 23312097 interval", *(f"{s:+.6f}" for s in ci))
    print("main gates support effect lower date_wins omissions equal_file",
          enough(a) and enough(b), bool(gain(mse) >= 5.), bool(ci[0] > 0.),
          wins > len(dates)/2, bool(min(drops) > 0), bool(equal > 0))
    print("augmented least squares agrees")


if __name__ == "__main__" and sys.argv[1] == "score":
    score()


def challenge():
    raw = [build(s) for s in SETS]
    a, b = panels()
    limits = []
    for label in ("complete", "first", "late"):
        both = []
        for z in (a, b):
            if label == "complete":
                k = (z["prior"] == 1) & (z["q"] == 2)
            elif label == "late":
                k = z["l"] > 0
            else:
                keys = list(zip(z["rec"], z["track"]))
                k = np.array([i for i in range(len(keys)) if i == keys.index(keys[i])])
                assert len(k) == len(set(keys))
            both.append(select(z, k))
        base = H + (("later",) if label == "late" else ())
        ok = all(len(set(x["date"])) >= 5 for x in both)
        value = compare(*both, label, base, base+("current",)) if all(len(x["k"]) for x in both) else np.nan
        limits.append(bool(ok and value > 0))
    for z in (a, b):
        alt = dict(z, future=np.full_like(z["future"], np.nan), later=np.full_like(z["later"], np.nan))
        for cols in (OWN, H, N, OWN+("current",)):
            np.testing.assert_array_equal(forward(z, cols), forward(alt, cols))
    print("fixed-key predictor perturbation passed")
    print("complete first late passed", *limits)
    current = compare(a, b, "added_20pct_current_gap", mode="current")
    older = compare(a, b, "earlier_gap_only", mode="earlier")
    print("plants current and earlier only", bool(current >= 5), bool(older < 5))
    cut = np.median(np.abs(raw[0]["current"] - raw[0]["own"]))
    print("absolute gap training pre-outcome median metres", f"{cut:.5f}")
    for label, z in zip(SETS, raw):
        low = np.abs(z["current"] - z["own"]) <= cut
        for tag, k in (("low", low), ("high", ~low)):
            ok = (z["q"][k] > 0)
            print(label, tag, "observed missing", int(ok.sum()), int((~ok).sum()),
                  f"{100*ok.mean():.4f}% observed")


if __name__ == "__main__" and sys.argv[1] == "checks":
    challenge()
