"""Compare which marked nonfocal onsets a timely alarm keeps within each clip."""
from collections import Counter, defaultdict
from pathlib import Path
import sys

import numpy as np
import xlrd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import acoustic_return as w
import separate_onset as s

b, e, MS = w.b, w.e, w.MS
STEP = MS*200
DRAWS = 50000


def alarms(info, root, phase):
    api, _, _, files, dates, _ = info
    stream = b.scan(files, dates, phase, api["detected"])
    data = b.targets(info, root)
    days = sorted(set(dates.values()))
    panel = {d: s.panels(stream, *data, d) for d in days}
    out = {}
    for day, other in zip(days, days[::-1]):
        scores, chosen, _ = s.scores(panel[other], panel[day][0])
        u, cut = scores["conditional"]
        picked = u >= cut
        i = 0
        for key, item in stream.items():
            if dates[key] != day:
                continue
            k = np.array(item["peaks"])
            j = i+len(k)
            out[key] = item["peaks"], k[chosen[i:j]].tolist(), k[picked[i:j]].tolist()
            i = j
        assert i == len(chosen)
        index = days.index(day)
        assert sum(chosen) == ([219, 216] if not phase else [214, 217])[index]
        assert sum(picked) == ([60, 66] if not phase else [73, 64])[index]
    return out


def symmetric(weights, k):
    v = np.zeros(k+1)
    v[0] = 1.
    for wt in weights:
        v[1:] += wt*v[:-1]
    return v[k]


def residual(group):
    y = np.array([int(r.hit) for r in group])
    k = int(sum(y))
    assert 0 < k < len(group)
    wt = np.array([r.weights[2] for r in group])
    p = np.array([a*symmetric(np.delete(wt, i), k-1) for i, a in enumerate(wt)])/symmetric(wt, k)
    assert (p > 0).all() and (p < 1).all() and abs(sum(p)-k) < 1e-9
    direction = np.sin(np.arange(len(group))+1)
    h = 1e-5
    f = lambda delta: w.loss(y.tolist(), (wt*np.exp(delta*direction)).tolist())
    assert abs((f(-h)-f(h))/(2*h)-(y-p)@direction) < 1e-7
    return y-p


def cases(sets, info):
    out, totals = defaultdict(list), Counter()
    for clip, (groups, starts) in sorted(sets.items()):
        path = info[3][clip]
        day = info[4][clip]
        sh = xlrd.open_workbook(str(path.with_suffix(".xls"))).sheet_by_index(0)
        marks = [round(sh.cell_value(j, 4)*e.HZ) for j in range(1, sh.nrows) if sh.cell_value(j, 1) == 0]
        assert len(set(marks)) == len(marks)
        raw = e.sf.read(str(path), dtype="int16")[0].astype(np.int32)
        dx = np.abs(np.diff(raw, prepend=np.int32(0)))
        steps = defaultdict(list)
        used = Counter()
        for j, group in groups.items():
            if len(set(r.hit for r in group)) < 2:
                continue
            for r, value in zip(group, residual(group), strict=True):
                t = starts[r.row]+STEP*j
                for a in marks:
                    if STEP <= t-a < 4*STEP:
                        pair = j, r.row
                        used[pair] += 1
                        steps[a].append((pair, int(r.hit), value))
        totals[day] += len(marks)
        rows = []
        for a, entries in steps.items():
            pk = int(max(dx[max(1, a-e.TOL):a+e.TOL+1]))
            rows.append(dict(clip=clip, a=a, count=len(entries), amp=pk,
                             hits=sum(h for _, h, _ in entries),
                             score=sum(r for _, _, r in entries),
                             shared=any(used[p] > 1 for p, _, _ in entries)))
        if rows:
            mid = np.median([r["amp"] for r in rows])
            for r in rows:
                r["level"] = r["amp"] > mid
        print("clip", clip, "all eligible shared-steps", len(marks), len(rows),
              sum(n > 1 for n in used.values()))
        out[day].extend(rows)
    return out, totals


def compare(rows, model, control, rng):
    groups = defaultdict(list)
    for r in rows:
        if control == "exclusive" and r["shared"]:
            continue
        groups[r["clip"], r.get(control)].append(r)
    per = Counter()
    expected, variance, exchange = 0., 0., 0
    values = np.zeros(DRAWS)
    for (clip, _), rr in sorted(groups.items()):
        n = len(rr)
        x = np.array([r["score"] for r in rr])
        mask = np.array([r[model] for r in rr], dtype=bool)
        k = int(mask.sum())
        expected += x.mean()*k
        per[clip] += 0.
        if k == 0 or k == n:
            continue
        exchange += n
        change = x[mask].sum()-x.mean()*k
        per[clip] += change
        variance += k*(n-k)/(n-1)*x.var()
        if control == "clip_only":
            index = np.argpartition(rng.random((DRAWS, n)), k-1, axis=1)[:, :k]
            values += x[index].sum(axis=1)-x.mean()*k
    diff = sum(per.values())
    assert abs(expected+diff-sum(r["score"] for rr in groups.values() for r in rr if r[model])) < 1e-8
    record = [expected, diff, np.sqrt(variance), diff-max(per.values(), default=0.)]
    if control == "clip_only":
        assert abs(values.mean()) < 7*np.sqrt(variance/DRAWS)+1e-10
        record += [np.quantile(values, .95), np.mean(values >= diff-1e-10)]
    print(control, exchange, *(round(float(t), 6) for t in record))


def run(info, root, sets):
    rng = np.random.default_rng(938518)
    data, n = cases(sets, info)
    for phase in (0, 5*MS):
        sound = alarms(info, root, phase)
        for day, rows in sorted(data.items()):
            for r in rows:
                for label, stream in zip(("peak", "any", "product"), sound[r["clip"]], strict=True):
                    r[label] = bool(e.within(stream, r["a"]))
            print("grid date total eligible shared", phase//MS, day, n[day], len(rows),
                  sum(r["shared"] for r in rows))
            for model in ("any", "product"):
                for keep in (True, False):
                    cohort = [r for r in rows if r[model] == keep]
                    print(model, keep, "marks steps hits residual", len(cohort), sum(r["count"] for r in cohort),
                          sum(r["hits"] for r in cohort), round(sum(r["score"] for r in cohort), 6))
                for control in ("clip_only", "count", "peak", "level", "exclusive"):
                    compare(rows, model, control, rng)
                print(flush=True)


if __name__ == "__main__":
    score, manifest, script, *paths = map(Path, sys.argv[1:])
    root = paths[0] if len(paths) == 1 else e.ea.Source(*paths)
    info = e.inventory(script, root, score, manifest)
    grouped = w.roster(info, root, score.with_name("files.sha256"))
    run(info, root, grouped)
