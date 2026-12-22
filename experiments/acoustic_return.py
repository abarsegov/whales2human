"""Evaluate the two blind onset alarms on #908's return risk sets."""
from collections import Counter, defaultdict
from itertools import combinations
from math import comb, log, prod
from pathlib import Path
import sys

import numpy as np
import xlrd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import blind_start as b

e = b.e
MS, HZ = b.MS, b.HZ
PIN = "eafbf73d631ded17b92aed2ff31c1438aa707f1bd9c700850bd39706a88de23c"


def roster(info, root, manifest):
    e.check(manifest, PIN)
    api, _, _, paths, dates, _ = info
    sheets, recordings, rejected = {}, set(), set()
    for line in manifest.read_text().splitlines():
        h, name = line.split()
        assert Path(name).parent == Path("S04")
        path = root/"S04"/Path(name).name
        if path.suffix == ".flac":
            recordings.add(path.stem)
            if path in paths.values():
                e.check(path, h)
            continue
        e.check(path, h)
        sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
        rows = []
        for i in range(1, sheet.nrows):
            r = sheet.row_values(i)
            times = tuple(round(HZ*t) for t in r[4:] if t != "")
            assert len(times) == r[0] >= 2 and sorted(set(times)) == list(times)
            rows.append(api["Mark"](path.stem, i+1, r[1], times))
        sheets[path.stem] = sorted(rows, key=lambda a: a.t)
    assert len(recordings) == 27 and len(sheets) == 30
    for u, v in combinations([z for seq in sheets.values() for z in seq], 2):
        if u.clip[:5] != v.clip[:5]:
            continue
        if u.clip == v.clip and {u.role, v.role} == {0, 1}:
            if any(abs(a-c) <= 2*MS for a in u.times for c in v.times):
                rejected.add(u.clip)
        if u.clip[:6] != v.clip[:6] and u.role == v.role == 1 and len(u.gaps) == len(v.gaps):
            if all(abs(a-c) <= 2*MS for a, c in zip(u.gaps, v.gaps)):
                rejected.update((u.clip, v.clip))
    rejected.update(("sw140b_Coda_27", "sw143a_Coda_8"))
    use = {name for name, rows in sheets.items() if name in recordings-rejected
           and {z.role for z in rows} == {0, 1}}
    assert len(use) == 11 and use <= {path.stem for path in paths.values()}
    groups = {}
    baseline = defaultdict(Counter)
    for key, path in sorted(paths.items()):
        if path.stem not in use:
            continue
        x = e.sf.read(str(path), dtype="int16")[0].astype(np.int32)
        rows = sheets[path.stem]
        other = [z for z in rows if z.role == 0]
        focal = [z for z in rows if z.role == 1]
        sets, _ = api["decisions"](x, other, focal, 0, False)
        baseline[dates[key]].update(api["score"](sets, False))
        groups[key] = sets, {z.row: z.t for z in focal}
    for day, ref in zip(sorted(baseline), [(1839, 82, .03793), (1678, 51, -.01046)], strict=True):
        r = baseline[day]
        per = (r["base"]-r["screen"])/r["hits"]
        print("parent", day, r["clocks"], r["hits"], per, flush=True)
        assert (r["clocks"], r["hits"], round(per, 5)) == ref
    return groups


def alerts(info, root, phase):
    api, _, _, paths, dates, annotations = info
    stream = b.scan(paths, dates, phase, api["detected"])
    non, any_start, inside = b.targets(info, root)
    result = defaultdict(dict)
    for name, target in [("nonfocal", non), ("any", any_start)]:
        days = sorted(set(dates.values()))
        data = {d: b.panel(stream, target, any_start, inside, d) for d in days}
        for day, train in (days, days[::-1]):
            x, ys, n, _, _ = data[train]
            fitted, raw = b.fit(x, ys[0], data[day][0])
            cut = b.rank(fitted, ys[0], n[0])[0]
            keep = raw >= cut
            j = 0
            for key, item in stream.items():
                if dates[key] != day:
                    continue
                peaks, kinds = [], Counter()
                for k in item["peaks"]:
                    if keep[j]:
                        peaks.append(k)
                        kinds["A" if e.within(non[key], k) else
                              "other annotation" if e.within(annotations[key], k)
                              else "unmatched"] += 1
                    j += 1
                result[name][key] = peaks, kinds
            expected = {0: {"nonfocal": [20, 212], "any": [219, 216]},
                        300: {"nonfocal": [22, 188], "any": [214, 217]}}
            assert j == len(raw) and sum(keep) == expected[phase][name][days.index(day)]
    return result


