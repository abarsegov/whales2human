# Independent Newton reconstruction on the zero-phase grid. See blind-start.md.
from pathlib import Path
from collections import defaultdict
from bisect import bisect_left, bisect_right
import sys
import numpy as np
import soundfile as sf
sys.path.insert(0, str(Path(__file__).resolve().parent))
import early_sound as e
import end_availability as ea
score, manifest, script, *paths = map(Path, sys.argv[1:])
root = paths[0] if len(paths) == 1 else ea.Source(*paths)
api, parent, may, files, dates, annotations = e.inventory(script, root, score, manifest)
oc = may.load_t465(root / 't465')
_, sample, clips = may.worksheets(oc, root / 'S04')
starts = defaultdict(list)
for z in sample:
    tag, clip = clips[z['line']]
    starts[tag, clip].append(round((z['clicks'][0] - clip * may.SHIFT * oc.U) * e.HZ / oc.U))
m, d, r, labels, marks = parent
keys = [v['tag'] for v in d.views for _ in v['cues']]
focal = defaultdict(list)
for i in np.flatnonzero(labels == 'S04 wearer'):
    clip = int(d.start[i] // may.SHIFT)
    focal[keys[i], clip].append(round((marks[i][0] - clip * may.SHIFT) * e.HZ))
print('targets', sum(map(len, starts.values())), sum(map(len, focal.values())), flush=True)
X = []
D = []
Y = [[], []]
totals = [defaultdict(int), defaultdict(int)]
for key, path in sorted(files.items()):
    n, peaks, available = e.grid(path, 0, api['detected'])
    x, _ = sf.read(str(path), dtype='int16')
    dx = np.abs(np.diff(x.astype(np.int32), prepend=0))
    amps = dx[peaks]
    used = [set(), set()]
    tg = [sorted(starts[key]), sorted(focal[key])]
    for j, tar in enumerate(tg):
        totals[j][dates[key]] += len(tar)
    for i, p in enumerate(peaks):
        prior = [k for k in range(bisect_left(peaks, p - 2 * e.HZ), i) if available[peaks[k]] <= available[p]]
        a = float(amps[i])
        bg = max(1, float(np.median(dx[available[p] - 100 * e.MS:available[p] - 50 * e.MS])))
        gaps = [(p - peaks[k]) / e.MS for k in prior]
        strong = [(p - peaks[k]) / e.MS for k in prior if amps[k] >= a / 2]
        near = [float(amps[k]) for k in prior if p - peaks[k] <= 500 * e.MS]
        X.append([np.log(a), np.log(a) ** 2, np.log(bg), np.log(a / bg), *[np.log1p(sum((g <= v for g in gaps))) for v in (100, 500, 2000)], np.log1p(min(gaps[-1], 2000) if gaps else 2000), np.log1p(min(strong[-1], 2000) if strong else 2000), np.log(a / (max(near) if near else 1))])
        D.append(dates[key])
        for j, tar in enumerate(tg):
            choices = [q for q in range(bisect_left(tar, p - e.TOL), bisect_right(tar, p + e.TOL)) if q not in used[j]]
            if choices:
                q = min(choices, key=lambda q: (abs(tar[q] - p), tar[q]))
                used[j].add(q)
                Y[j].append(1)
            else:
                Y[j].append(0)
    print('processed', len(D), flush=True)
X = np.array(X)
D = np.array(D)
for j, name in enumerate(('any', 'nonfocal')):
    y = np.array(Y[j])
    print(name, 'trigger matches', [(d, int((D == d).sum()), int(y[D == d].sum()), totals[j][d]) for d in sorted(set(D))], flush=True)
    for test in sorted(set(D)):
        tr = D != test
        te = ~tr
        mu = X[tr].mean(axis=0)
        sd = X[tr].std(axis=0)
        sd[sd == 0] = 1
        A = np.column_stack((np.ones(len(X)), (X - mu) / sd))
        b = np.zeros(A.shape[1])
        penalty = np.diag([0] + [4] * (A.shape[1] - 1))
        for _ in range(100):
            z = np.clip(A[tr] @ b, -40, 40)
            p = 1 / (1 + np.exp(-z))
            grad = A[tr].T @ (p - y[tr]) + penalty @ b
            h = A[tr].T @ ((p * (1 - p))[:, None] * A[tr]) + penalty
            step = np.linalg.solve(h, grad)
            b -= step
            if np.max(np.abs(step)) < 1e-08:
                break
        s = A @ b
        order = np.argsort(-s[tr], kind='stable')
        st = s[tr][order]
        yt = y[tr][order]
        ends = np.r_[np.flatnonzero(st[:-1] != st[1:]), len(st) - 1]
        tp = np.cumsum(yt)[ends]
        f = 2 * tp / (ends + 1 + sum((totals[j][d] for d in totals[j] if d != test)))
        idx = ends[np.argmax(f)]
        cutoff = st[idx]
        hit = te & (s >= cutoff)
        matches = int(y[hit].sum())
        count = int(hit.sum())
        den = totals[j][test]
        print('transfer', test, 'selected', count, 'matched', matches, 'targets', den, 'precision', matches / count if count else 0, 'recall', matches / den, flush=True)
