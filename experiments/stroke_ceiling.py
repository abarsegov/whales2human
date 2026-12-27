"""Upper limits for clipped additive forecasts on the four T-3941 groups."""
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
import csv
from math import fsum, isfinite
from pathlib import Path
import runpy
import sys

BASE = Path(__file__).resolve().parent / 'recheck-paired-buzz-acceleration-strokes'
parent = runpy.run_path(str(BASE / 'score.py'))
source = parent['source']
np = parent['np']
TAGS = ('241', '244', '255', '259')


@dataclass(frozen=True)
class Entry:
    case: object
    bits: str
    H: float
    C: float

    @property
    def y(self):
        return self.case.y

    @property
    def s(self):
        return self.case.cue


def data(path, repair):
    table = source['read_source'](Path(path))
    return source['make_versions'](source['minute_series'](table),
                                   None if repair == '-' else Path(repair))[0]


def cohort(series):
    cases, prior, _ = parent['collect'](series)
    main = parent['main_cohort'](cases)
    flags = {k: dict(zip(v.row, v.buzz)) for k, v in series.items()}
    words = {}
    for case in main:
        a = [flags[case.a][i] for i in case.donor[-5:]]
        assert len(a) == 5 and all(v in (0, 1) for v in a)
        assert sum(a[:4]) >= 2 and sum(a[2:4])-sum(a[:2]) == case.cue != 0
        assert case.c[-3] == a[4] and case.c[-4] == sum(a)
        assert case.key not in words
        words[case.key] = ''.join(str(int(v)) for v in a)
    return main, words, prior


def held_out(cases, words):
    # Fit once per held-out encounter. No mixing of directions or overnight halves.
    result = []
    for g in sorted({c.group for c in cases}):
        train = [c for c in cases if c.group != g]
        test = [c for c in cases if c.group == g]
        assert train and test
        h, j = (parent['fit_predict'](train, test, k) for k in ('h', 'c'))
        result += [Entry(c, words[c.key], float(own), float(joint))
                   for c, own, joint in zip(test, h, j, strict=True)]
    return result


def weights(rows):
    n = Counter((r.case.group, r.case.b) for r in rows)
    dirs = Counter(g for g, _ in n)
    w = [1 / (len(dirs)*dirs[r.case.group]*n[r.case.group, r.case.b]) for r in rows]
    assert abs(fsum(w)-1) < 1e-12
    return w


def mae(rows, pred):
    return fsum(w*abs(r.y-max(0., pred(r))) for w, r in zip(weights(rows), rows))


def scores(rows):
    return mae(rows, lambda r: r.H), mae(rows, lambda r: r.C), mae(rows, lambda r: r.C+r.s)


def export(rows, target):
    with Path(target).open('x', encoding='utf-8', newline='') as out:
        writer = csv.writer(out)
        writer.writerow(('group', 'direction', 'bits', 'cue', 'y', 'H', 'C'))
        writer.writerows((r.case.group, r.case.b, r.bits, r.s, r.y, r.H, r.C) for r in rows)


def support(versions, target=None):
    for label, n in [('drop', 537), ('original', 574), ('filled', 621)]:
        if label not in versions:
            print('filled sensitivity pending repair')
            continue
        cases, words, prior = cohort(versions[label])
        rows = held_out(cases, words)
        assert len(rows) == n and len({r.case.group for r in rows}) == 4
        assert all(isfinite(r.y) and min(r.H, r.C, r.y) >= 0 for r in rows)
        parent_rows = parent['score'](cases)
        assert all((o['recipient'], o['target']) == r.case.key and
                   max(abs(o['predicted'][j]-v) for j, v in enumerate((r.H, r.C))) < 1e-11
                   for o, r in zip(parent_rows, rows, strict=True))
        values = scores(rows)
        matched = sum(c.key in prior for c in cases)
        print(label, 'rows', n, 'words', len(set(words.values())), 'matched', matched,
              'H C fixed', *(f'{v:.9f}' for v in values))
        if label == 'drop':
            assert matched == 398
            assert tuple(round(v, 6) for v in values) == (1.480347, 1.567264, 1.907985)
            print('counts in 241, 244, 255, 259',
                  *(sum(c.group == g for c in cases) for g in range(4)))
            print('positive, negative', sum(c.cue > 0 for c in cases), sum(c.cue < 0 for c in cases))
            print('distinct patterns and their counts', sorted(Counter(words.values()).items()))
            if target is not None:
                export(rows, target)


def optimum(cells, base='C', scale=False):
    # Clipping makes the absolute-loss objective potentially nonconvex.
    # Between successive clipping boundaries and target crossings it is affine.
    b, s, y, w = np.array([(getattr(r, base), r.s if scale else 1., r.y, weight)
                           for r, weight in cells]).T
    w = w / w.sum()
    points = np.unique(np.r_[0., -b/s, (y-b)/s])
    if scale:
        points = points[points >= 0]
    error = np.abs(np.maximum(0., b + np.outer(points, s)) - y) @ w
    valid = points[error <= error.min()+1e-12]
    offset = float(min(valid, key=lambda z: (abs(z), z)))
    return offset, float(error.min())*fsum(weight for r, weight in cells)


