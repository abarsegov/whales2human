"""9752a6cb. python -I array_witness.py vertical_line.py DATA_DIR [--build]"""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import importlib.util
from pathlib import Path
import sys

import numpy as np

PIN = "038592c3be64a09ef62c4f9859105ee3743eb22d73e9b8f7d292f5294e2db1ee"
EXPECTED = [5, 5, 5, 6, 6, 4, 5, 4, 5, 6, 6, 6, 6, 6, 3, 5, 5, 7, 4, 7, 5, 1]


def source(code):
    assert sha256(code.read_bytes()).hexdigest() == PIN
    spec = importlib.util.spec_from_file_location("vertical_line", code)
    v = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(v)
    return v


def extract_one(job):
    v, audio, dest, h, build = job
    target = dest / (audio.stem+".npy")
    receipt = target.with_suffix(".ok")
    with audio.open("rb") as f:
        import hashlib
        assert hashlib.file_digest(f, "sha256").hexdigest() == h
    if build:
        data = v.clicks(v.read(audio))
        np.save(target, data, allow_pickle=False)
        receipt.write_text(h+" "+PIN+" "+sha256(target.read_bytes()).hexdigest(), encoding="ascii")
    assert receipt.read_text(encoding="ascii").split() == [h, PIN, sha256(target.read_bytes()).hexdigest()]
    a = np.load(target, allow_pickle=False)
    assert a.shape[1] == 8 and np.isfinite(a).all() and np.all(np.diff(a[:, 0]) > 0)
    return a


def extract(code, data, build):
    v = source(code)
    pinfile = code.with_name("vertical.sha256")
    pins = [x.split() for x in pinfile.read_text().splitlines() if x]
    assert len(pins) == 30 and len(set(h for h, _ in pins)) == 30
    assert sha256(("\n".join("  ".join(p) for p in pins)+"\n").encode()).hexdigest() == "a787d2cb39071b5a55dc0c79afe3e72a360d868d4a00fdf89e8cfc7921bef375"
    dest = data/"witness-cache"
    dest.mkdir(exist_ok=True)
    jobs = [(v, data/"S06V"/name, dest, digest, build) for digest, name in pins]
    rows = []
    with ThreadPoolExecutor(max_workers=2) as pool:
        for i, a in enumerate(pool.map(extract_one, jobs), 1):
            a[:, 0] += 60*(i-1)
            rows.append(np.column_stack([np.full(len(a), i), a]))
    return v, np.concatenate(rows)


def retained(v, rows):
    return [x for x in v.sources(rows) if np.median(x[:, v.D5]) > -10]


