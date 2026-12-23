"""MR-02. python -IB may_role_stress.py CU_INPUTS MAY_INPUTS"""
from collections import defaultdict
from itertools import combinations
from math import comb
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from may_role import ct,Timeline,fits,original,direct,row_summary,H,U,Q,V


def candidates(files,plain,coef):
    # Entries are one or two row IDs (file, sheet line), additive change,
    # no new intersecting wearer pair, and within-sheet exchange.
    singles = {}
    pairs = {}
    for key,file in files.items():
        _,rows = file
        calc = Timeline(file,coef)
        possible = [(a.line,b.line) for a,b in combinations(rows,2)
                    if a.end>=b.start and not (a.wearer and b.wearer)]
        wearer = {r.line for r in rows if r.wearer}
        for n,out in [(1,singles),(2,pairs)]:
            for lines in combinations([r.line for r in rows],n):
                now = wearer.symmetric_difference(lines)
                ok = not any(a in now and b in now for a,b in possible)
                delta = calc(lines)-plain[key]
                exchange = n==2 and len(wearer)==len(now)
                out[tuple((key,line) for line in lines)] = delta,ok,exchange
    return singles,pairs


def cases(keys,singles,pairs):
    def within(c):
        return c[0][0] in keys
    s = {k:v for k,v in singles.items() if within(k)}
    two = {k:v for k,v in pairs.items() if within(k)}
    # Separate files share fitted coefficients, never a running history.
    for a,b in combinations(s,2):
        if a[0][0]==b[0][0]:
            continue
        u,v = s[a],s[b]
        two[a+b] = u[0]+v[0],u[1] and v[1],False
    assert len(two)==comb(len(s),2)
    labels = [()]+list(s)+list(two)
    values = [(np.zeros(7),True,False)]+list(s.values())+list(two.values())
    deltas,ok,swap = zip(*values)
    return labels,np.array(deltas),np.array(ok),np.array(swap),len(s)


def judge(files,coef):
    recalculated = {}
    def check(changes,row,keys):
        by_sheet = defaultdict(list)
        for key,line in changes:
            by_sheet[key].append(line)
        total = np.zeros(7)
        for k in keys:
            item = k,tuple(sorted(by_sheet[k]))
            if item not in recalculated:
                recalculated[item] = direct(files[k],item[1],coef)
            total += recalculated[item]
        np.testing.assert_allclose(total,row,atol=1e-8,rtol=0)
    return check


def challenge(keys,group,plain,labels,deltas,ok,swap,n,check):
    start = sum(plain[k] for k in keys)
    total = deltas+start
    print('panel',group,'singles',n,'doubles',len(labels)-n-1,
          'original',row_summary(start))
    assert (total[:,H]>0).all()
    ratios = total[:,[Q,V]]/total[:,H,None]
    enough = total[:,U]>=(20 if group=='pool' else 5)
    positive = (ratios>0).all(axis=1)
    limit = positive & ((ratios[:,0]>=.010) if group=='pool' else True)
    size1 = np.arange(len(labels))<=n
    swap[0] = True
    use_all = np.ones(len(labels),bool)
    for name,mask in [('one',ok&size1),('two',ok),('free1',size1),
                      ('free2',use_all),('exchange',ok&swap)]:
        ids = np.flatnonzero(mask)
        winners = ids[np.argmin(ratios[ids],axis=0)]
        small = total[ids,U].min()
        print('stress',group,name,'n',len(ids),'min support',int(small),
              'min Q-base Q-D',*(f'{ratios[ix,j]:+.9f}' for j,ix in enumerate(winners)),
              'nonpositive',*(ratios[ids]<=0).sum(axis=0),
              'failed',int((~(enough&limit)[ids]).sum()))
        for j,ix in enumerate(winners):
            check(labels[ix],total[ix],keys)
            print('witness',group,name,['Q-base','Q-D'][j],
                  row_summary(total[ix]),labels[ix])
        u = ids[np.argmin(total[ids,U])]
        check(labels[u],total[u],keys)
    # Sign depends on the total numerator, so gains per return need
    # not be and must not be sorted to find the shortest reversal.
    for column in [Q,V]:
        if min(total[ok,column])<=0:
            print('distributed',group,column,'already reversible within two')
            continue
        best = {}
        for i in np.flatnonzero(size1&ok):
            if not i or deltas[i,column]>=0:
                continue
            key = labels[i][0][0]
            if key not in best or deltas[i,column]<deltas[best[key],column]:
                best[key] = i
        running = start.copy()
        changed = []
        for i in sorted(best.values(),key=lambda ix:deltas[ix,column]):
            running += deltas[i]
            changed.extend(labels[i])
            if running[column]<=0:
                break
        check(changed,running,keys)
        assert running[H]>0
        print('distributed',group,'Q-base' if column==Q else 'Q-D',
              'reverse' if running[column]<=0 else 'survives',
              len(changed),row_summary(running),changed)


def main(train,may):
    files = {key:(frames,rows) for key,frames,rows in ct.recordings(may)}
    assert len(files)==17 and sum(len(rows) for _,rows in files.values())==399
    coef = fits(train)
    plain = original(files,coef)
    check = judge(files,coef)
    singles,pairs = candidates(files,plain,coef)
    print('counts',len(singles),len(pairs),'within-sheet pairs',flush=True)
    assert len(singles)==399
    for group in ['pool']+sorted(set(ct.DATES.values())):
        keys = [k for k in files if group=='pool' or ct.DATES[k[:6]]==group]
        challenge(keys,group,plain,*cases(keys,singles,pairs),check)
    print('check all minima and distributed witnesses agree with CT-01 features')


if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]))
