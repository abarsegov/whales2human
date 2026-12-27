"""Independent integer replay of S42 event-level diagnostics, including missed peaks."""
from bisect import bisect_left
from collections import Counter
from pathlib import Path
import sys,csv
sys.path.insert(0,str(Path(__file__).resolve().parent))
import numpy as np
from s42_geometry import verify_chain

ROOT=Path(__file__).resolve().parent
POS=('Binary','M0','M2','Uniform')
VIEWS='ABEF'
TOL=1536*16000


def read(label):
    with (ROOT/('s42-'+label+'.csv')).open(encoding='utf8',newline='') as stream:
        return list(csv.DictReader(stream))


def replay(actual,sign,stamps,marks):
    # Map each event to the nearest admissible peak using sorted intervals.
    n=len(stamps)
    result=Counter(events=n)
    used=set()
    for t,y in zip(stamps,marks):
        left=bisect_left(actual,t-TOL)
        if left>=len(actual) or actual[left]>t+TOL:
            result['missed']+=1
            continue
        assert left not in used and (left+1>=len(actual) or actual[left+1]>t+TOL)
        used.add(left)
        true='positive' if y>0 else 'negative'
        result['true_'+true]+=1
        result['positive' if sign[left]>0 else 'negative']+=1
        if y!=sign[left]:
            result[true+'_wrong']+=1
            result['wrong']+=1
    m=len(used)
    result.update(matched=m,extra=len(actual)-m)
    time_ok=(20*m>=9*(n+len(actual)))
    sign_ok=bool(m) and 10*result['wrong']<=m
    return result,time_ok,sign_ok


def main():
    assert not replay([],[],[0],[1])[2]
    stamps=[4*TOL*i for i in range(10)]
    marks=[-1]*5+[1]*5
    amt,t,s=replay([x+TOL for x in stamps],[-1]*6+[1]*4,stamps,marks)
    assert t and s and amt['positive_wrong']==1 and amt['negative_wrong']==0
    assert replay(stamps[1:-1]+[stamps[-1],stamps[-1]+4*TOL],marks,stamps,marks)[1]
    verify_chain()
    truth={(int(r['draw']),r['case']): (tuple(int(x)*88200 for x in r['samples'].split()),
                                       tuple(map(int,r['signs'].split())))
           for r in read('truth') if r['region']=='Prefix' and r['case'] in POS}
    assert len(truth)==96
    with np.load(ROOT/'s42-tracks.npz',allow_pickle=False) as f:
        ix={(int(d),c,v):i for i,(d,c,v) in enumerate(zip(f['draw'],f['case'],f['view']))}
        keep,pred,ticks,arms=f['keep'],f['pred'],f['ticks'],f['arms']
    summaries=read('geometry')
    assert len(summaries)==16
    diag={(r['case'],r['path']):r for r in read('prefix-summary')}
    for r in summaries:
        c,arm=r['case'],r['arm']
        a=list(arms).index(arm)
        counts=Counter()
        for j in range(24):
            times=[]
            signs=[]
            for z,v in enumerate(VIEWS):
                k=ix[j,c,v]
                pts=np.flatnonzero(keep[k,a])
                raw=[int(ticks[z,p]) for p in pts]
                codes=[1 if pred[k,a,p,1]>=0 else -1 for p in pts]
                stats,tm,sn=replay(raw,codes,*truth[j,c])
                counts.update(stats)
                times.append(tm)
                signs.append(sn)
            counts['good_time_draws']+=int(all(times))
            counts['good_sign_draws']+=int(all(signs))
        for name,x in r.items():
            if name not in ('arm','case'):
                assert int(x)==counts[name],(c,arm,name)
        if a in (0,2):
            z=diag[c,'HH' if a==0 else 'AA']
            for name in ('missed','extra','wrong','matched','events'):
                assert int(z[name])==counts[name]
    print('PASS all 1536 views and 16 event summaries by integer replay')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    main()
