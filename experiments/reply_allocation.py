"""LC-02. Different questions about which B onset follows A."""
from collections import defaultdict
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import linear_sum_assignment

from listener_credits import bounds, read, rebuild


def independent(edges, strict):
    # Rectangular assignment. Zero-weight columns allow unused cues.
    index = {r:k for k,r in enumerate(sorted(set().union(*edges.values())))}
    n = len(edges)
    result = []
    for step in [-1, 1]:
        profit = np.zeros((n, len(index)+n), dtype=int)
        for j, (i, choices) in enumerate(edges.items()):
            for b in choices:
                profit[j,index[b]] = n+1+step*(i in strict)
        row, col = linear_sum_assignment(profit, maximize=True)
        values = profit[row,col]
        count = np.count_nonzero(values)
        result.append((count, (values.sum()-count*(n+1))*step))
    assert result[0][0] == result[1][0]
    return (result[0][0], result[0][1], result[1][1])


def original(w, delta=0):
    return {i for i,r in w.items() if r.answers(delta)}


def latest(w, delta=0):
    awards = defaultdict(list)
    for i,r in w.items():
        for b in r.answers(delta):
            awards[b.key].append((r.cue.end,i))
    assert all(len(set(t for t,_ in entries)) == len(entries) for entries in awards.values())
    return {max(entries)[1] for entries in awards.values()}


def race(w, include_double):
    out = set()
    for i,r in w.items():
        deadline = min((c.start+r.offset for c in r.stream if c.start > r.cue.end
                        and (include_double or c.key not in r.disputed)), default=np.inf)
        if r.answers() and r.answers()[0].start < deadline:
            out.add(i)
    return out


def report(w, title):
    yes = {i for i,r in w.items() if r.strict}
    no = w.keys()-yes
    assert yes and no
    print(title, 'n', len(yes), len(no))

    def gap(a, b):
        return a/len(yes)-b/len(no)

    def show(name, s):
        a, b = len(yes & s), len(no & s)
        return f'{name} {a}/{b} {gap(a,b):+.4f}'

    for only_first in [True, False]:
        edges = {i:{b.key for b in (r.answers()[:1] if only_first else r.answers())} for i,r in w.items()}
        total, lo, hi = bounds(edges, yes)
        assert (total,lo,hi) == independent(edges, yes)
        print('first' if only_first else 'any', 'max', total, 'strict', lo, hi,
              'gap', f'{gap(lo,total-lo):+.4f}', f'{gap(hi,total-hi):+.4f}')
    print(show('window', original(w)), show('latest', latest(w)),
          show('race', race(w, False)), show('raceAll', race(w, True)))
    for delta in [-.5, .5]:
        print('tick shift on B', delta, show('window', original(w,delta)), show('latest', latest(w,delta)))


if __name__ == '__main__':
    w, stats = rebuild(*read(*map(Path, sys.argv[1:])))
    report(w, 'All')
    for date in sorted({r.cue.tag[:-1] for r in w.values()}):
        for keep in [True, False]:
            report({i:r for i,r in w.items() if (r.cue.tag[:-1] == date) == keep},
                   ('only ' if keep else 'omit ')+date)