def census(v, chains):
    counts = []
    for m in range(int(max(x[-1, v.T] for x in chains)//60)+1):
        sets = [x[(x[:, v.T] >= m*60) & (x[:, v.T] < m*60+60)] for x in chains]
        places = []
        for x in sorted((s for s in sets if len(s) >= 5), key=len, reverse=True):
            pos = np.median(x[:, [v.D5, v.D4]], axis=0)
            if all(np.max(abs(pos-p)) >= 1 for p in places):
                places.append(pos)
        counts.append(len(places))
    return counts


def links(v, rows):
    # Work exclusively with 3/4/5, preserving the parent's returned order for ties.
    chains = retained(v, rows)
    loc = {r[v.T]: i for i, r in enumerate(rows)}
    assert len(loc) == len(rows)
    who = {loc[r[v.T]]: k for k, c in enumerate(chains) for r in c}
    assert len(who) == sum(map(len, chains))
    indices = sorted(who)
    times = [rows[i, v.T] for i in indices]
    n = Counter(chains=len(chains), retained=len(who))
    pairs = []
    for c in chains:
        for u, y in zip(c, c[1:]):
            if y[v.T] >= 1200:
                continue
            n["adjacent"] += 1
            if u[v.FILE] != y[v.FILE]:
                continue
            n["in_file"] += 1
            dt = y[v.T]-u[v.T]
            if not .4-1e-10 <= dt <= 5+1e-10:
                continue
            n["in_range"] += 1
            i, j = loc[u[v.T]], loc[y[v.T]]
            a = bisect_left(times, y[v.T]-5-1e-10)
            b = bisect_right(times, y[v.T]-.4+1e-10)
            rivals = [k for k in indices[a:b] if who[k] != who[j] and rows[k, v.FILE] == y[v.FILE]
                      and max(abs(rows[k, col]-u[col]) for col in (v.D4, v.D5)) >= 1-1e-10]
            if not rivals:
                continue
            latest = min(rivals, key=lambda k: (-rows[k, v.T], who[k]))
            nearest = min(rivals, key=lambda k: (round(abs(rows[k, v.T]-u[v.T]), 10),
                                                 -rows[k, v.T], who[k]))
            pairs.append((j, i, latest, nearest))
    n["with_rival"] = len(pairs)
    return n, np.array(sorted(pairs), dtype=int).reshape(-1, 4)


def score(v, rows, links_, alt, threshold, detail=False):
    I = links_[:, [0, 1, 3 if alt else 2]]
    quality = abs(rows[I, v.R1]) >= threshold
    keep = quality.all(1)
    print("rival", "closest age" if alt else "latest", "cut", threshold,
          "pass target, previous, rival, all", *quality.sum(0), keep.sum(), "/", len(I))
    if not keep.any():
        return False
    y, own, other = I[keep].T
    file = rows[y, v.FILE].astype(int)
    assert np.all(file == rows[own, v.FILE]) and np.all(file == rows[other, v.FILE])
    assert np.all(file == np.floor(rows[y, v.T]/60)+1)
    errors = abs(rows[own, v.D1]-rows[y, v.D1]), abs(rows[other, v.D1]-rows[y, v.D1])
    hit = np.column_stack(errors) <= 1+1e-10
    delta = hit[:, 0].astype(int)-hit[:, 1]
    same = [np.mean(rows[x, v.R1]*rows[y, v.R1] > 0) for x in (own, other)]
    print("pooled hits", *hit.sum(0), "delta", round(delta.mean(), 6),
          "median abs ms", *(round(float(np.median(z)), 5) for z in errors),
          "mean abs ms", *(round(float(z.mean()), 5) for z in errors))
    print("channel-1 sign agrees own/rival", *(round(float(z), 5) for z in same))
    if not detail:
        return bool(delta.mean() > 0)
    print("file, constructed, scored, own hit, rival hit, own only, rival only")
    qualified = []
    for f in range(1, 21):
        m = file == f
        print(f, int(sum(rows[I[:, 0], v.FILE] == f)), sum(m), *hit[m].sum(0),
              sum(delta[m] == 1), sum(delta[m] == -1))
        if m.sum() >= 10:
            qualified.append(hit[m].mean(0))
    if len(qualified) < 2:
        print("too few qualified minutes", len(qualified))
        return False
    a = np.array(qualified)
    d = a[:, 0]-a[:, 1]
    omit = (sum(d)-d)/(len(d)-1)
    print("equal-minute rates", *np.round(a.mean(0), 6), "difference", round(d.mean(), 6),
          "positive", sum(d > 0), "/", len(d), "omit range", *np.round([min(omit), max(omit)], 6))
    checks = [len(a) >= 10, keep.mean() >= .2, a[:, 0].mean() >= .70, d.mean() >= .30,
              (d > 0).mean() >= .8, min(omit) > 0, delta.mean() > 0]
    print("minutes coverage hit advantage signs omission pooled", *checks)
    return all(checks)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("code", type=Path)
    p.add_argument("data", type=Path)
    p.add_argument("--build", action="store_true")
    args = p.parse_args()
    v, rows = extract(args.code, args.data, args.build)
    counts = census(v, retained(v, rows))
    print("source replay", len(rows), counts, flush=True)
    assert len(rows) == 28790 and counts == EXPECTED
    n, L = links(v, rows)
    other = rows.copy()
    other[:, [v.D1, v.R1]] = rows[np.random.default_rng(1).permutation(len(rows))][:, [v.D1, v.R1]]
    n2, L2 = links(v, other)
    assert n == n2 and np.array_equal(L, L2)
    print("scramble invariant", dict(n))
    main_ok = score(v, rows, L, False, .7, True)
    alt_ok = score(v, rows, L, True, .7)
    strict_ok = score(v, rows, L, False, .85)
    print("pass", main_ok and alt_ok and strict_ok)


if __name__ == "__main__":
    main()
