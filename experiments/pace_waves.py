"""Retrospective waveform check of close arrivals in T-1469 forecast histories."""
import argparse
import csv
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
from itertools import chain, combinations, product
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import pace_support as parent

FS = 100_000
CHANNELS = ("A", "B", "C", "Top")


@dataclass(frozen=True)
class Pair:
    date: str
    window: int
    station: str
    first: int
    second: int
    ordinary: int


def used(track, t0):
    """Endpoints used to form the past log median intervals, including left edges."""
    out = set()
    for (u, i, _), (v, j, _) in zip(track, track[1:]):
        x, y = u / 1e6, v / 1e6
        for start in (t0 - 20, t0 - 10):
            if start <= y < start + 10 and x >= start - 2 and .25 <= y-x <= 2:
                out.update((i, j))
    return out


def neighbor(track, anchor, second, station, cutoff):
    t, i, a = anchor
    options = []
    for u, j, b in track:
        if j in (i, second) or station not in b or b[station] > cutoff:
            continue
        if (250_000 <= abs(t-u) <= 2_000_000 and
                250_000 <= abs(a[station]-b[station]) <= 2_000_000):
            options.append((abs(t-u), j))
    return min(options)[1] if options else 0


def enumerate_pairs(verbose=False):
    rows, clicks, buoys = parent.load_data()
    keep, one, double, within, ready, _ = parent.masks(rows, clicks, buoys, "primary")
    assert tuple(map(sum, (keep, one, double, within, ready))) == (70, 135, 107, 35, 134)
    grouped = parent.index_clicks(clicks)
    snaps = {(parent.key(b), b["t0_rel"]): b for b in buoys}
    pool = {"within": {}, "cross": {}}
    local, ref, short, incomplete = set(), set(), set(), set()
    affected, by_side = set(), defaultdict(set)
    by_date, touches = Counter(), Counter()
    for w, row in enumerate(rows, 1):
        if not (within[w-1] or keep[w-1]):
            continue
        kind = "within" if within[w-1] else "cross"
        key = parent.key(row)
        rtime = int(row["t0_rel"])
        clock = rtime * 10**6
        cutoff = clock + 599_000
        gaps = parent.forbidden(snaps[key, row["t0_rel"]], 100, 2, 1, 10)
        full = [grouped[key, row["tid_"+s]] for s in "ab"]
        tracks = [[v for v in train if clock - 20_000_000 <= v[0] < clock] for train in full]
        owner = {i: k for k, train in enumerate(tracks) for _, i, _ in train}
        endpoints = used(full[0], rtime) | used(full[1], rtime)
        if kind == "within":
            by_date[row["date"]] += 1
            candidates = chain.from_iterable(combinations(t, 2) for t in tracks)
        else:
            candidates = product(*tracks)
        found = 0
        for left, right in candidates:
            first, second = sorted((left, right))
            t, i, a = first
            u, j, b = second
            stations = [s for s in sorted(a.keys() & b.keys())
                        if max(a[s], b[s]) <= cutoff and abs(a[s]-b[s]) in gaps[s]]
            if not stations:
                continue
            found += 1
            ids = tuple(sorted((i, j)))
            if kind == "within":
                local.update((ids, s) for s in stations)
                if row["ref"] in stations:
                    ref.add(ids)
                if u-t < 100_000:
                    short.add(ids)
                if min(len(a), len(b)) == 3:
                    incomplete.add(ids)
                if endpoints.intersection(ids):
                    affected.add(w)
                    by_side["AB"[owner[i]]].add(w)
                    touches[row["date"]] += 1
            if ids not in pool[kind]:
                s = stations[0]
                k = neighbor(tracks[owner[i]], first, j, s, cutoff)
                pool[kind][ids] = Pair(row["date"], w, s, i, j, k)
        assert found >= (1 if kind == "within" else 2)
    if verbose:
        print("Primary timing flags reproduced and independently checked on 140 histories.")
        print(f"within windows=35 unique pairs={len(pool['within'])} station-pairs={len(local)}")
        print(f"any reference hit={len(ref)} reference gap <100 ms={len(short)} "
              f"any three-station pick={len(incomplete)}")
        print(f"within windows touching a used interval={len(affected)} "
              f"A={len(by_side['A'])} B={len(by_side['B'])}")
        for d in sorted(by_date):
            print(d, "within windows", by_date[d], "used pair-window incidences", touches[d])
        print(f"cross pool among 70 retained windows={len(pool['cross'])}")
    assert len(pool["cross"]) == 218
    return pool, clicks


