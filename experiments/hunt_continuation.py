"""HP-03. Same inputs as HP-02."""
from collections import Counter
from functools import lru_cache
from itertools import permutations
from math import log
from pathlib import Path
from statistics import mean,median
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from hunt_prefix import load, STARTS, TAGS, DAYS, Decision, panel, minutes, histories, block, fit, fmt


def checked_panel(streams):
    prepared = {k:minutes(x,STARTS[k]) for k,x in streams.items()}
    resets = {k:np.r_[0,1+np.flatnonzero(np.diff(x)>300)] for k,(x,z) in streams.items()}

    @lru_cache(None)
    def check_minute(tag,m):
        t,z = streams[tag]
        lo,hi = t.searchsorted([60*m-STARTS[tag],60*(m+1)-STARTS[tag]])
        g,d = [],[]
        for i in range(max(1,lo),hi):
            j = resets[tag][resets[tag].searchsorted(i,side='right')-1]
            gap = t[i]-t[i-1]
            if .3<gap<2 and z[i]>150 and t[i]-t[j]>=300:
                g.append(gap)
                d.append(z[i])
        if len(g)>=15:
            return log(median(g)),log(median(d))

    @lru_cache(None)
    def check_block(tag,end):
        rows = [u for k in range(end-5,end) if (u:=check_minute(tag,k)) is not None]
        if len(rows)>=3:
            return [mean(col) for col in zip(*rows)]+[len(rows)]

    original,totals = panel(streams)
    retained = {(x.a,x.b,x.tick):x for x in original}
    assert len(retained)==len(original)==165
    rows,controls,ref = [],[],[]
    for a,b in permutations(sorted(TAGS),2):
        if a[:-1]!=b[:-1]:
            continue
        end = int((streams[b][0][-1]+STARTS[b])//60)
        for k in range(0,end+6,5):
            bx,ax = histories(prepared[b],k),histories(prepared[a],k-1)
            blocks = [check_block(b,k),check_block(b,k-5),check_block(a,k-1),check_block(a,k-6)]
            assert (None not in blocks)==(bx is not None and ax is not None)
            if None in blocks:
                continue
            y,z,w,v = blocks
            vec = np.r_[bx,ax[2:],ax[:2]]
            expected = np.array([e for r,s,l in ((y,z,0),(y,z,1),(y,z,2),(w,v,1),(w,v,2),(w,v,0))
                                 for e in (r[l],r[l]-s[l])])
            assert np.max(abs(vec-expected))<1e-11
            future = check_block(b,k+5)
            present = int(future is not None)
            assert present==int((a,b,k) in retained)==int(block(prepared[b],k+5) is not None)
            if present:
                old = retained[a,b,k]
                assert abs(old.y-(future[0]-y[0]))<1e-11
                assert np.max(abs(old.features-expected))<1e-11
            r = Decision(a,b,k,vec,present)
            rows.append(r)
            ref.append(expected)
            if streams[b][0][-1]+STARTS[b]>=60*(k+5):
                controls.append(r)
    assert len(rows)==211 and Counter(r.b[:-1] for r in rows)==totals
    x = np.array([r.features for r in rows])
    for power in (1,2):
        assert np.max(abs(np.mean(x**power,axis=0)-np.mean(np.array(ref)**power,axis=0)))<1e-10
    print('direct check passed',len(rows),len(retained),'moments 1 and 2, keys, features and changes')
    return rows,controls


def score(rows,report=False):
    x = np.array([r.features for r in rows])
    d = np.array([r.b[:-1] for r in rows])
    y = np.array([r.y for r in rows])
    losses,daily = [],[]
    for day in sorted(set(d)):
        test = d==day
        base = mean(y[d==s].mean() for s in sorted(set(d)-{day}))
        preds = [np.full(test.sum(),base)]
        for n in (6,10,12):
            p,_ = fit(x[~test,:n],y[~test],d[~test],x[test,:n])
            preds.append(np.clip(p,0,1))
        err = (np.array(preds).T-y[test,None])**2
        losses.extend(err)
        daily.append(err.mean(axis=0))
        if report:
            print(day,test.sum(),sum(y[test]),fmt(daily[-1]))
    avg = np.mean(daily,axis=0)
    if report:
        print('equal',fmt(avg),'pooled',fmt(np.mean(losses,axis=0)))
    return 100*(1-avg[-1]/avg[:-1]),sum(v[-1]<v[-2] for v in daily)


def evaluate(rows,title):
    print(title,len(rows),'successes',sum(x.y for x in rows))
    g,n = score(rows,True)
    deletions = [score([r for r in rows if r.b[:-1]!=d])[0][-1] for d in DAYS]
    print('gain pct',fmt(g),'wins',n,'omissions',fmt(deletions))
    adequate = all(sum(x.b[:-1]==d for x in rows)>=10 for d in DAYS) and sum(1-x.y for x in rows)>=30
    good = min(g)>=2 and n>=3 and min(deletions)>0
    print('decision',('advance' if good else 'failed') if adequate else 'insufficient')


if __name__=='__main__':
    rows,controls = checked_panel(load(*sys.argv[1:],subset=TAGS))
    evaluate(rows,'primary')
    evaluate(controls,'later B mark')
