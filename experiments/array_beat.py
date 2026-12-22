"""9011d2c7. python -I array_beat.py vertical_line.py vertical_line_updated.py data"""
from collections import Counter
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import array_rival as ar

FS = 48000
MINUTE = FS*60


def online(v, rows, queries):
    """Stop at each landmark, before consuming the next detection."""
    chains, active = {}, {}
    j = 0
    for horizon, i in sorted(queries):
        while j < len(rows) and 10*round(rows[j, v.T]*FS) <= horizon:
            x = rows[j]
            t = x[v.T]
            if min(abs(x[v.R4]), abs(x[v.R5])) >= .7 and max(abs(x[v.D4]), abs(x[v.D5])) < 18:
                choices = []
                q = x[[v.D5, v.D4]]
                for k, (s, loc) in list(active.items()):
                    if t-s > 25:
                        del active[k]
                        continue
                    miss = max(abs(q-loc))
                    if hasattr(v, "SAME"):
                        if miss < v.SAME:
                            choices.append((-s, k))
                    elif miss < .35+.03*(t-s):
                        choices.append((miss/(.35+.03*(t-s)), k))
                if choices:
                    k = min(choices)[1]
                    active[k] = t, .6*active[k][1]+.4*q
                else:
                    k = len(chains)
                    active[k] = t, q
                    chains[k] = []
                chains[k].append(j)
            j += 1
        yield i, j, chains


def context(v, rows, chains):
    last, keys, pose = {}, {}, {}
    for k, path in chains.items():
        for n, i in enumerate(path):
            last[i] = path[n-1] if n else None
            keys[i] = k
            v2 = rows[i, [v.D5, v.D4]]
            pose[i] = .6*pose[last[i]]+.4*v2 if n else v2
    return last, keys, pose


