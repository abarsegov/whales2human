"""A source-rate limit and explicit one-source schedules for eight S09 marks."""
import csv
import hashlib
import io
import itertools
import math
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction as F
from pathlib import Path

import numpy as np

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
PINS = {
    "clicks": "3e87f2f5e5309a4ba319fc3d878bd9c79dab26c3e2634011b8ef4179eba60119",
    "buoys": "e2c1b58334afd401fc720371ef51886ce9b990c8e4654dc770160618f015d457",
    "zero-clicks": "3a1b2df43c5f2f114fba742eca14a5a0e1799d1d61278271ad363f2974c4567b",
    "zero-buoys": "e3bd0020a869ead181b955e63267806770b7065d613dc63f7ef9c7f1af516711",
}
C = F(14691, 10)
M = 10**6


def table(key):
    raw = (BASE / ("s09-3of4-pace-" + key + ".tsv")).read_bytes().replace(b"\r\n", b"\n")
    assert hashlib.sha256(raw).hexdigest() == PINS[key]
    return csv.DictReader(io.StringIO(raw.decode("utf8")), delimiter="\t")


@dataclass
class Pair:
    key: tuple
    ids: tuple
    tracks: tuple
    arrivals: tuple
    xyz: tuple

    @property
    def date(self):
        return self.key[2]

    @property
    def ref(self):
        return "ABCD".index(self.key[-1])

    @property
    def gaps(self):
        return [abs(a-b) for a, b in zip(self.arrivals[:4], self.arrivals[4:])]

    def limits(self, r=0, e=1, v=10):
        # Bounds on the emission interval in milliseconds.
        result = []
        for gap, pos in zip(self.gaps, self.xyz):
            s = C * F(gap, 1000)
            extra = 2 * C * e + 2000 * (F(pos[2]) + r)
            result.append(((s-extra)/(C+v), (s+extra)/(C-v)))
        return result

    def conflict(self):
        needed = [(a, b) for a, b in self.limits() if a > 0]
        return bool(needed and max(x for x, _ in needed) > min(y for _, y in needed))


def read():
    positions, trains = defaultdict(list), defaultdict(list)
    stats = Counter()
    for prefix in ("", "zero-"):
        def group(r):
            return (prefix, r["wave"], r["date"], r["file"], r["seg_start"], r["ref"])

        for r in table(prefix+"buoys"):
            coord = tuple((r[k+"_x"], r[k+"_y"], r[k+"_z"].lstrip("-")) for k in "ABCD")
            positions[group(r)].append((M*F(r["t0_rel"]), coord))
        for line, r in enumerate(table(prefix+"clicks"), 2):
            stats["total"] += 1
            tau = [r["tau_"+k+"_ms"] for k in "ABCD"]
            if r["is_3of4"] != "0" or not all(tau):
                stats["incomplete"] += 1
                continue
            times = tuple(round(M*F(r["t_rel_s"]) + 1000*F(x)) for x in tau)
            trains[group(r)].append((times["ABCD".index(r["ref"])], line, r["tid"], times))
    roster = []
    for key, events in trains.items():
        events.sort()
        for i, (t, a, k, u) in enumerate(events):
            for t2, b, j, z in events[i+1:]:
                if t2 > t+40000:
                    break
                if t2 == t:
                    continue
                if not positions[key]:
                    stats["missing"] += 1
                    continue
                xyz = min(positions[key], key=lambda item: abs(item[0]-t))[1]
                roster.append(Pair(key, (key[0], a, b), tuple(sorted([k, j])), u+z, xyz))
    return sorted(roster, key=lambda p: p.ids), stats


def anchor(roster, stats, show):
    chosen = [p for p in roster if p.limits()[p.ref][0] <= 0]
    counts = [len(roster), len(chosen), sum(max(a for a, b in p.limits()) <= 0 for p in chosen),
              sum(p.conflict() for p in chosen), sum(p.conflict() for p in roster)]
    if show:
        print("total incomplete missing", stats["total"], stats["incomplete"], stats["missing"])
        print("covered reference all_local two_pulse_fail_ref two_pulse_fail_all", *counts)
        print("selected by date", *sorted(Counter(p.date for p in chosen).items()))
        print("track groups", len({(p.key, p.tracks) for p in chosen}))
    assert counts == [336, 108, 3, 20, 163]
    assert (stats["total"], stats["incomplete"], stats["missing"]) == (15301, 1786, 13)
    return chosen


