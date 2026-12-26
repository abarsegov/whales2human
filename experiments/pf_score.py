"""Measure controlled overlap recovery. See past-flanks-plan.md."""
from collections import defaultdict
import hashlib
import itertools
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

PIN = "6afff1785ce9ac6c41492da5c7bc0a7f25fbc8f7da6df59d4298f1bcba80be70"


def make(method, samples, u, s, prior=True):
    ix = [0, 1] if prior else [1, 3]
    x, y, z = u[ix].mean(axis=0)
    delay = -s*np.array([z, x, 0., y])
    return method.response(delay, samples[ix])


def template(d, key, method, prior):
    p, u, s = d[key+"p"], d[key+"u"], float(d[key+"s"])
    a = make(method, p, u, s, prior)
    if prior:
        p[2:] = np.nan
        u[2:] = np.nan
        assert np.array_equal(a, make(method, p, u, s, prior))
    return a


def scale(snippet):
    v = snippet.astype(float)
    return v/np.linalg.norm(v[0, 192:320])


def plant(a, b, rank, ms, db, shift):
    half = 8*ms*(1 if rank % 2 else -1)
    i = 192+16*shift+half
    j = 192+16*shift-half
    x, nx = a[:, i:i+128]
    y, ny = b[:, j:j+128] * 10**(db/20)
    copy = x+.5*a[0, i-48:i+80]
    return (x+y, x+ny, nx+y, nx+ny, copy+ny)


def compute(d, method, mode):
    def call(clip, a, b):
        if hasattr(method, "decide"):
            return method.decide(method.spectra(clip), a, b)
        return int(min(method.scores(clip, a, b)) > .5)

    rows = []
    for k, (site, dev, date, rank, count, alt) in enumerate(d["ledger"]):
        if mode == "decoy" and not int(alt):
            continue
        a, b = [scale(d[f"{k}{tag}c"]) for tag in "AB"]
        pa, pb = [template(d, f"{k}{tag}", method, True) for tag in "AB"]
        if mode in ("main", "split"):
            sa, sb = [template(d, f"{k}{tag}", method, False) for tag in "AB"]
        if mode == "decoy":
            other = template(d, f"{k}D", method, True)
        for ms, db in itertools.product(range(4), (-6, 0, 6)):
            row = dict(site=str(site), dev=str(dev), date=str(date), rank=int(rank), n=int(count),
                       ms=ms, db=db)
            def tests(clips, x, y):
                return tuple(call(c, x, y) for c in clips)+(call(clips[0], x, y.conj()),)
            clips = plant(a, b, int(rank), ms, db, 0)
            if mode == "main":
                row["bits"] = tests(clips, pa, pb) + tests(clips, sa, sb)
            elif mode == "split":
                clip = clips[0]
                row["bits"] = tuple(call(clip, x, y) for x, y in
                                    [(pa,pb),(sa,sb),(pa,sb),(sa,pb)])
            elif mode == "shift":
                scans = np.array([tests(plant(a,b,int(rank),ms,db,j), pa,pb)
                                  for j in (-4, -2, -1, 0, 1, 2, 4)])
                row["bits"] = tuple(scans.ravel())+tuple(scans.max(axis=0))
            elif mode == "decoy":
                row["bits"] = (call(clips[0], pa, pb), call(clips[0], pa, other))
            else:
                raise ValueError(mode)
            rows.append(row)
    return rows

def daily(rows):
    groups = defaultdict(list)
    for r in rows:
        groups[r["date"]].append(np.asarray(r["bits"]) > 0)
    return np.array([np.mean(groups[x], axis=0) for x in sorted(groups)])


def fmt(x):
    return " ".join(f"{100*y:.3f}" for y in x)


def report(mode, rows, ledger):
    print(mode, "settings", len(rows), "abstentions", sum(v < 0 for r in rows for v in r["bits"]))
    print("Equal-date percentages, paired gain in percentage points")
    for s in ("BLE","SAV"):
        good = [r for r in rows if r["site"] == s and r["n"] >= 4]
        thin = [r for r in rows if r["site"] == s and r["n"] < 4]
        supported = [v for v in ledger if v[0] == s and int(v[4]) >= 4]
        ok = len({x[2] for x in supported}) >= 4 and len({x[1] for x in supported}) == 2
        print(s, "dates settings", len(daily(good)), len(good), "site support", ok)
        if not good:
            print("unsupported")
            continue
        mean = daily(good).mean(axis=0)
        if mode == "main":
            print("mix A B noise delay conjugate")
            print(s, "past", fmt(mean[:6]))
            print(s, "bracket", fmt(mean[6:]))
            gain = mean[0]-mean[6]
            print(s, "prior minus bracket", fmt([gain]), "gates",
                  [bool(k) for k in (mean[0] >= .5, gain >= -.1,
                     max(mean[1:5]) <= .05, mean[0]-mean[5] >= .2)])
            for date in sorted({r["date"] for r in good}):
                group = [r for r in good if r["date"] == date]
                print(s, date, len(group), *np.sum([np.array(r["bits"])>0 for r in group], axis=0))
            if thin:
                print(s, "thin", len(thin), fmt(daily(thin).mean(axis=0)))
        if mode == "split":
            print(s, "PP SS PS SP", fmt(mean))
            for label in ("dev", "ms", "db"):
                for val in sorted({r[label] for r in good}):
                    group = [r for r in good if r[label] == val]
                    print(s, label, val, len(group), fmt(daily(group).mean(axis=0)))
            z = daily(good)
            loss = z[:, 0] - z[:, 1]
            omit = (loss.sum()-loss)/(len(z)-1)
            print(s, "leave one date out, past minus bracket", fmt([min(omit), max(omit)]))
            wins = np.array([np.array(r["bits"]) > 0 for r in good])
            print(s, "raw paired counts both pastOnly bracketOnly neither",
                  *[sum((wins[:,0] == x) & (wins[:,1] == y))
                    for x,y in ((1,1),(1,0),(0,1),(0,0))])
            if thin:
                print(s, "thin", len(thin), fmt(daily(thin).mean(axis=0)))
        if mode == "shift":
            print("mix A B noise delay conjugate")
            for i, label in enumerate([-4, -2, -1, 0, 1, 2, 4, "any"]):
                print(s, label, fmt(mean[6*i:6*i+6]))
        if mode == "decoy":
            coverage = len(good)/(12*len(supported))
            print(s, "eligible pairs / all", len(good)//12, len(supported),
                  "coverage, actual and decoy", fmt([coverage, *mean]))
            for date in sorted({v[2] for v in supported}):
                group = [r for r in good if r["date"] == date]
                print(s, date, len(group), *[sum(r["bits"][i]>0 for r in group) for i in (0,1)])
    fingerprint = bytes(int(k)+1 for r in rows for k in r["bits"])
    print("decision sha256", hashlib.sha256(fingerprint).hexdigest())


def run(mode, path, source, verify=False):
    if verify:
        import pf_verify as method
    else:
        assert hashlib.sha256((source/"cancel.py").read_bytes()).hexdigest() == PIN
        sys.path.insert(0, str(source.resolve()))
        import cancel as method
    with np.load(path) as d:
        rows = compute(d, method, mode)
        report(mode, rows, d["ledger"])


if __name__ == "__main__":
    run(sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]), "--verify" in sys.argv)
