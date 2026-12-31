"""FL93. Minimum number of assignments different from the reference credits."""
from collections import Counter
from fractions import Fraction as F
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from joining import load_dataset
from radius import prepare


def setup(panel,grid,omit):
    probes,events,tables = grid
    active = [i for i,c in enumerate(panel) if c['date'] not in omit]
    n = Counter(panel[i]['cue'] for i in active)
    assert len(n)==2
    unit = n[.5]*n[-.5]
    steps = [n[-.5] if panel[i]['cue']>0 else -n[.5] for i in active]
    base = -sum(u*F(panel[i]['p']) for i,u in zip(active,steps))
    obs = tuple(int(panel[i]['y']) for i in active)
    nominal = tuple(len(tables[0][i])>1 for i in active)
    costs = tuple((v if y==0 else -v) for v,y in zip(steps,obs))
    return active,obs,base+sum(x*y for x,y in zip(steps,obs)),unit,costs,nominal


def compute(domain,obs,costs,nominal):
    dp = Counter({(0,0,0):1})
    for choices,y,u,old in zip(domain,obs,costs,nominal):
        nxt = Counter()
        for (changes,prior,shift),num in dp.items():
            for vote in choices:
                flip = int(vote!=y)
                nxt[changes+flip,prior+old*flip,shift+u*flip] += num
        dp = nxt
    return dp


def direct(domain,obs,costs,nominal):
    # Distinct bit masks of positions whose credit differs from the recorded one.
    fixed = sum(1<<i for i,values in enumerate(domain) if obs[i] not in values)
    masks = [fixed]
    for j,values in enumerate(domain):
        if len(values)==2:
            masks += [m | (1<<j) for m in masks]
    return set(masks)


def tally(masks,costs,nominal):
    old = sum(1<<i for i,v in enumerate(nominal) if v)
    credit = Counter()
    for m in masks:
        left,gain = m,0
        while left:
            bit = left&-left
            gain += costs[bit.bit_length()-1]
            left ^= bit
        credit[m.bit_count(),(m&old).bit_count(),gain] += 1
    return credit


def report(label,hist,ref,unit):
    # Compare exactly with the (possibly fractional) fixed clock contribution.
    best = {}
    wins = []
    for (distance,prior,u),num in hist.items():
        delta = ref+u
        best[distance] = max(best.get(distance,delta),delta)
        if delta>=0:
            wins.append((distance,prior,num))
    print(label,'assignments',sum(hist.values()),'nonnegative',sum(t[2] for t in wins),
          'reference feasible',0 in best,'range upper %.6f'%(100*max(best.values())/unit))
    if wins:
        k = min(d for d,p,n in wins)
        upper = max(g for d,g in best.items() if d<=k)
        before = max((g for d,g in best.items() if d<k),default=None)
        print('minimum changes',k,'of which nominally uncertain at least',
              min(p for d,p,n in wins),'at minimum',min(p for d,p,n in wins if d==k),
              'best at k %.6f'%(100*upper/unit),'one fewer',
              'unavailable' if before is None else '%.6f'%(100*before/unit))
    else:
        print('nonnegative unattainable')


def analyze(label,panel,grid,omit=(),band='full'):
    active,obs,ref,unit,costs,nominal = setup(panel,grid,omit)
    probes,_,tables = grid
    if band=='zero':
        chosen = [0]
    elif band=='first':
        left,closed,r = next(q for q in probes if q[0]*1000==F('91.9') and not q[1])
        chosen = [s for s in tables if abs(s)<=r]
    else:
        chosen = list(tables)
    joint = {tuple(tuple(sorted(tables[s][i])) for i in active) for s in chosen}
    domain = [set().union(*(r[j] for r in joint)) for j in range(len(active))]
    dp = compute(domain,obs,costs,nominal)
    masks = direct(domain,obs,costs,nominal)
    assert dp==tally(masks,costs,nominal)
    report(label,dp,ref,unit)
    if label=='strict':
        assert sum(dp.values())==8192
        combined = set()
        for region in joint:
            here = direct(region,obs,costs,nominal)
            assert tally(here,costs,nominal)==compute(region,obs,costs,nominal)
            combined.update(here)
        assert combined<=masks
        report('one shared shift',tally(combined,costs,nominal),ref,unit)


if __name__=='__main__':
    up,panel,data = load_dataset(sys.argv[1:])
    for variant in ('strict','listed','relaxed'):
        grid = prepare(up,panel,data,variant)
        analyze(variant,panel,grid)
        if variant=='strict':
            analyze('nominal',panel,grid,band='zero')
            analyze('just above 91.9 ms',panel,grid,band='first')
            for day in sorted({c['date'] for c in panel}):
                analyze('omit '+day,panel,grid,(day,))
    print('integer-credit counts and independent assignment enumeration agree')
