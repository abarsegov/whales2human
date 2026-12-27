"""RH-01. Fixed-prediction bounds on the parent return-time comparison."""
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
from itertools import permutations
from math import log1p
from pathlib import Path
import runpy
import sys

import numpy as np

PIN = {
    'count-roles/audit.py': '59e494f57d283e1370b74fd703df021596d64cf2c411848a5b14eae2c0fea626',
    'reply-timing/run.py': 'e86c235c45e31a025c3c93208640f57c57d04bfc0f1953397799e6ed4cb8759b',
}
WEARER = dict(zip(('2014-04-16', '2014-04-24', '2014-04-29', '2015-03-02',
                   '2015-03-19', '2015-03-26', '2015-03-31'),
                  ('FRUIT', 'JOCASTA', 'SALLY', 'ATWOOD', 'FORK', 'FORK', 'FORK')))


class Inputs(dict):
    def __truediv__(self, name):
        return self[name]


def weights(days):
    counts = Counter(days)
    return np.array([1/(counts[d]*len(counts)) for d in days])


def display(row):
    return " ".join(f"{v:.9f}" for v in row)


def verify(calls, records, dates):
    # Sweep first fourth-click completions between consecutive B starts.
    # The next B start bounds each sweep but cannot contribute any feature.
    def fourth(x):
        g = x.gaps[:3]
        return x.start+sum(g) if len(g) == 3 and all(v >= .015 for v in g) else None

    def ordered(values):
        return sorted(values, key=lambda x: (x.start, x.row))

    tags = {tag: d for d, (_, tag, _) in dates.items()}
    streams = defaultdict(list)
    for call in calls:
        if call.tag in tags:
            streams[call.tag, call.section].append(call)
    expected = {}
    for (tag, section), group in streams.items():
        own = ordered(x for x in group if x.focal)
        other = sorted((fourth(x), x.row, x) for x in group if not x.focal and fourth(x) is not None)
        for i, p, q in zip(own, own[1:], own[2:]+[None]):
            if not 0 < p.start-i.start <= 30 or fourth(p) is None:
                continue
            for t, _, a in other:
                if not (fourth(p) < a.start and t <= p.start+30):
                    continue
                if q and q.start <= t:
                    break
                label = 'absent' if q is None else ('late' if q.start-t > 30 else 'return')
                y = q.start-t if label == 'return' else None
                history, age = p.start-i.start, t-p.start
                counts = [sum(x.focal == role and t-30 <= x.start <= t for x in group)
                          for role in (True, False)]
                widths = [sum(x.gaps[:3]) for x in (p, a)]
                u, v = [np.array(x.gaps[:3])/s for x, s in zip((p, a), widths)]
                gap = np.linalg.norm(np.sort(u)-np.sort(v), ord=1)/2
                base = [log1p(x) for x in [history, age, max(history-age, 0), *counts, *widths]]
                cost = [np.linalg.norm(u-perm, ord=1)/2-gap for perm in permutations(v)]
                assert p.row not in expected
                expected[p.row] = (tags[tag], section, i.row, a.row, q.row if q else '-',
                                   t, label, y, [*base, *u[:2], *v[:2], gap], cost)
                break
    for x in records:
        d, s, i, a, q, t, flag, y, base, cost = expected.pop(x.lines[1])
        assert (x.day, x.section, x.lines[0], x.lines[2], x.lines[3], x.t, x.wait) == (d, s, i, a, q, t, y)
        assert flag == ('return' if y is not None else x.flag)
        np.testing.assert_allclose([*x.base, *x.costs], [*base, *cost], atol=1e-13, rtol=0)
    assert not expected


def restore(parent, retag, dialogues, links):
    folder = Path(parent)/'experiments'
    for path, expected in PIN.items():
        assert sha256((folder/path).read_text(encoding='utf-8').rstrip().encode()).hexdigest() == expected
    p = runpy.run_path(str(folder/'reply-timing/run.py'))
    files = Inputs({'retag.csv': Path(retag), 'dialogues.csv': Path(dialogues), 'pairs.csv': Path(links)})
    with redirect_stdout(StringIO()):
        records = p['collect'](files)
    verify(p['source']['read'](files)[0], records, p['DATES'])
    day = np.array([x.day for x in records])
    flags = np.array(['return' if x.wait is not None else x.flag for x in records])
    assert Counter(flags) == {'return': 182, 'late': 12, 'absent': 15} and set(day) == set(WEARER)
    return p, records, day, flags


def extrema(a, b, truth, unknown, weight, scale, curves=False):
    # Positive: a (rival, possibly scaled) costs more than b (alignment).
    def score(x, z):
        return np.mean((x-z)**2, axis=-1) if curves else abs(x-z)
    base = scale*score(a, truth)-score(b, truth)
    aa, bb = a[unknown, None], b[unknown, None]
    if curves:
        options = (np.arange(30) >= np.arange(31)[:, None]).astype(float)
    else:
        options = np.column_stack((np.zeros(len(aa)), aa, bb, np.full(len(aa), 30.)))
    choices = scale*score(aa, options)-score(bb, options)
    limits = []
    for select in (np.argmin, np.argmax):
        idx = select(choices, axis=1)
        values = choices[np.arange(len(idx)), idx]
        z = truth.copy()
        z[unknown] = options[idx] if curves else options[np.arange(len(idx)), idx]
        result = weight[~unknown]@base[~unknown]+weight[unknown]@values
        assert abs(result-weight@(scale*score(a, z)-score(b, z))) < 1e-12
        limits.append(result)
    assert limits[0]-1e-12 <= weight@base <= limits[1]+1e-12
    return limits


def main(*args):
    if not __debug__:
        raise RuntimeError("Enable assertions")
    p, cases, day, flag = restore(*args)
    pred = np.zeros((len(day), 3))
    for d in sorted(set(day)):
        train = [x for x in cases if x.day != d and x.wait is not None]
        test = [x for x in cases if x.day == d]
        for k, model in enumerate(('clock', 'base', '123')):
            pred[day == d, k] = p['fit'](train, test, model, False)[0]
    truth = np.array([x.wait if x.wait is not None else 30. for x in cases])
    errors = abs(pred-truth[:, None])
    observed = flag == 'return'
    original = weights(day[observed])@errors[observed]
    np.testing.assert_allclose(original, [2.3893886, 2.6750291, 2.6304451], atol=1e-6, rtol=0)
    print('Original returns only, clock base aligned', display(original))
    print('Date listed-in-time late absent, capped errors (s)')
    cats = ['return', 'late', 'absent']
    for d in sorted(set(day)):
        print(d, *(int(sum(flag[day == d] == c)) for c in cats), display(errors[day == d].mean(0)))
    w = weights(day)
    print('All issued, same fits', display(w@errors))
    for label in cats:
        which = flag == label
        print('contribution', label, display(w[which]@errors[which]))
    print('Rival, unknown count, scale, lower and upper advantage of aligned (s)')
    for j, name in enumerate(('clock', 'base')):
        for mask in (flag == 'absent', ~observed):
            for scale in (1., .95):
                print(name, int(sum(mask)), scale, display(extrema(pred[:, j], pred[:, 2], truth,
                                                                  mask, w, scale)))
    print('All inputs, issue clocks, features, labels and extremal assignments verified.')


if __name__ == '__main__':
    main(*sys.argv[1:])
