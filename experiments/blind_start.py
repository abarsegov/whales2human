"""Transfer onset models between the two May dates, scoring all scanner triggers."""
from bisect import bisect_left
from collections import Counter, defaultdict
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit

sys.path.insert(0, str(Path(__file__).resolve().parent))
import early_sound as e

MS, HZ, TOL = e.MS, e.HZ, e.TOL


def features(dx, k, decision, previous):
    t = decision-25*MS
    assert k <= decision and t-75*MS >= 1
    amp = dx[k]
    level = np.log(float(amp))
    noise = np.log(max(1., np.median(dx[t-75*MS:t-25*MS])))
    lo = bisect_left(previous, k-2*HZ)
    past = previous[lo:]
    assert not past or past[-1] < k
    strong = next((j for j in reversed(past) if 2*int(dx[j]) >= amp), k-2*HZ)
    last = past[-1] if past else k-2*HZ
    near = [j for j in past if j >= k-500*MS]
    other = max([1]+[dx[j] for j in near])
    return [level, level**2, noise, level-noise, np.log1p(sum(j >= k-100*MS for j in near)),
            np.log1p(len(near)), np.log1p(len(past)), np.log1p((k-last)/MS),
            np.log1p((k-strong)/MS), level-np.log(other)]


def scan(paths, dates, phase, rule):
    out = {}
    for key, path in sorted(paths.items()):
        n, peaks, avail = e.grid(path, phase, rule)
        x = e.sf.read(str(path), dtype="int16")[0].astype(np.int32)
        dx = np.abs(np.diff(x, prepend=np.int32(0)))
        prev, rows = [], []
        for idx, k in enumerate(peaks):
            available = avail[k]
            assert not prev or avail[prev[-1]] < available
            row = features(dx, k, available, prev)
            if idx % 101 == 0:
                t = available-25*MS
                assert rule(x[:available+1], t)
                perturbed = dx[:available+1+HZ].copy()
                perturbed[available+1:] = 65535
                assert features(perturbed, k, available, prev) == row
                assert k == t-25*MS+np.argmax(perturbed[t-25*MS:available+1])
            rows.append(row)
            prev.append(k)
        assert all(v-u > 2*TOL for u, v in zip(peaks, peaks[1:]))
        out[key] = dict(x=np.asarray(rows), peaks=peaks, n=n, day=dates[key])
    assert sum(len(z["peaks"]) for z in out.values()) == (23880 if phase == 0 else 23926)
    return out