def feature(v, rows, time, info, i, period, early):
    last, keys, pose = info
    start, stop = (3, 7) if early else (8, 12)
    # Integer tenths of a sample keep the endpoints exact.
    lo = 10*time[i]+start*period
    hi = 10*time[i]+min(stop*period, 16*period-FS)
    assert hi < 10*time[i]+16*period
    possible = distant = corroborated = False
    count = 0
    for j in range(np.searchsorted(time, (lo+9)//10), np.searchsorted(time, hi//10, side="right")):
        if j not in keys or keys[j] == keys[i]:
            continue
        p = last[j]
        if p is None or rows[p, v.FILE] != rows[j, v.FILE] or time[j]-time[p] > 5*FS:
            continue
        count += 1
        d = rows[j, [v.D5, v.D4]]
        limit = getattr(v, "SAME", .35+.03*(rows[j, v.T]-rows[i, v.T]))
        if max(abs(d-pose[i]))/limit < 1:
            possible = True
        elif max(abs(np.rint(48*(d-rows[i, [v.D5, v.D4]])))) >= 48:
            distant = True
            if (min(abs(rows[i, v.R1]), abs(rows[j, v.R1])) >= .7
                    and round(48*abs(rows[j, v.D1]-rows[i, v.D1])) > 96):
                corroborated = True
    return ("split" if possible else "far" if distant else "ref",
            corroborated and not possible, count)


def decisions(v, rows, paths=None, return_keys=False):
    time = np.rint(rows[:, v.T]*FS).astype(np.int64)
    assert np.all(np.diff(time) > 0)
    if paths is None:
        paths, _ = ar.replay(v, rows)
    info = context(v, rows, paths)
    drop, kept, queries = Counter(), {}, []
    for k, path in paths.items():
        for z, i in enumerate(path):
            f = int(rows[i, v.FILE])
            if z < 5 or rows[path[z-5], v.FILE] != f:
                drop["history"] += 1
                continue
            gaps = np.diff(time[path[z-5:z+1]])
            P = int(np.median(gaps))
            deviation = max(abs(gaps-P))
            if min(gaps) < FS//4 or max(gaps) > FS*3//2 or 5*deviation > P:
                drop["irregular"] += 1
                continue
            if 10*time[i]+22*P+FS > 10*f*MINUTE:
                drop["edge"] += 1
                continue
            gap = time[path[z+1]]-time[i] if z+1 < len(path) else 1000*FS
            queries.append((10*time[i]+16*P, i))
            if 10*gap <= 16*P:
                drop["already returned"] += 1
                continue
            hit = int(18*P <= 10*gap <= 22*P)
            actual = feature(v, rows, time, info, i, P, False)
            earlier = feature(v, rows, time, info, i, P, True)
            kept[i] = (f, bool(10*deviation <= P), actual, earlier, hit, P)
    # Second pass: all qualifying landmarks including those with early returns.
    # The row array is truncated before deciding if B is overdue or measuring A.
    verified = set()
    for i, end, truncated in online(v, rows, queries):
        key = info[1][i]
        assert i in truncated[key]
        if truncated[key][-1] != i:
            assert i not in kept
            continue
        short = {k: path for k, path in truncated.items() if time[path[-1]] >= time[i]}
        check = context(v, rows[:end], short)
        P = int(np.median(np.diff(time[short[key][-6:]])))
        assert P == kept[i][-1]
        for early in (False, True):
            assert kept[i][2+int(early)] == feature(v, rows[:end], time[:end], check, i, P, early)
        verified.add(i)
    assert verified == set(kept) and sum(drop.values())+len(kept) == sum(map(len, paths.values()))
    print("accepted marks", sum(map(len, paths.values())), "exclusions", dict(drop))
    print("landmarks checked by prefix replay", len(queries), "eligible", len(kept))
    if return_keys:
        return {k: kept[k] for k in sorted(kept)}
    return [kept[k] for k in sorted(kept)]


def evaluate(kept):
    n = y = 0
    cell = Counter()
    wins = Counter()
    scores, used, files, outcome, baseline = [], [], [], [], []
    print("file n hits ref split far earlyFar clearFar totalBrierSaved")
    for f in range(1, 19):
        group = [item for item in kept if item[0] == f]
        base = (1+y)/(2+n)
        saved, markers, hits = [], [], []
        for _, calm, cue, before, hit, _ in group:
            p = (wins[calm]+5*base)/(cell[calm]+5)
            high = 1.5*p/(1+.5*p)
            gain = (p-hit)**2-(high-hit)**2
            flag = np.array([cue[0] == "ref", cue[0] == "split", cue[0] == "far",
                             before[0] == "far", cue[1]])
            assert flag[:3].sum() == 1
            saved.append(gain*flag)
            markers.append(flag)
            hits.append(hit)
            if f > 4:
                scores.append(gain*flag)
                used.append(flag)
                files.append(f)
                outcome.append(hit)
                baseline.append((p-hit)**2)
        print(f, len(group), sum(hits), *np.array(markers, int).reshape(-1, 5).sum(0),
              round(float(np.array(saved).reshape(-1, 5)[:, 2].sum()), 6))
        for _, calm, _, _, hit, _ in group:
            n += 1
            y += hit
            cell[calm] += 1
            wins[calm] += hit
    if not files:
        print("no test opportunities, failed")
        return
    gain = np.array(scores)
    flag = np.array(used)
    files, outcome = np.array(files), np.array(outcome)
    print("test opportunities, hits, baseline Brier", len(files), sum(outcome), np.mean(baseline))
    for j, name in enumerate(("reference", "possible split", "separated", "earlier", "corroborated")):
        print(name, "n hit files", sum(flag[:, j]), sum(outcome[flag[:, j]]), len(set(files[flag[:, j]])))
    print("Brier gain on all test returns: split, separated, earlier, corroborated")
    pooled = gain.mean(0)
    by = np.array([gain[files == f].mean(0) for f in sorted(set(files))])
    print("pooled", *np.round(pooled[1:], 8))
    print("equal nonempty files", *np.round(by.mean(0)[1:], 8))
    minimum = -np.inf
    if len(by) > 1:
        drop = [gain[files != f, 2].mean() for f in sorted(set(files))]
        minimum = min(drop)
        print("omit one file separated min max", minimum, max(drop))
    checks = [sum(flag[:, 2]) >= 10, len(set(files[flag[:, 2]])) >= 3, sum(flag[:, 0]) >= 20,
              pooled[2] >= .001, by[:, 2].mean() > 0, minimum > 0, pooled[2] > pooled[3],
              sum(flag[:, 4]) >= 5 and pooled[4] > 0]
    print("coverage files reference gain equal deletion timing corroboration", *checks, "pass", all(checks))


if __name__ == "__main__":
    evaluate(decisions(*ar.inputs(*map(Path, sys.argv[1:]))))
