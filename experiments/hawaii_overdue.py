"""d8115956. python -I hawaii_overdue.py beat_pace.py DATA_DIR"""
from collections import Counter
from datetime import datetime
import hashlib
import importlib.util
from pathlib import Path
import sys

import numpy as np

TICK = 100000
MINUTE = 60*TICK
PINS = {"beat_pace.py": "363c023e7faef3ca5395d737f7b236d013075a0435b137c66e42f0040afcb9a2",
        "beat-clicks.md5": "dc3f61c22729caebf280d5829c0ba186f3821a83dcff2c9241c792a294ce489c",
        "beat-pace.sha256": "a13697503e9a7f132166916511cc71c2eee1e57a9374e9ca9dbf08e7e03f9e2d"}


def source(reader):
    for name, digest in PINS.items():
        assert hashlib.sha256(reader.with_name(name).read_bytes()).hexdigest() == digest
    spec = importlib.util.spec_from_file_location("pinned_pace", reader)
    bp = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bp)
    return bp


def load(reader, root, date):
    pins = dict(line.split()[::-1] for line in reader.with_name("beat-pace.sha256").read_text().splitlines())
    path = root/"S08K"/f"{date}.npy"
    assert hashlib.sha256(path.read_bytes()).hexdigest() == pins[path.name]
    x = np.load(path, allow_pickle=False).astype(np.int64)
    assert x.shape[1] == 2 and np.all(np.diff(x[:, 0]) >= 0)
    stamps = []
    for line in reader.with_name("beat-clicks.md5").read_text().splitlines():
        _, name, day = line.split()
        if day == date:
            stamps.append(datetime.strptime("".join(Path(name).stem.split("_")[1:3]), "%Y%m%d%H%M%S"))
    starts = np.array([int((s-stamps[0]).total_seconds())*TICK for s in stamps])
    assert np.all(np.diff(starts) > 0)
    bad = np.flatnonzero(np.diff(starts) != MINUTE)
    ok = np.ones(len(starts), bool)
    ok[bad] = ok[bad+1] = False
    file = np.searchsorted(starts, x[:, 0], side="right")-1
    assert np.all(file >= 0) and np.all(x[:, 0] < starts[file]+MINUTE)
    print(date, "marks minutes warm-up through file (1-based) dropped files",
          len(x), len(starts), int(np.flatnonzero(ok)[3]+1), (np.flatnonzero(~ok)+1).tolist(), flush=True)
    return x, starts, ok, file


def tracker(bp, x, verify=False):
    # Save all alternative fits when each detection arrives. Never discard paths by future length.
    t, d = (x/(1e5, 1e4)).T
    paths, live, rivals = [], {}, {}
    for i, (now, delay) in enumerate(zip(t, d)):
        fits = []
        for k, (last, pos, rate, var, cov, vel) in list(live.items()):
            dt = now-last
            if dt > bp.FORGET:
                del live[k]
                continue
            pred = var+2*dt*cov+dt*dt*vel+bp.Q*bp.Q*dt**3/3
            err = delay-pos-rate*dt
            score = abs(err)/min(bp.SIGMAS*(pred+bp.R*bp.R)**.5, bp.CAP)
            if score < 1:
                fits.append((score, k, pred, err))
        if not fits:
            k = len(paths)
            paths.append([])
            live[k] = (now, delay, 0., bp.R*bp.R, 0., bp.R*bp.R)
        else:
            fits.sort()
            _, k, pred, err = fits[0]
            if len(fits) > 1:
                rivals[i] = frozenset(q[1] for q in fits[1:])
            last, pos, rate, var, cov, vel = live[k]
            dt = now-last
            c = cov+dt*vel+bp.Q*bp.Q*dt*dt/2
            v = vel+bp.Q*bp.Q*dt
            a, b = pred/(pred+bp.R*bp.R), c/(pred+bp.R*bp.R)
            live[k] = (now, pos+rate*dt+a*err, rate+b*err, (1-a)*pred, (1-a)*c, v-b*c)
        paths[k].append(i)
    if verify:
        pinned = bp.follow(t, d)
        eligible = {tuple(chain) for chain in paths if len(chain) >= 18}
        assert len(eligible) == len(pinned) and eligible == {tuple(a) for a in pinned}
        print("verified paths >=18, raw joins, multiple fits", len(eligible), len(x)-len(paths), len(rivals), flush=True)
    kept = []
    lookup = {}
    for k, raw in enumerate(paths):
        ix = np.array(raw, dtype=np.int64)
        path = ix[np.r_[True, np.diff(x[ix, 0]) > 3000]]
        kept.append(path)
        for j in range(17, len(path)):
            lookup[path[j]] = (k, j)
    return kept, lookup, rivals


def echo(a, b):
    def matches(x, y):
        windows = np.lib.stride_tricks.sliding_window_view(x[-37:], 12)
        return np.any((np.abs(windows-y[-12:]) < 150).sum(axis=1) >= 10)
    return matches(a, b) or matches(b, a)


def cue(x, files, paths, lookup, rivals, intervals, k, z, period, start):
    i = paths[k][z]
    t = x[:, 0]
    lo = t[i]+(start*period+9)//10
    hi = t[i]+min((start+4)*period, 16*period-TICK)//10
    assert 10*(hi-t[i]) <= 16*period-TICK
    split = distant = close = False
    for j in range(np.searchsorted(t, lo), np.searchsorted(t, hi, side="right")):
        if j not in lookup or lookup[j][0] == k:
            continue
        q, w = lookup[j]
        prev = paths[q][w-1]
        if files[prev] != files[j] or t[j]-t[prev] > 5*TICK:
            continue
        if echo(intervals[k][:z], intervals[q][:w]):
            continue
        split |= k in rivals.get(j, ())
        distant |= bool(abs(x[i, 1]-x[j, 1]) >= 5000)
        close |= bool(abs(t[j]-t[i]-period) <= 1500)
    return ("split" if split else "far" if distant else "ref", close)


