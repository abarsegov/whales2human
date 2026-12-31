"""FL86. Account for the change in score on the same forecast targets."""
from collections import Counter
from itertools import permutations
from math import log
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from scores import acquire, confirm, gains, logistic

SPECIAL = (1,1,0)   # outcome, native x, common-window x


def explain(n,r):
    assert n['pair']==r['pair'] and n['y']==r['y']
    table = {}
    for mask in range(8):
        eta = (r if mask&1 else n)['eta']
        q = (r if mask&2 else n)['q']
        x = (r if mask&4 else n)['x']
        table[mask] = gains(logistic(eta),logistic(eta+log(1.5)*(x-q)),n['y'])
    # Rows 0-1 are the observed predictions' gains. Rows 2-4 are contributions.
    shifts = np.zeros((3,4))
    for order in permutations(range(3)):
        mask = 0
        for j in order:
            nxt = mask | (1<<j)
            shifts[j] += (table[nxt]-table[mask])/6
            mask = nxt
    # Independent interaction expansion. Split each interaction equally.
    check = np.zeros_like(shifts)
    for subset in range(1,8):
        k = subset.bit_count()
        interaction = sum((-1)**(k-h.bit_count())*v for h,v in table.items() if h&subset==h)
        for j in range(3):
            if subset & (1<<j):
                check[j] += interaction/k
    assert np.max(abs(check-shifts)) < 1e-12
    assert np.max(abs(shifts.sum(0)-table[7]+table[0]))<1e-12
    return n['pair'],(int(n['y']),int(n['x']),int(r['x'])),np.vstack([table[0],table[7],shifts])


def fmt(v):
    return ' '.join('%.9f'%x for x in v)


def report(rows, omit):
    selected = [(k,t,v) for k,t,v in rows if k!=omit]
    count = Counter(k for k,t,v in selected)
    cells = {}
    hist = Counter()
    for k,t,v in selected:
        cells.setdefault(t,np.zeros_like(v))
        cells[t] += v/(len(count)*count[k])
        hist[t] += 1
    whole = sum(cells.values())
    lost = cells.get(SPECIAL,np.zeros_like(whole))
    for part in (whole,lost,*cells.values()):
        assert np.max(abs(part[1]-part[0]-part[2:].sum(0))) < 1e-12
    delta = whole[1]-whole[0]
    change = lost[1]-lost[0]
    fall = delta[2] < 0
    majority = bool(fall and change[2]<delta[2]/2)
    print('omit',omit,'rows',len(selected),'lost with B start',hist[SPECIAL])
    print('low change %.9f lost cell %.9f majority' % (delta[2],change[2]),majority,
          'R log %.9f replace cell %.9f' % (whole[1,0],whole[1,0]-change[0]))
    print('log from eta, q, x',fmt(whole[2:,0]))
    if omit is None:
        assert len(selected)==372 and sum(hist[t] for t in hist if t[0])==53
        assert sum(hist[t] for t in hist if t[1]!=t[2])==77
        assert abs(whole[0,0]-.007734170)<1e-9 and abs(whole[1,0]+.002170618)<1e-9
        print('y N R n and contributions to change in log Brier lower upper')
        for t in sorted(cells):
            print(*t,hist[t],fmt(cells[t][1]-cells[t][0]))
        for label,part in [('all',whole),('lost at B start',lost)]:
            for factor,v in zip(('N','R','eta','q','x'),part):
                print(label,factor,fmt(v))


def main(args):
    folder, raw, root = args
    inp = acquire(folder,'inputs','2af34a879145a8f18d1d9be5ad90350fccc4c178')
    fc = acquire(folder,'forecast','d165a0521713837422c20763566eb51f7134dbf5')
    tags = inp.load(raw, root)
    n = fc.build(tags,rotate=False)
    r = fc.build(tags,30000,rotate=False)
    joint = set(n.y)&set(r.y)
    rows = []
    both = []
    for panel in (n,r):
        ids = [v.key for pair in fc.PAIR for v in panel.rows if v.key in joint and v.pair==pair]
        checked = confirm(fc,panel,joint)
        observed = fc.evaluate(panel,subset=joint,rotation=False)
        assert list(observed)==ids and list(observed.values())==checked
        both.append(observed)
    for key in sorted(joint):
        rows.append(explain(both[0][key],both[1][key]))
    for omit in (None,*sorted(fc.PAIR)):
        report(rows,omit)
    print('All common cases, factor sums and interaction expansions verified.')


if __name__ == '__main__':
    main(sys.argv[1:])