def loss(hits, weights):
    # Count-weight recurrence grouped by equal weights, normalized against
    # direct enumeration on small groups and the parent's DP on all groups.
    k = sum(hits)
    if k == 0 or k == len(hits):
        return 0.
    coefs = [1.]+[0.]*k
    for weight, count in Counter(weights).items():
        expansion = [comb(count, j)*weight**j for j in range(min(k, count)+1)]
        coefs = np.convolve(coefs, expansion)[:k+1]
    if len(hits) <= 12:
        assert abs(coefs[k]-sum(prod(c) for c in combinations(weights, k))) <= 1e-7
    return log(coefs[k])-sum(log(w) for w, hit in zip(weights, hits) if hit)


def case_sets(api, sets, starts, alarms, index):
    rebuilt, pieces = {}, []
    for step, group in sets.items():
        items = []
        for w in group:
            t = starts[w.row]+step*200*MS
            near = any(200*MS <= t-u < 800*MS for u in alarms)
            older = any(2200*MS <= t-u < 2800*MS for u in alarms)
            future = any(400*MS <= u-t < 1000*MS for u in alarms)
            # At most 30 ms from peak to decision for this grid.
            usable = [u for u in alarms if u+30*MS <= t-170*MS]
            assert near == any(200*MS <= t-u < 800*MS for u in usable)
            z = w.weights[index]
            weights = (1., z, z, z*(1.5 if near else 1), z, z*(1.5 if older else 1),
                       z*(1.5 if future else 1))
            items.append(api["Wait"](w.row, w.hit, near, weights))
        rebuilt[step] = items
        val = [loss([w.hit for w in items], [w.weights[k] for w in items]) for k in (2, 3, 5, 6)]
        pieces.append((step, np.array(val)))
    scores = api["score"](rebuilt, False)
    assert np.allclose(sum(val for _, val in pieces),
                       [scores[k] for k in ("base", "screen", "older", "future")], rtol=0, atol=1e-8)
    return scores, pieces

def evaluate(info, grouped, blind, phase):
    api, dates = info[0], info[4]
    print("grid ms", phase//MS)
    for name, alarms in blind.items():
        for index in (2, 1):
            byclip = {}
            worst = {}
            for key, (sets, starts) in grouped.items():
                byclip[key], parts = case_sets(api, sets, starts, alarms[key][0], index)
                worst[key] = min((vals[0]-vals[1], step) for step, vals in parts)
            for day in sorted(set(dates.values())):
                clips = [k for k in grouped if dates[k] == day]
                summary, kinds = Counter(), Counter()
                for k in clips:
                    summary.update(byclip[k])
                    kinds.update(alarms[k][1])

                def gain(z):
                    return np.array([(z[m]-z["screen"])/z["hits"] for m in ("base", "older", "future")])

                delta = gain(summary)
                leave = np.array([gain(summary-byclip[k]) for k in clips])
                k = min(clips, key=worst.get)
                print(name, "base" if index == 2 else "pace", day, "steps/hits",
                      summary["flags"], summary["warned"], "gains", np.round(delta, 7),
                      "min", np.round(leave.min(axis=0), 7), "worst", k, worst[k][1],
                      round(float(worst[k][0]), 6), "pass", bool(np.all(delta>0) and np.all(leave>0)))
                if index == 2:
                    print("alarm labels", dict(kinds), flush=True)


def main(score, manifest, script, root):
    info = e.inventory(script, root, score, manifest)
    grouped = roster(info, root, score.with_name("files.sha256"))
    for phase in (0, 5*MS):
        evaluate(info, grouped, alerts(info, root, phase), phase)


if __name__ == "__main__":
    score, manifest, script, *paths = map(Path, sys.argv[1:])
    main(score, manifest, script, paths[0] if len(paths) == 1 else e.ea.Source(*paths))