def check_controls():
    import bry_verify as V
    V._tests()
    # At a fixed buoy, a train alternates the paths it reveals. Check all
    # two-mark selections including copies and emissions far apart.
    tested = 0
    for depth in (9, 19):
        for floor in (25, 50, 100, 200, 300):
            pool = []
            for j in range(7):
                time = j*floor/1000
                src = [200+6*time, 0, 300-8*time]
                for path in (1, -1):
                    receiver = [(-1)**j*1.97, 0, path*depth]
                    arrival = time + math.dist(src, receiver)/float(C)
                    pool.append(round(M*arrival) + (999 if path == 1 else -999))
            for x, y in itertools.combinations(pool, 2):
                assert not V.vote(abs(y-x), str(depth), 2, 1, 10, floor)
                tested += 1
    assert V.vote(45000, "10", 2, 1, 10, 100)
    print("synthetic known one-source selections", tested, "false exclusions 0")


def summary(values):
    return [sum(x > lost for x in values) for lost in (0, 1)]


def rates(selected):
    import bry_verify as V
    check_controls()
    used, independent = set(), []
    track = defaultdict(list)
    for i, p in enumerate(selected):
        track[p.key, p.tracks].append(i)
        mark = {(p.ids[0], k) for k in p.ids[1:]}
        if not used.intersection(mark):
            independent.append(i)
            used.update(mark)
    major = sorted(track.values(), key=len, reverse=True)[:2]
    outside = sorted(set(range(len(selected))) - set(major[0]+major[1]))
    dates = np.array([p.date for p in selected])
    print("row-disjoint", len(independent), "outside two large groups", len(outside))
    for opt in ((2, 1, 10), (0, 1, 10), (5, 3, 20)):
        # Each finite entry is a ceiling on minimum emission spacing,
        # conditional on trusting this station's two marks.
        limits = [p.limits(*opt) for p in selected]
        threshold = [sorted(b if a > 0 else math.inf for a, b in row) for row in limits]
        first = [sorted(row[lost] for row in threshold)[len(selected)//2] for lost in (0, 1)]
        print("radius_m error_ms speed", *opt, "strict_majority_above_ms",
              *(f"{float(z):.6f}" for z in first))
        print("floor_ms histogram_0_to_4 any_vote two_votes")
        for floor in (25, 50, 100, 200, 300):
            freq = np.array([sum(x < floor for x in row) for row in threshold])
            for p, lim in zip(selected, limits):
                for g, pos, (lo, hi) in zip(p.gaps, p.xyz, lim):
                    assert (lo > 0 and hi < floor) == V.vote(g, pos[2], *opt, floor)
            print(floor, *np.bincount(freq, minlength=5), *summary(freq))
            if floor != 100:
                continue
            gate = np.mean(freq >= 2) > .5
            for d in sorted(set(dates)):
                yes = freq[dates == d]
                other = freq[dates != d]
                print(" date", d, len(yes), *summary(yes), "omit", len(other), *summary(other))
                gate &= np.mean(other >= 2) > .5
            equal = np.mean([np.mean(freq[k] >= 2) for k in track.values()])
            gate &= equal > .5 and np.mean(freq[outside] >= 2) > .5
            print(" disjoint", *summary(freq[independent]), "outside", *summary(freq[outside]),
                  f"equal_group_two={equal:.6f}", "majority_gate", bool(gate))
    print("Independent exact comparison of all 6480 station votes passed.")


def points(p):
    x, y = map(float, p.xyz[p.ref][:2])
    for radius in (0, 100, 300, 700, 1500, 3000):
        for deg in (range(0, 360, 30) if radius else [0]):
            theta = math.radians(deg)
            for depth in (100, 300, 600, 1000):
                yield x+radius*math.cos(theta), y+radius*math.sin(theta), depth


def paths(p):
    xyz = np.array(p.xyz, float)
    grid = np.array(list(points(p)))
    flags = np.array(list(itertools.product((0, 1), repeat=8)))
    stations = np.stack((xyz, xyz*[1, 1, -1]))
    transit = np.linalg.norm(grid[:, None, None, :]-stations[None, :, :, :], axis=3)
    transit *= M/float(C)
    times = np.array(p.arrivals)[None, None, :] - transit[:, flags, np.arange(8) % 4]
    return times, flags


def schedule(p, floor, backed=False):
    # Any two marks separated by <=1998 us in back-projected time must
    # share an emission at the tested floors. Wider spans cannot share.
    times, flags = paths(p)
    floor_us = floor*1000
    for ix in range(len(times)):
        x = times[ix]
        order = np.argsort(x, axis=1)
        values = np.take_along_axis(x, order, axis=1)
        gaps = np.diff(values, axis=1)
        seen = (gaps > 1998) & (gaps < floor_us - 1998)
        possible = ~seen.any(1)
        if backed:
            # Reject isolated times. The station check below sees each group.
            split = gaps > 1998
            possible &= ~(split[:, 0] | split[:, -1] | (split[:, :-1] & split[:, 1:]).any(1))
        for k in np.flatnonzero(possible):
            labels = np.cumsum(np.r_[0, gaps[k] > 1998])
            out = np.zeros(8, dtype=np.int64)
            prev = -10**15
            for label in range(labels[-1]+1):
                subset = order[k, labels == label]
                rays = {(i % 4, flags[k, i]) for i in subset}
                if backed and len({i % 4 for i in subset}) < 2:
                    break
                if len(rays) != len(subset):
                    break
                a = max(prev + floor_us, math.ceil(max(x[k, subset])-999))
                if a > min(x[k, subset])+999:
                    break
                out[subset] = a
                prev = a
            else:
                return ix, int(k), out.tolist()
    return None


def validate(p, floor, ix, k, t):
    import bry_verify as V
    flags = [int(b) for b in f"{k:08b}"]
    src = list(points(p))[ix]
    assert V.verify(list(p.arrivals), p.xyz, src, flags, t, floor)
    assert not any(a > 0 and b < floor for a, b in p.limits())
    assert all(not V.vote(g, pos[2], 0, 1, 10, floor) for g, pos in zip(p.gaps, p.xyz))
    assert not p.conflict() or len(set(t)) >= 3
    return max(abs(e + M/float(C) * math.dist(src, (float(pos[0]), float(pos[1]),
               (-1 if b else 1)*float(pos[2]))) - mark)
               for b, pos, e, mark in zip(flags, p.xyz*2, t, p.arrivals))


def witness(selected, backed=False):
    records = []
    for floor in ((25, 50) if backed else (25, 50, 100)):
        n, challenged, errors = Counter(), Counter(), []
        for p in selected:
            # Do not search candidates that already fail the necessary
            # snapshot condition. This does not affect grid coverage.
            if any(a > 0 and b < floor for a, b in p.limits()):
                continue
            example = schedule(p, floor, backed)
            if example is None:
                continue
            ix, k, t = example
            errors.append(validate(p, floor, ix, k, t))
            if backed:
                import bry_supported as alt
                assert 1 <= alt.possible(p.limits(), floor) <= len(set(t))
                assert all(len({j % 4 for j, v in enumerate(t) if v == z}) >= 2 for z in set(t))
            count = len(set(t))
            n[count] += 1
            if p.conflict():
                challenged[count] += 1
            name, a, b = p.ids
            records.append((floor, name or "ordinary", a, b, ix, k, int(p.conflict()),
                            *[z-p.arrivals[0] for z in t]))
        print("floor_ms", floor, "fits", sum(n.values()), "of_20", sum(challenged.values()),
              "pulses", sorted(n.items()), "conflict_pulses", sorted(challenged.items()),
              "max_us", f"{max(errors, default=0):.4f}")
    print("T_ms table line1 line2 grid flags original_conflict emission_us_relative_to_first_A")
    for row in records:
        print(*row)


def assignments(k):
    for matrix in itertools.product(itertools.combinations_with_replacement(range(k), 2), repeat=4):
        if all(sum(j in ab for ab in matrix) >= 2 for j in range(k)):
            yield matrix


def min_supported(segments, floor, options):
    unit = math.lcm(*(q.denominator for pair in segments for q in pair))
    intervals = [(int(lo*unit), int(hi*unit)) for lo, hi in segments]
    step = floor * unit
    for k, choices in enumerate(options, 1):
        for mat in choices:
            if any((a == b and low > 0) or (b-a)*step > high
                   for (a, b), (low, high) in zip(mat, intervals)):
                continue
            # d[i][j] is an upper bound for time[j] minus time[i].
            d = [[math.inf if i != j else 0 for j in range(k)] for i in range(k)]
            for i in range(1, k):
                d[i][i-1] = -step
            for (i, j), (lo, hi) in zip(mat, intervals):
                d[i][j] = min(d[i][j], hi)
                d[j][i] = min(d[j][i], -lo)
            for h in range(k):
                for i in range(k):
                    if d[i][h] < math.inf:
                        for j in range(k):
                            if d[h][j] < math.inf:
                                d[i][j] = min(d[i][j], d[i][h]+d[h][j])
            if all(d[i][i] >= 0 for i in range(k)):
                return k
    return 0


def support(selected):
    import bry_supported as alt
    options = [list(assignments(k)) for k in range(1, 5)]
    print("matrices", *map(len, options))
    for distances, expected in [((20, 20, 40, 40), 3), ((30, 50, 70, 150), 4),
                                ((30, 50, 70, 160), 0), ((25, 25, 25, 25), 2)]:
        bounds = [(F(v), F(v)) for v in distances]
        assert min_supported(bounds, 20, options) == alt.possible(bounds, 20) == expected
    print("r_m T_ms roster n rate_reject support_reject extra survivors_by_minimum_1_to_4")
    for r in (0, 2):
        for floor in (25, 50, 100):
            votes, sub, veto = [], [], []
            for p in selected:
                seg = p.limits(r)
                k = min_supported(seg, floor, options)
                assert k == alt.possible(seg, floor), (p.ids, k)
                votes.append(k)
                sub.append(p.conflict())
                veto.append(any(a > 0 and b < floor for a, b in seg))
                assert not veto[-1] or not k
            for key, which in [("all", [True]*len(votes)), ("original20", sub)]:
                c = np.bincount(np.array(votes)[which], minlength=5)
                prior = sum(np.array(veto)[which])
                print(r, floor, key, sum(c), prior, c[0], c[0]-prior, *c[1:])
    print("Independent enumeration agrees on all 648 minima including failures.")


def check_records(selected):
    import bry_supported as alt
    table = {p.ids: p for p in selected}
    assert len(table) == len(selected)
    for mode in ("witness", "backed"):
        rows = (BASE / ("bry-" + mode + ".txt")).read_text(encoding="utf8").splitlines()
        divider = next(i for i, s in enumerate(rows) if s.startswith("T_ms "))
        expected = {int(x.split()[1]): int(x.split()[3]) for x in rows[:divider]}
        used = set()
        for line in rows[divider+1:]:
            fld = line.split()
            assert len(fld) == 15
            prefix = "" if fld[1] == "ordinary" else fld[1]
            p = table[prefix, int(fld[2]), int(fld[3])]
            floor, ix, k, hard = map(int, [fld[0], *fld[4:7]])
            assert hard == int(p.conflict()) and (floor, p.ids) not in used
            used.add((floor, p.ids))
            times = [int(y)+p.arrivals[0] for y in fld[7:]]
            validate(p, floor, ix, k, times)
            if mode == "backed":
                assert 1 <= alt.possible(p.limits(), floor) <= len(set(times))
                for z in set(times):
                    assert len({i % 4 for i, y in enumerate(times) if y == z}) >= 2
        for floor, count in expected.items():
            assert count == sum(k == floor for k, _ in used)
        print(mode, len(used), "serialized schedules verified")


if __name__ == "__main__":
    mode, = sys.argv[1:]
    roster, stats = read()
    chosen = anchor(roster, stats, mode == "anchor")
    if mode == "anchor":
        pass
    elif mode == "rates":
        rates(chosen)
    elif mode == "witness":
        witness(chosen)
    elif mode == "support":
        support(chosen)
    elif mode == "backed":
        witness(chosen, True)
    elif mode == "check":
        check_records(chosen)
    else:
        raise SystemExit("unknown mode")
