"""Does the rank of an inner click add a prospective annotated start forecast?
Run with an input directory containing S19A/*.csv and deployments.csv.
"""
import argparse
import csv
import hashlib
from bisect import bisect_left, bisect_right
from collections import defaultdict
from decimal import Decimal
from math import log, log1p
from pathlib import Path

import numpy as np

US = 1_000_000
PANEL = ('061', '078 085', '097', '100 114 133 134', '103', '106', '115')
GROUP = {d: i for i, ds in enumerate(PANEL) for d in ds.split()}
FIELDS = ['line', 'T', 'k', 'num', 'Y', 'hit', 'group', 'tag', 'clean', 'R', 'D', 'P']


def data(path, sha):
    raw = path.read_bytes().replace(b'\r\n', b'\n')
    if hashlib.sha256(path.read_bytes()).hexdigest() != sha:
        assert hashlib.sha256(raw).hexdigest() == sha, path
    with path.open(encoding='utf-8-sig', newline='') as stream:
        yield from csv.DictReader(stream)


def us(s):
    return round(Decimal(s) * US)


def load(root):
    limits = {}
    for r in data(root/'deployments.csv', 'a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee'):
        limits['sw'+r['tag'].split('_')[1]] = us(r['on_whale_s']), us(r['off_whale_s'])
    group_ids, records = {}, defaultdict(list)
    source = root/'S19A'/'dswp-2014-2016-retagged-maor-2025.csv'
    for line, r in enumerate(data(source, '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'), 2):
        tag = r['Tag']
        day = tag[2:5]
        if day in ('119', '090', '091') or not r['Focal']:
            continue
        role = int(Decimal(r['Focal']))
        assert role in (0, 1)
        if role:
            assert group_ids.setdefault(r['IDN'], GROUP[day]) == GROUP[day]
        on, off = limits[tag]
        t = us(r['TsTo'])
        if not on <= t <= off:
            continue
        # Read mark sequences up to the first missing or non-positive gap.
        # Do not select five-click rows. Truncate these streams again per issue.
        marks = [t]
        for i in range(1, 41):
            s = r['ICI'+str(i)]
            if not s or us(s) <= 0 or marks[-1]+us(s) > off:
                break
            marks.append(marks[-1]+us(s))
        records[tag].append((line, role, marks))
    return records, limits


def prefix(m):
    a, b, c, t = m[:4]
    return t, b-a, t-b, 2*c-b-t


def count(ts, low, high):
    return bisect_left(ts, high) - bisect_left(ts, low)


def histories(starts, own, clicks, first, t):
    h = []
    for role, seq in enumerate(starts):
        p = bisect_left(seq, t) - 1
        if role == 0 and seq[p] == first:
            p -= 1
        age = 30 if p < 0 else min(30, (t-seq[p])/US)
        h.append(log1p(age))
        for w in (2, 8, 30):
            h.append(count(seq, t-w*US, t) - int(role == 0 and first >= t-w*US))
    h += [count(own, t-US, t), count(clicks, t-US, t+1)]
    return h


def build(root):
    records, limits = load(root)
    table = []
    n = np.zeros(4, int)
    for itag, (tag, rows) in enumerate(sorted(records.items())):
        group = GROUP[tag[2:5]]
        on, off = limits[tag]
        starts = [sorted(m[0] for _, role, m in rows if role == r) for r in (0, 1)]
        own = starts[1]
        clicks = sorted(x for _, role, m in rows if role for x in m)
        pulses = sorted((x, i) for i, _, m in rows for x in m)
        marks = [x for x, _ in pulses]
        prefixes = sorted((*prefix(m), i, m[:4]) for i, r, m in rows if not r and len(m) >= 4)
        for t, a, h, d, line, m in prefixes:
            n[0] += 1
            if t < on+30*US or t > off-2*US:
                continue
            n[1] += 1
            if count(own, m[0], t+1):
                continue
            n[2] += 1
            refs = [(v, j, z) for v, b, k, z, j, _ in prefixes
                    if v <= t-US and abs(a-b) <= 10000 and abs(h-k) <= 20000]
            if len(refs) < 3:
                continue
            n[3] += 1
            values = np.array([r[-1] for r in sorted(refs)])
            num = int(np.sign(d-values).sum())
            placebo = np.sign(values[-1]-values[:-1]).mean()
            base = histories(starts, own, clicks, m[0], t)
            base.extend([log(a/US), log(h/(2*US)), log((a+h)/US),
                         log1p(len(refs)), np.median(values)/(2*US)])
            clean = not any(i != line for x in m for _, i in
                            pulses[bisect_left(marks, x-1000):bisect_right(marks, min(t, x+1000))])
            j = bisect_right(own, t)
            hit = own[j] if j < len(own) and own[j] <= t+US else -1
            table.append([line, t, len(refs), num, int(hit >= 0), hit, group, itag,
                          int(clean), num/len(refs), d/(2*US), placebo] + base)
    print('prefixes, margins, no new wearer yet, >=3 references', *n)
    a = np.array(sorted(table, key=lambda r: (r[7], r[1], r[0])))
    print('case digest', hashlib.sha256(''.join(','.join(map(str, map(int, r[:5])))+'\n' for r in a).encode()).hexdigest())
    return a


