"""RD-04. python -I opening_range.py DATA_ROOT LEDGER_DIR. See opening-range-plan.md."""
import io
import math
import runpy
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from decimal import Decimal as D
from itertools import pairwise
from pathlib import Path

if not __debug__:
    raise RuntimeError("Run with assertions")
with redirect_stdout(io.StringIO()):
    prev = runpy.run_path(str(Path(__file__).with_name("opening_reselect.py")))
s,role,t,end,quality,short,calls,March = [
    prev[k] for k in ('s','role','t','end','quality','short','calls','before')]
edit,choose,merge,combine = [prev[k] for k in ('edit','choose','merge','combine')]


def options(i,unique,preserve,fixed):
    # None denotes ignored. (row, None) is a measurable but disqualified blocker.
    positions = short.get(i,[])
    counts = Counter()
    if fixed is None:
        alternatives = [{p for b,p in enumerate(positions) if mask & (1<<b)}
                        for mask in range(1<<len(positions))]
    else:
        alternatives = [fixed.get(i,set())]
    for deleted in alternatives:
        g = edit(i,deleted,preserve)
        if len(g)<3 or min(g[:3])<=0:
            counts[None] += 1
            continue
        row,q = s[i],quality[i]
        bad = (not unique or int(row['nClicks'])>41 or min(g)<=0
               or abs(sum(g)-D(row['Duration']))>D('0.0001')
               or row['Focal']!=('1.0' if role[i]==1 else '0.0')
               or q['motion']!='ok' or q['dual_credit']!='0')
        value = None if bad else math.fsum(math.log(float(x)) for x in g[:3])/3
        counts[(i,value)] += 1
    return counts


def advance(memory,event):
    if event is None:
        return memory,0,0.
    b,v = event
    # Entries are newest first globally, no more than two per role.
    same = [item for item in memory if role[item[0]]==role[b]]
    other = [item for item in memory if role[item[0]]!=role[b]]
    nxt = (event,)+tuple(item for item in memory if len(same)<2 or item!=same[-1])
    if not same or not other or v is None:
        return nxt,0,0.
    b0,w = same[0]
    a,u = other[0]
    back = next((x for x in other[1:] if role[x[0]]==role[a]),None)
    if back is None or u is None or w is None or back[1] is None:
        return nxt,0,0.
    a0,z = back
    order = sorted([b,b0,a,a0],key=t.get)
    if (t[a]<end[b0] or t[b]>end[b0]+180 or t[b]>t[a]+120 or t[a]>end[a0]+180
            or any(t[j]<end[i] for i,j in pairwise(order))):
        return nxt,0,0.
    x = v-w
    return nxt,1,abs(x)-abs(x-.25*(u-z))


def solve(lines,preserve,fixed=None):
    ties = Counter(t[i] for i in lines)
    state = {():{0:(0.,0.,1)}}
    for i in sorted(lines,key=lambda j:(t[j],j)):
        future = defaultdict(dict)
        variants = options(i,ties[t[i]]==1,preserve,fixed)
        for memory,totals in state.items():
            for event,copies in variants.items():
                nxt,add,delta = advance(memory,event)
                dest = future[nxt]
                for n,(lo,hi,mult) in totals.items():
                    merge(dest,n+add,lo+delta,hi+delta,mult*copies)
        state = future
    totals = {}
    for seen in state.values():
        for n,entry in seen.items():
            merge(totals,n,*entry)
    return totals


def check(lines,preserve,dp,positions):
    k = len(positions)
    full = (1<<k)-1
    if k<=10:
        masks = range(1<<k)
    else:
        masks = sorted({0,full}|{1<<j for j in range(k)}|{full^(1<<j) for j in range(k)})
    brute = {}
    for mask in masks:
        drops = defaultdict(set)
        for bit,(line,p) in enumerate(positions):
            if mask&(1<<bit):
                drops[line].add(p)
        direct = choose(lines,drops,preserve)
        n = len(direct)
        g = math.fsum(direct.values())
        assert dp[n][0]-1e-9<=g<=dp[n][1]+1e-9
        if k<=10:
            merge(brute,n,g,g,1)
        else:
            fixed = solve(lines,preserve,drops)
            assert set(fixed)=={n} and fixed[n][2]==1
            assert max(abs(x-g) for x in fixed[n][:2])<=1e-9
    if k<=10:
        assert dp.keys()==brute.keys()
        for n,(lo,hi,mult) in brute.items():
            assert mult==dp[n][2] and max(abs(lo-dp[n][0]),abs(hi-dp[n][1]))<=1e-9
    return len(masks)


def run(preserve):
    panels = [{0:(0.,0.,1)} for _ in range(2)]
    bits = [0,0]
    validation = Counter()
    for label,lines in sorted(calls.items()):
        positions = [(i,p) for i in lines for p in short.get(i,())]
        table = solve(lines,preserve)
        n = len(positions)
        assert sum(m for lo,hi,m in table.values())==1<<n
        checks = check(lines,preserve,table,positions)
        validation['small' if n<=10 else 'large'] += checks
        validation['small keys' if n<=10 else 'large keys'] += 1
        for j in (0,1):
            if j and label[0]==March:
                continue
            panels[j] = combine(panels[j],table)
            bits[j] += n
    print('preserve times',preserve,'direct checks',sorted(validation.items()))
    assert bits[0]==sum(map(len,short.values()))==61
    endpoints = [prev['cases'](drop,preserve) for drop in (
        {},short,{i:short[i] for i in prev['confirmed']})]
    for j,table in enumerate(panels):
        combos = sum(mult for lo,hi,mult in table.values())
        assert combos==1<<bits[j]
        print('omit March 2',bool(j),'uncertain positions',bits[j],'combinations',combos)
        for endpoint in endpoints:
            panel = prev['panel'](endpoint,j)
            lo,hi,_ = table[len(panel)]
            assert lo-1e-9<=math.fsum(panel.values())<=hi+1e-9
        for n,(lo,hi,mult) in sorted(table.items()):
            assert n>0
            print(' n',n,'choices',mult,'gain %.9f %.9f' % (lo/n,hi/n))
        lower = min(lo/n for n,(lo,hi,mult) in table.items())
        upper = max(hi/n for n,(lo,hi,mult) in table.items())
        print('range %.9f %.9f' % (lower,upper),'reaches 0',upper>=0,'reaches .02',upper>=.02)


for preserve in (True,False):
    run(preserve)
print('direct count, score, multiplicity and endpoint checks passed')