def buckets(rows, key):
    out = defaultdict(list)
    for r, w in zip(rows, weights(rows)):
        out[key(r)].append((r, w))
    return out


def floor(rows, key, bases='C'):
    return fsum(min(optimum(cell, base)[1] for base in bases)
                for cell in buckets(rows, key).values())


def limits(rows, label):
    H, C, fixed = scores(rows)
    mult, scaled = optimum(list(zip(rows, weights(rows))), scale=True)
    cue = floor(rows, lambda r: r.s)
    word = lambda r: r.bits
    h, c, either = (floor(rows, word, name) for name in ('H', 'C', 'HC'))
    local = floor(rows, lambda r: (r.case.group, r.bits))
    limit = min(H,C) - .10
    assert c <= cue + 1e-10 and cue <= scaled + 1e-10 and scaled <= min(C, fixed)+1e-10
    assert local <= c+1e-10 and either <= min(c, h)+1e-10 and h <= H+1e-10
    print(label, len(rows), *(f'{v:.9f}' for v in
          (H, C, mult, scaled, cue, h, c, either, local, limit)))


def bounds(versions):
    print('cohort n H C multiplier scaled_C by_S_C bits_H bits_C bits_either '
          'bits_per_encounter_C required_MAE')
    for name in ('drop', 'original', 'filled'):
        if name not in versions:
            print('filled sensitivity pending repair')
            continue
        series = versions[name]
        cases, words, _ = cohort(series)
        rows = held_out(cases, words)
        limits(rows, name)
        if name == 'drop':
            disjoint = parent['select_nonoverlap'](cases, series)
            assert len(disjoint) == 343
            limits(held_out(disjoint, words), 'disjoint')
            for g in range(4):
                limits([r for r in rows if r.case.group != g], 'omit_' + TAGS[g])


def lookup(key, reverse):
    return key[2:4]+key[:2]+key[4:] if reverse else key


def learn(cases, words, reverse=False):
    out, unseen = [], 0
    for held in sorted({c.group for c in cases}):
        train = [c for c in cases if c.group != held]
        test = [c for c in cases if c.group == held]
        inner = held_out(train, words)
        cells = buckets(inner, lambda r: lookup(r.bits, reverse))
        offsets = {k: optimum(cell)[0] for k, cell in cells.items()}
        h, j = (parent['fit_predict'](train, test, k) for k in ('h', 'c'))
        for c, own, joint in zip(test, h, j, strict=True):
            bit = words[c.key]
            key = lookup(bit, reverse)
            unseen += int(key not in offsets)
            r = Entry(c, bit, float(own), float(joint))
            out.append((r, max(0., r.C + offsets.get(key, 0.))))
    return out, unseen


def nested(cases, words, label, audit=False):
    predictions, missing = learn(cases, words)
    rows = [r for r, p in predictions]
    pred = {r.case.key: p for r, p in predictions}
    assert len(pred) == len(cases)
    def report(block, title):
        h, c, _ = scores(block)
        fitted = mae(block, lambda r: pred[r.case.key])
        print(title, len(block), *(f'{v:.8f}' for v in (h, c, fitted, h-fitted, c-fitted)))
        return h-fitted, c-fitted
    changes = report(rows, label)
    print('unseen', missing)
    if audit:
        for g in sorted({r.case.group for r in rows}):
            block = [r for r in rows if r.case.group == g]
            report(block, TAGS[g])
            for tag in sorted({r.case.b for r in block}):
                report([r for r in block if r.case.b == tag], '  to_'+tag)
            changed = [replace(c, y=c.y+100.) if c.group == g else c for c in cases]
            check, _ = learn(changed, words)
            assert [(r.case.key, r.H, r.C, p) for r, p in check if r.case.group == g] == [
                (r.case.key, r.H, r.C, p) for r, p in predictions if r.case.group == g]
        reversed_rows, m = learn(cases, words, True)
        assert m == missing and {r.case.key: p for r, p in reversed_rows} == pred
        print('held outcome perturbation and block relabeling checks passed')
    return changes


def transfer(versions):
    cases, words, prior = cohort(versions['drop'])
    print('cohort n H C learned H_gain C_gain')
    nested(cases, words, 'primary', True)
    largest = Counter(c.group for c in cases).most_common(1)[0][0]
    nested([c for c in cases if c.group != largest], words, 'without_'+TAGS[largest])
    after = [c for c in cases if c.key in prior]
    before = [prior[c.key] for c in after]
    old_words = {b.key: words[a.key] for b, a in zip(before, after, strict=True)}
    assert len(after) == len(old_words) == 398
    post = nested(after, words, 'matched_after')
    pre = nested(before, old_words, 'future_placebo')
    print(f'gain over C, post minus pre {post[1]-pre[1]:+.8f}')


if __name__ == '__main__':
    modes = {'support': support, 'bounds': bounds, 'transfer': transfer}
    if (len(sys.argv) not in (4, 5) or sys.argv[3] not in modes or
            (len(sys.argv) == 5 and sys.argv[3] != 'support')):
        sys.exit('usage: stroke_ceiling.py TABLE REPAIR_OR_DASH support|bounds|transfer [PRIVATE_CSV_FOR_SUPPORT]')
    modes[sys.argv[3]](data(*sys.argv[1:3]), *sys.argv[4:])