def targets(info, root):
    _, (m, d, r, labels, marks), may, _, _, _ = info
    oc = may.load_t465(root/"t465")
    _, sample, clips = may.worksheets(oc, root/"S04")
    any_start, inside, nonfocal = (defaultdict(list) for _ in range(3))
    for row in sample:
        tag, clip = clips[row["line"]]
        times = [round((t-clip*may.SHIFT*oc.U)*HZ/oc.U) for t in row["clicks"]]
        any_start[tag, clip].append(times[0])
        inside[tag, clip].extend(times[1:])
    for v in d.views:
        if v["cohort"] == "S04 wearer":
            for onset, *_ in v["cues"]:
                clip = int(onset//may.SHIFT)
                k = v["tag"], clip
                t = round((onset-clip*may.SHIFT)*HZ)
                nonfocal[k].append(t)
    for data in [any_start, inside, nonfocal]:
        for seq in data.values():
            seq.sort()
    assert sum(map(len, nonfocal.values())) == 241
    for k in nonfocal:
        assert not Counter(nonfocal[k])-Counter(any_start[k])
    return nonfocal, any_start, inside


def flags(peaks, marks, length, shift=0):
    events = sorted(t+shift for t in marks if 0 <= t+shift < length)
    n = len(events)
    y = []
    for k in peaks:
        cand = e.within(events, k)
        y.append(int(bool(cand)))
        if cand:
            events.remove(min(cand, key=lambda z: (abs(z-k), z)))
    assert n-len(events) == sum(y)
    return n, np.asarray(y)


def panel(scan_data, target, any_start, inside, day):
    total = 0
    cols = []
    truth = [[], [], []]
    n = np.zeros(3, int)
    kinds = []
    for key, item in scan_data.items():
        if item["day"] != day:
            continue
        total += item["n"]
        cols.extend(item["x"])
        for j, shift in enumerate((0, -HZ, HZ)):
            size, hits = flags(item["peaks"], target[key], item["n"], shift)
            truth[j].extend(hits)
            n[j] += size
        for k in item["peaks"]:
            kinds.append("onset" if e.within(any_start[key], k) else
                         "inside" if e.within(inside[key], k) else "unmatched")
    assert n[0] == sum(len(target[k]) for k in scan_data if scan_data[k]["day"] == day)
    return np.array(cols), np.asarray(truth), n, np.asarray(kinds), total/(HZ*60)


def fit(x, labels, test):
    mean = x.mean(axis=0)
    std = x.std(axis=0)
    std[std == 0] = 1.
    z = np.column_stack([np.ones(len(x)), (x-mean)/std])
    val = np.column_stack([np.ones(len(test)), (test-mean)/std])
    reg = np.r_[0., np.full(x.shape[1], 4.)]
    def objective(b):
        logit = z @ b
        cost = (np.logaddexp(0, logit)-labels*logit).sum()+.5*((reg*b) @ b)
        return cost, z.T @ (expit(logit)-labels)+reg*b
    b = np.zeros(z.shape[1])
    b[0] = np.log(labels.mean()/(1-labels.mean()))
    fit = minimize(objective, b, method="BFGS", jac=True,
                   options={"maxiter": 300, "gtol": 1e-7})
    assert np.max(abs(fit.jac)) <= 1e-4, fit.message
    return z @ fit.x, val @ fit.x


def rank(logits, y, n):
    order = np.argsort(-logits, kind="stable")
    s = logits[order]
    idx = np.flatnonzero(np.r_[s[:-1] > s[1:], True])
    hits = y[order].cumsum()[idx]
    f1 = 2*hits/(idx+1+n)
    precision = hits/(idx+1)
    ap = np.diff(np.r_[0, hits]) @ precision/n
    possible = np.any((precision >= .5) & (hits/n >= .5))
    return s[idx[np.argmax(f1)]], ap, possible

def run(info, root, phase):
    api, _, _, paths, dates, _ = info
    stream = scan(paths, dates, phase, api["detected"])
    non, starts, inside = targets(info, root)
    for name, target in [("nonfocal", non), ("any", starts)]:
        byday = {day: panel(stream, target, starts, inside, day) for day in sorted(set(dates.values()))}
        for day, (v, ys, size, kinds, mins) in byday.items():
            other, = [d for d in byday if d != day]
            x, labels, n, _, _ = byday[other]
            print("phase target day minutes triggers targets shifted targets matched", phase//MS, name, day,
                  round(mins, 3), len(v), size, sum(ys[0]))
            aps = []
            for model, end in [("level", 4), ("context", 10)]:
                fitted, raw = fit(x[:, :end], labels[0], v[:, :end])
                cut = rank(fitted, labels[0], n[0])[0]
                keep = raw >= cut
                _, ap, possible = rank(raw, ys[0], size[0])
                aps.append(ap)
                hits, left, right = ys[:, keep].sum(axis=1)
                alarms = int(sum(keep))
                mistakes = Counter(kinds[keep & (ys[0] == 0)].tolist())
                assert sum(mistakes.values()) == alarms-hits
                precision, recall = hits/max(1, alarms), hits/size[0]
                f1 = 2*hits/(size[0]+alarms)
                print(model, "cut alarms matched -1 +1", round(float(expit(cut)), 7), alarms,
                      hits, left, right, "precision recall F1 AP rate possible",
                      *(round(float(a), 6) for a in (precision, recall, f1, ap, alarms/mins)),
                      bool(possible), dict(mistakes))
            print("delta AP", round(float(aps[1]-aps[0]), 7), "pass",
                  bool(precision >= .5 and recall >= .5 and aps[1]-aps[0] >= .05
                       and hits > max(left, right)), flush=True)


if __name__ == "__main__":
    score, manifest, script, *paths = map(Path, sys.argv[1:])
    root = paths[0] if len(paths) == 1 else e.ea.Source(*paths)
    info = e.inventory(script, root, score, manifest)
    for phase in (0, 5*MS):
        run(info, root, phase)