def support(a):
    good = 0
    print('component   n positives distinct-first-targets rank-sd')
    for g, label in enumerate(PANEL):
        sub = a[a[:, 6] == g]
        y = int(sub[:, 4].sum())
        hits = {(tag, t) for t, tag in sub[:, [5, 7]] if t >= 0}
        sd = sub[:, 9].std() if len(sub) else 0
        print(label.replace(' ', '+'), len(sub), y, len(hits), '%.4f' % sd)
        good += int(len(sub) >= 10 and 0 < y < len(sub) and sd > 0)
    print('issues, positives, qualifying components', len(a), int(a[:, 4].sum()), good)
    assert len(set(a[:, 6])) >= 3
    for g in set(a[:, 6]):
        assert len(set(a[a[:, 6] != g, 4])) == 2


def sigmoid(z):
    return 1/(1 + np.exp(-np.clip(z, -60, 60)))


def model(x, y):
    beta = np.zeros(x.shape[1])
    beta[0] = log(y.mean() / (1-y.mean()))
    reg = np.eye(len(beta))*10
    reg[0, 0] = 0
    for _ in range(70):
        p = sigmoid(x @ beta)
        grad = x.T @ (p-y) + reg @ beta
        if np.max(abs(grad)) < 1e-8:
            return beta
        step = np.linalg.solve(x.T @ ((p*(1-p))[:, None] * x) + reg, grad)
        beta -= step/max(1., np.max(abs(step))/2.)
    raise ValueError('Newton convergence')


def design(a, columns):
    x = a[:, len(FIELDS):]
    for g in np.unique(a[:, 6]):
        test = a[:, 6] == g
        fits = []
        for col in columns:
            raw = x if col == 'B' else np.c_[x, a[:, FIELDS.index(col)]]
            train = raw[~test]
            z = (raw-train.mean(0))/np.where(np.ptp(train, axis=0)==0, 1., train.std(0))
            mat = np.c_[np.ones(len(a)), np.clip(z, -4, 4)]
            fits.append((mat[~test], mat[test]))
        yield int(g), test, fits


def score(folds, y, verbose=False):
    losses, slopes = [], []
    for g, test, fits in folds:
        row = []
        for k, (train, target) in enumerate(fits):
            beta = model(train, y[~test])
            row.append(((sigmoid(target @ beta)-y[test])**2).mean())
            if k == 1:
                slopes.append(beta[-1])
        losses.append(row)
        if verbose:
            print(PANEL[g].replace(' ', '+'), *('%.8f' % v for v in row+[slopes[-1]]))
    return np.mean(losses, axis=0), np.array(slopes)


def compare(a, label, verbose=False):
    print(label, len(a), int(a[:, 4].sum()), 'B R D placebo slope(R)')
    losses, slopes = score(design(a, 'BRDP'), a[:, 4], verbose)
    print('means', *('%.8f' % v for v in losses), 'vs B %+.8f vs D %+.8f vs placebo %+.8f' %
          tuple(losses[[0,2,3]]-losses[1]), 'positive slopes', int(sum(slopes > 0)), '/', len(slopes))
    return losses


def thin(a):
    last = defaultdict(lambda: -US)
    use = []
    for i, row in enumerate(a):
        tag = row[7]
        if row[8] and row[1]-last[tag] >= US:
            use.append(i)
            last[tag] = row[1]
    return a[use]


def controls(a):
    folds = list(design(a, 'BRD'))
    rng = np.random.default_rng(3447)
    u = rng.random((200, len(a)))
    b = a[:, len(FIELDS):]
    z = -1+0.35*np.log1p(b[:, 6])-0.40*b[:, 4]+0.2*np.log1p(b[:, 2])
    for effect in (0, 1.5):
        gains = []
        for y in (u < sigmoid(z + effect*a[:, 9])).astype(float):
            loss, slopes = score(folds, y)
            gains.append([loss[0]-loss[1], loss[2]-loss[1], min(slopes)])
        v = np.array(gains)
        passed = (v[:, 0]>=.005) & (v[:, 1]>0) & (v[:, 2]>0)
        print('injected', effect, 'clear score screen', int(passed.sum()), '/', len(v),
              'gain vs B q05,50,95', *('%.8f' % q for q in np.quantile(v[:, 0], [.05, .5, .95])))


def run(a, step):
    if step in ('contest', 'all'):
        loss = compare(a, 'full', True)
        print('oracle ceiling vs B %.8f' % loss[0])
        for g in np.unique(a[:, 6]):
            part = a[a[:, 6] != g]
            l, _ = score(design(part, 'BR'), part[:, 4])
            print('drop', PANEL[int(g)].replace(' ', '+'), 'gain vs B %+.8f' % (l[0]-l[1]))
    if step in ('challenge', 'all'):
        compare(thin(a), 'prefix-clean thinned', True)
        compare(a[a[:, 6] != 0], 'without 061', True)
    if step in ('controls', 'all'):
        controls(a)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('root', type=Path)
    p.add_argument('step', choices=('support', 'contest', 'challenge', 'controls', 'all'))
    args = p.parse_args()
    a = build(args.root)
    support(a)
    if args.step != 'support':
        run(a, args.step)


if __name__ == '__main__':
    main()