def decisions(bp, x, starts, ok, files, cutoff=None):
    # For a truncated pass the caller supplies no rows after cutoff. Outcomes are never queried.
    paths, lookup, rivals = tracker(bp, x, cutoff is None)
    time = x[:, 0]
    intervals = [np.diff(time[p]) for p in paths]
    before = Counter()
    result, labels = {}, {}
    for i, (k, z) in lookup.items():
        p = paths[k]
        f = files[i]
        if not ok[f] or files[p[z-5]] != f:
            before["file"] += 1
            continue
        g = intervals[k][z-5:z]
        P = int(sorted(g)[2])
        err = max(abs(g-P))
        if min(g) < 25000 or max(g) > 150000 or 5*err > P:
            before["irregular"] += 1
            continue
        if 10*(starts[f]+MINUTE-time[i]) < 22*P+TICK:
            before["edge"] += 1
            continue
        horizon = 10*time[i]+16*P
        if cutoff is not None and horizon > 10*cutoff:
            continue
        if z+1 < len(p) and 10*time[p[z+1]] <= horizon:
            before["returned"] += 1
            continue
        main, close = cue(x, files, paths, lookup, rivals, intervals, k, z, P, 8)
        early, _ = cue(x, files, paths, lookup, rivals, intervals, k, z, P, 3)
        result[i] = (f, bool(10*err <= P), main, early, close, horizon)
        if cutoff is None:
            labels[i] = int(z+1 < len(p) and 18*P <= 10*(time[p[z+1]]-time[i]) <= 22*P)
    if cutoff is None:
        assert sum(before.values())+len(result) == len(lookup)
        print("18+ anchors", len(lookup), "exclusions", dict(before), "overdue", len(result), flush=True)
    return result, labels


def forecasts(ok, result, labels):
    n = hits = 0
    levels, successes = Counter(), Counter()
    warm = np.flatnonzero(ok)[3]
    scored = []
    seen = Counter()
    by_file = [[] for _ in ok]
    for idx in sorted(result):
        by_file[result[idx][0]].append(idx)
    for f, keys in enumerate(by_file):
        prior = (hits+1)/(n+2)
        for i in keys:
            _, calm, main, early, close, _ = result[i]
            if f <= warm:
                continue
            p = (successes[calm]+5*prior)/(levels[calm]+5)
            q = 1.5*p/(1+.5*p)
            y = labels[i]
            far = main == "far"
            update = [far, early == "far", far and not close]
            baseline = (y-p)**2
            delta = baseline-(y-q)**2
            scored.append([baseline]+[delta*int(flag) for flag in update])
            seen[main] += 1
            seen[main+"_hits"] += y
            for flag, name in zip(update[1:], ("early", "outside")):
                if flag:
                    seen[name] += 1
                    seen[name+"_hits"] += y
        for i in keys:
            calm = result[i][1]
            n += 1
            hits += labels[i]
            levels[calm] += 1
            successes[calm] += labels[i]
    assert n == len(result) and len(scored) == sum(seen[k] for k in ("split", "far", "ref"))
    print("warm test", n-len(scored), len(scored))
    print("test n/hit", *(f"{tag} {seen[tag]}/{seen[tag+'_hits']}" for tag in ("ref", "split", "far", "early", "outside")))
    return np.array(scored).reshape(-1, 4), seen["far"] >= 10 and seen["ref"] >= 20


def run(reader, data):
    bp = source(reader)
    days = []
    support = []
    for date in bp.HELD_OUT:
        x, starts, ok, files = load(reader, data, date)
        pred, labels = decisions(bp, x, starts, ok, files)
        for third in (1, 2):
            limit = int((starts[-1]+MINUTE)*third//3)
            stop = np.searchsorted(x[:, 0], limit, side="right")
            earlier, withheld = decisions(bp, x[:stop], starts, ok, files[:stop], limit)
            assert not withheld and earlier == {i: v for i, v in pred.items() if v[-1] <= 10*limit}
            print("prefix", third, "marks", stop, "identical decisions", len(earlier), flush=True)
        err, enough = forecasts(ok, pred, labels)
        if not len(err):
            print("no test rows, fails")
            return
        print("history Brier, gains main, earlier, outside", *np.round(err.mean(0), 9), flush=True)
        days.append(err)
        support.append(enough)
    grand = np.vstack(days).mean(0)
    dates = np.array([d.mean(0) for d in days])
    avg = dates.mean(0)
    without = [np.vstack([d for j, d in enumerate(days) if j != i]).mean(0)[1] for i in range(len(days))]
    print("pooled", sum(map(len, days)), *np.round(grand, 9))
    print("equal date", *np.round(avg, 9))
    print("drop dates in order", *np.round(without, 9))
    checks = [all(support), avg[1] >= .001, grand[1] > 0, min(without) > 0, avg[1] > avg[2],
              sum(dates[:, 1] > dates[:, 2]) >= 2, avg[3] > 0]
    print("coverage mean pooled omission timing timing-dates proximity", *checks, "pass", all(checks))


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
