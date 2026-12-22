"""Enroll from past data only. See paired-rise-plan.md. Python 3.11+."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from hashlib import file_digest
from pathlib import Path
from statistics import median
import sys

import numpy as np
from scipy.io import loadmat

S = 10**9
CS = S//100
CLICKS = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
MAT = {
    "sw14_119a": "1b7cfcc18195c63bcd6e800f76269859ed84606be88e7f3a7a2a66c3b5648f48",
    "sw14_119b": "782295a97a144402a26f8b107704b21247c3b68ade1e96912a7e33f5c5942c4e",
    "sw15_061b": "3d3e087e4a81676b1d643f9f92687da0fd6879458521642f6cadafb7111f8861",
    "sw15_061c": "be609b63d2a8ba9a4d7e23b41a7eacd070009fd6d3e4eaf0a24536f62df9caa2",
    "sw15_078a": "d5ddb1935a153bfd8e9d95d2ba59e22f3a9465989e3c7f15a3b68f5ace7a011c",
    "sw15_078b": "d72d1eebd2433a8ec2594ce3c06d864895f837611302fbe4b8da32d82c13d2ef",
    "sw15_078c": "88f7fb43f9a8c70a68f669f66cdd297755e5afd86631bfeb2da7005da54e9704",
    "sw15_090a": "3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371",
    "sw15_090b": "277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8",
    "sw15_091a": "f8a49612a76605918ee1876c7d5b16911c81ad5a3e2c3ced080f019aa879d82e",
    "sw15_091b": "b7baa5cc481c90b2492d3cb0ade81c56fd33735ef0a8d885e965e5388c059853",
}
# Local seconds plus this number of centiseconds on the date axis.
# #429 next_click.py at 4ac7c48d. March 19 c enters before its skip only.
DATES = {
    "sw14_119": dict(a=0, b=187017),
    "sw15_061": dict(b=0, c=383384),
    "sw15_078": dict(a=0, b=122422, c=246684),
    "sw15_090": dict(a=0, b=144972),
    "sw15_091": dict(a=0, b=201147),
}
RELEASE = {"061b": 26830, "078a": 35600, "090b": 32485, "119a": 33470, "119b": 31620}


def checked(path, sha):
    with path.open("rb") as f:
        if file_digest(f, "sha256").hexdigest() != sha:
            raise ValueError(path)


def read(path, folders):
    checked(path, CLICKS)
    want = {('"'+s+'"').encode(): s for s in MAT}
    clicks = {s: [] for s in MAT}
    with path.open("rb") as f:
        next(f)
        for row in f:
            _, time, tag, _ = row.split()
            if tag in want:
                clicks[want[tag]].append(round(Decimal(time.decode())*S))
    p = {}
    for tag in clicks:
        clicks[tag] = np.unique(np.asarray(clicks[tag], dtype=np.int64))
        assert len(clicks[tag]) > 0
        name = tag+"prh10.mat"
        f = next(root/name for root in folders if (root/name).exists())
        checked(f, MAT[tag])
        m = loadmat(f, squeeze_me=True, variable_names=["fs", "p"])
        assert m["fs"] == 10 and m["p"].ndim == 1
        p[tag] = np.asarray(m["p"], dtype=float)
    return clicks, p


def axis(tag, t, p):
    if tag.endswith("078c") and t+60*S >= 1634625*CS:
        return None
    if tag.endswith("091a") and t+60*S >= 6432*S:
        if t-120*S <= 6432*S+1123*CS:
            return None
        t -= 1123*CS
    if t-121*S < 0 or t+60*S > (len(p[tag])-1)*(S//10):
        return None
    stop = RELEASE.get(tag[-4:])
    if stop and t+60*S >= (stop-30)*S:
        return None
    return t


def covered(track, stamp):
    # Sample timestamps i/10 in (stamp-121s, stamp+60s]. Include all
    # pressure samples contributing to the first trailing median.
    j = stamp//(S//10)
    segment = track[j-1209:j+601]
    assert len(segment) == 1810
    return np.isfinite(segment).all()


def depth(p, t):
    # Ten samples in (t-1,t]. Check via separate centisecond indexing.
    j = t//(S//10)
    assert t % CS == 0 and 9 <= j < len(p)
    seq = p[j-9:j+1]
    ref = [p[k] for k in range(j-10, j+2) if t//CS-100 < 10*k <= t//CS]
    assert np.array_equal(seq, ref, equal_nan=True)
    if not np.all(np.isfinite(seq)):
        return np.nan
    d = float(np.median(seq))
    assert abs(d-median(ref)) < 1e-10
    return d


def history(series, t):
    i, j = series.searchsorted([t-120*S, t], side="right")
    return series[i:j]-t


def window(x, lo, hi):
    i, j = x.searchsorted([lo*S, hi*S], side="right")
    return x[i:j]


def pace(x):
    g = np.diff(x)
    ok = (g >= S//4) & (g <= 3*S//2)
    if len(ok) < 5 or not np.any(np.convolve(ok.astype(int), np.ones(5), "valid") == 5):
        return None
    return float(np.median(g[ok])/S)


def shared(a, b):
    # Both sides must supply five distinct marks within one delay band.
    d = a[:, None]-b
    i, j = np.where(abs(d) <= 3*S)
    vals = d[i, j]
    ix = np.argsort(vals)
    lag = vals[ix]
    hi = lag.searchsorted(lag+4_000_000, side="right")
    for k in np.where(hi-np.arange(len(hi)) >= 5)[0]:
        pick = ix[k:hi[k]]
        if len(set(i[pick])) >= 5 and len(set(j[pick])) >= 5:
            return True
    return False


@dataclass(frozen=True)
class Row:
    day: str
    a: str
    b: str
    t: int
    clock: int
    at: int
    bt: int
    features: tuple
    paused: bool
    stale: bool
    rising: bool
    collision: bool


def enroll(clicks, p, phase=0, offset=0):
    out, why = [], Counter()
    for day, times in DATES.items():
        for b0, db in times.items():
            b = day+b0
            for t in range((120+phase)*S, len(p[b])*(S//10), 30*S):
                bt = axis(b, t, p)
                if bt is None:
                    continue
                y = history(clicks[b], t)
                recent = window(y, -15, 0)
                pace_b = pace(recent)
                if pace_b is None:
                    continue
                for a0, da in times.items():
                    if b0 == a0:
                        continue
                    a = day+a0
                    u = t+(db-da)*CS+offset*S
                    at = axis(a, u, p)
                    if at is None:
                        continue
                    why["paired with active B"] += 1
                    x = history(clicks[a], u)
                    old_a = window(x, -45, -15)
                    pace_a = pace(old_a)
                    if pace_a is None:
                        why["no older train"] += 1
                        continue
                    pa, pb = ([depth(p[tag], stamp-s*S) for s in (0, 15, 30, 60, 120)]
                              for tag, stamp in [(a, at), (b, bt)])
                    if not np.isfinite(pa+pb).all() or min(pa[0], pb[0]) < 100:
                        why["shallow or incomplete"] += 1
                        continue
                    if not (covered(p[a], at) and covered(p[b], bt)):
                        why["internal gap"] += 1
                        continue
                    features = []
                    for z in (pa, pb):
                        features += [z[0], z[1]-z[0], z[3]-z[0], z[4]-z[0]]
                    features.extend([abs(pa[0]-pb[0]), len(old_a), len(window(x, -90, -45)),
                                     len(window(y, -45, -15)), len(window(y, -90, -45)),
                                     len(recent), pace_a, pace_b])
                    paused = len(window(x, -15, 0)) == 0
                    stale = len(window(x, -120, -105)) == 0
                    # A shift here is a clock-error challenge. Compare each
                    # side on its shifted relative time axis.
                    conflict = shared(window(x, -45, 0), window(y, -45, 0))
                    why["shared" if conflict else "retained"] += 1
                    out.append(Row(day, a, b, t, t+db*CS, at, bt, tuple(features),
                                   paused, stale, pb[2]-pb[0] > 10, conflict))
    print("flow", phase, offset, dict(why))
    return out


def support(rows):
    ok = []
    for day in DATES:
        rs = [r for r in rows if r.day == day]
        spaced = []
        for t in sorted({r.clock for r in rs if r.paused}):
            if not spaced or t-spaced[-1] >= 60*S:
                spaced.append(t)
        controls = {(r.b, r.t) for r in rs if not r.paused}
        exposed = {(r.b, r.t) for r in rs if r.paused}
        if len(spaced) >= 5 and len(controls) >= 20:
            ok.append(day)
        print(day, "rows", len(rs), "B origins", len(controls | exposed),
              "exposed", len(exposed), "spaced", len(spaced), "control", len(controls))
    print("eligible", ok, "score" if len(ok) >= 3 else "stop")
    return ok


def check():
    x = np.arange(6)*S
    assert pace(x) == 1 and pace(x[:-1]) is None
    assert shared(x, x+3*S) and not shared(x[:4], x)
    assert shared(x, x+np.array([0, 0, 0, 0, 4, 9])*10**6)
    assert not shared(x, x+np.arange(6)*5*10**6)
    assert list(window(x, 1, 3)) == [2*S, 3*S]
    dummy = {"sw15_091a": np.empty(100000)}
    assert axis("sw15_091a", 6500*S, dummy) is None
    assert axis("sw15_091a", 7000*S, dummy) == 7000*S-1123*CS
    record = np.zeros(2001)
    assert covered(record, 130*S)
    record[1347] = np.nan
    assert not covered(record, 130*S)


if __name__ == "__main__":
    check()
    file, *dirs = map(Path, sys.argv[1:])
    pool = enroll(*read(file, dirs))
    support([r for r in pool if not r.collision])
    print("including possible shared trains")
    support(pool)