def choose(pool):
    for kind, pairs in pool.items():
        queues = defaultdict(list)
        for (a, b), pair in pairs.items():
            rank = sha256(f"{kind}:{a}:{b}".encode("ascii")).digest()
            queues[pair.date].append((rank, pair))
        for q in queues.values():
            q.sort(key=lambda x: x[0], reverse=True)
        taken = set()
        while any(queues.values()) and len(taken) < 48:
            for d in sorted(queues):
                while queues[d] and len(taken) < 48:
                    pair = queues[d].pop()[1]
                    if taken.intersection((pair.first, pair.second)):
                        continue
                    taken.update((pair.first, pair.second))
                    yield kind, pair
                    break


def timing(cache):
    enumerate_pairs(True)


def position(clicks, idx, s):
    c = clicks[idx-1]
    t = (Fraction(c["seg_start"]) + Fraction(c["t_rel_s"]) +
         Fraction(c["tau_"+s+"_ms"]) / 1000)
    assert Fraction(c["t_abs_s"]) == Fraction(c["seg_start"]) + Fraction(c["t_rel_s"])
    return c["file"], s, round(t * FS)


def markers(pair):
    return [i for i in (pair.first, pair.second, pair.ordinary) if i]


def requests():
    pool, clicks = enumerate_pairs()
    pairs = list(choose(pool))
    files, jobs = set(), set()
    for _, p in pairs:
        for i in markers(p):
            name, s, t = position(clicks, i, p.station)
            files.add(name)
            for sec in range((t-1000)//FS, (t+1999)//FS+1):
                jobs.update((name, s, ch, sec) for ch in CHANNELS)
    checks = {}
    with (ROOT / "s09-3of4-pace-slices.tsv").open(encoding="utf8") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            name = row["file"]
            if name not in files or name in checks or not row["scope"].startswith("10s_window"):
                continue
            station = row["channel"].split("/")[1][-1]
            assert row["channel"] == f"recorders/Rec-{station}/channels/Tetra-Top"
            start, end = map(int, (row["first_sample"], row["last_sample"]))
            assert start % FS == 0 and end-start == 10*FS
            keys = [(name, station, "Top", i) for i in range(start//FS, end//FS)]
            checks[name] = (keys, row["sha256"])
            jobs.update(keys)
    assert set(checks) == files
    return pairs, clicks, sorted(jobs), checks


def sample(cache):
    pairs, clicks, jobs, checks = requests()
    print(f"needs {len(jobs)} one-second chunks across {len(checks)} files including checks")
    for kind in ("within", "cross"):
        these = [p for label, p in pairs if label == kind]
        controls = [p.ordinary for p in these if p.ordinary]
        ends = {i for p in these for i in (p.first, p.second)}
        assert len(ends) == 2*len(these)
        print(kind, len(these), "by date", sorted(Counter(p.date for p in these).items()))
        print("ordinary", len(controls), "unique", len(set(controls)),
              "also endpoint in kind", len(ends.intersection(controls)))
    all_ids = [i for _, p in pairs for i in markers(p)]
    print("uses", len(all_ids), "distinct rows", len(set(all_ids)))
    print("kind date history_1based buoy first_row second_row ordinary_row_or_0")
    for kind, p in pairs:
        print(kind, p.date, p.window, p.station, p.first, p.second, p.ordinary)


def download(cache):
    import pwv_fetch
    _, _, jobs, _ = requests()
    pwv_fetch.fetch(cache, jobs)


def provenance(cache, show=False):
    from pwv_fetch import path
    pairs, clicks, jobs, checks = requests()
    for name, (keys, expected) in sorted(checks.items()):
        digest = sha256(b"".join(path(cache, *j).read_bytes() for j in keys)).hexdigest()
        if digest != expected:
            raise ValueError(f"published Top control mismatch for {name}")
        if show:
            print("T-1469 confirmed", name, keys[0][1], keys[0][3], digest)
    manifest = []
    for j in jobs:
        file = path(cache, *j)
        data = file.read_bytes()
        assert len(data) == 400_000
        h = sha256(data).hexdigest()
        assert h == file.with_name(file.name+".sha256").read_text("ascii").strip()
        manifest.append(" ".join(map(str, (*j, h))))
    signature = sha256(("\n".join(manifest)+"\n").encode("ascii")).hexdigest()
    if show:
        print("manifest", len(jobs), signature)
        print("file station element second sha256")
        print(*manifest, sep="\n")
    return pairs, clicks, signature


def source(cache):
    provenance(cache, show=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("timing", "sample", "download", "source", "waves"))
    parser.add_argument("--cache", type=Path, default=Path("audio-cache"))
    args = parser.parse_args()
    globals()[args.mode](args.cache)
