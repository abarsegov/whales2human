"""S57. Score sealed clock interventions using the unchanged S56 Fractional rule."""
import csv,hashlib,json,sys,time
from collections import Counter
from pathlib import Path
import numpy as np
from scipy.stats import binom
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s57_events import EVENTS,PIN,N,clocks,panel,STEP
from s56_source import CASES,DEN,sha,code,VIEWS
from s56_score import score
from s56_predict import timing
BASE=CASES[:4]+CASES[5:6]+CASES[7:]
METRICS=[k.lower() for k in BASE]+['strict','safe','paired']
LEDGER=ROOT/'s57-ledger.json'


def align(row,k):
    t=np.asarray(row['times'][k],dtype=np.int64)
    q=timing(t)
    case=row['case']
    if case in CASES[:2]:
        rec=dict(row,row=0,view='A')
        val=score(rec,dict(q,arm=k),t,'Fractional')['recovered']
    else:
        val=-1 if case=='Permuted' else 1-q['fcall']
    return dict(panel=row['panel'],draw=row['draw'],clock=k,case=case,period=q['period'],
                call=q['fcall'],flat=q['flat'],score=q['fs'],ok=val)


def combine(recs):
    cases={(r['clock'],r['case']):r for r in recs}
    panel=recs[0]['panel']
    d=recs[0]['draw']
    arms={k:[k] for k in dict.fromkeys(r['clock'] for r in recs)}
    assert len(recs)==len(cases)==9*len(arms)
    arms.update(G=['G0','G1'])
    if panel=='fresh':
        arms.update(F=['F0','F1'])
    else:
        arms.update(H=['H0','H1','H2','H3'],A=['A0','A1','A2','A3'])
    for arm,keys in arms.items():
        counts={k.lower():int(all(cases[a,k]['ok'] for a in keys)) for k in BASE}
        def matched(a):
            x=cases[a,'Oscillator']
            y=cases[a,'Permuted']
            return x['period'] and y['period'] and x['score']-y['score']>=.10
        yield dict(panel=panel,draw=d,arm=arm,**counts,strict=int(all(counts.values())),
                   safe=int(all(cases[a,'Ambiguous']['ok'] for a in keys)),
                   paired=int(all(matched(a) for a in keys)))


def validate_old(records,dec):
    lookup={(r['draw'],r['arm']):r for r in dec if r['panel']=='prior'}
    checked=0
    for filename in ('s56-draws.csv','s56-exact.csv'):
        with (ROOT/filename).open(newline='') as f:
            for q in csv.DictReader(f):
                if q['rule']=='Fractional':
                    r=lookup[int(q['draw']),q['arm']]
                    assert all(int(q[k])==r[k] for k in METRICS)
                    checked+=1
    assert checked==72
    lookup={(r['draw'],r['clock'],r['case']):r for r in records if r['panel']=='prior'}
    count=0
    with (ROOT/'s56-scores.csv').open(newline='') as f:
        for q in csv.DictReader(f):
            if q['rule']=='Fractional':
                k=q['arm']+str(VIEWS.index(q['view']))
                r=lookup[int(q['draw']),k,q['case']]
                assert [r['period'],r['call']]==[int(q['period']),int(q['call'])]
                if q['case'] in CASES[:2]:
                    assert r['ok']==int(q['recovered'])
                count+=1
    assert count==1728


def contrast(draws,left,right,test):
    x,y=draws[left],draws[right]
    only=len(x-y)
    other=len(y-x)
    r=dict(both=len(x&y),left=only,right=other,neither=(N if test else 24)-len(x|y))
    if test:
        prob=float(binom.sf(only-1,only+other,.5)) if only+other else 1.
        r.update(p=prob,delta=(only-other)/N,material=prob<=.025 and 10*(only-other)>=N)
    return r


def totals(dec):
    result={}
    for panel,n,comparisons in [('fresh',N,[('Exact','G'),('F','G')]),
                               ('prior',24,[('Exact','G'),('G','H'),('G','A'),('Exact','H'),('Exact','A')])]:
        arms=list(dict.fromkeys(w['arm'] for w in dec if w['panel']==panel))
        sums={}
        hits={}
        for a in arms:
            group=[q for q in dec if q['panel']==panel and q['arm']==a]
            assert len(group)==n and {q['draw'] for q in group}==set(range(n))
            sums[a]={k:sum(q[k] for q in group) for k in METRICS}
            hits[a]={q['draw'] for q in group if q['strict']}
        cmp={a+'-'+b:contrast(hits,a,b,panel=='fresh') for a,b in comparisons}
        paths={}
        for v in (['H','A'] if panel=='prior' else ['F']):
            paths[v]=dict(sorted(Counter(''.join(str(int(i in hits[a])) for a in ('Exact','G',v))
                                          for i in range(n)).items()))
        result[panel]=dict(n=n,totals=sums,comparisons=cmp,paths=paths)
    return result


def event_error(groups):
    stats=[]
    for i in range(4):
        grid='G'+str(i//2)
        for arm in (grid,'H'+str(i),'A'+str(i)):
            diff=[]
            offset=[]
            for q in groups:
                if q['case']=='Noise':
                    continue
                times=q['times']
                cur=np.asarray(times[arm],np.int64)
                diff.extend(cur-np.asarray(times['Exact'],np.int64))
                offset.extend(cur-np.asarray(times[grid],np.int64))
            step=np.array(offset)
            assert np.all(step%STEP==0)
            ms=np.array(diff)/(16.*DEN)
            stats.append(dict(view=VIEWS[i],arm=arm,n=len(ms),different=int(np.count_nonzero(step)),
                              earlier=int((step<0).sum()),later=int((step>0).sum()),
                              max_steps=int(np.max(abs(step))//STEP),
                              mae_ms=float(abs(ms).mean()),median_ms=float(np.median(abs(ms))),
                              p95_ms=float(np.percentile(abs(ms),95)),bias_ms=float(ms.mean())))
    return stats


def save(name,rows,check):
    path=ROOT/('s57-'+name+'.csv')
    if check:
        with path.open(newline='') as f:
            assert list(csv.DictReader(f))==[{k:str(v) for k,v in w.items()} for w in rows]
    else:
        with path.open('x',newline='') as f:
            out=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
            out.writeheader()
            out.writerows(rows)
    return path


def main():
    if sys.argv[1:]==['--toy']:
        group,_=panel(N,False,clocks())
        r=[align(q,a) for q in group for a in q['times']]
        assert len(r)==45 and len(list(combine(r)))==7
        stats=contrast(dict(a=set(range(80)),b=set(range(30))),'a','b',True)
        assert stats['material'] and stats['p']==.5**50
        print('PASS engineering timing rule and registered contrasts')
        return
    check=sys.argv[1:]==['--check']
    assert check or (len(sys.argv)==1 and not LEDGER.exists())
    start=time.process_time()
    pin=json.loads(PIN.read_text())
    assert pin['events']==sha(EVENTS) and all(code(ROOT/n)==val for n,val in pin['scripts'].items())
    assert all(code(ROOT/n)==val for n,val in json.loads((ROOT/'s56-seal.json').read_text())['scripts'].items()
               if n in ('s56_predict.py','s56_score.py','s56_source.py'))
    records,dec,prior=[],[],[]
    with EVENTS.open() as f:
        for which,n in (('prior',24),('fresh',N)):
            for d in range(n):
                group=[json.loads(next(f)) for _ in CASES]
                assert [(q['panel'],q['draw'],q['case']) for q in group]==[(which,d,k) for k in CASES]
                if which=='prior':
                    prior.extend(group)
                rows=[align(q,a) for q in group for a in q['times']]
                records.extend(rows)
                dec.extend(combine(rows))
        assert not f.readline()
    assert len(records)==19656 and len(dec)==3024
    validate_old(records,dec)
    err=event_error(prior)
    paths=[save(name,rows,check) for name,rows in [('records',records),('scenes',dec),('timing',err)]]
    stats=totals(dec)
    g=ROOT/'s57-results.json'
    if check:
        assert stats==json.loads(g.read_text())
    else:
        with g.open('x') as out:
            json.dump(stats,out,indent=2)
    result=dict(seal=sha(PIN),files={p.name:sha(p) for p in paths+[g]})
    if check:
        assert result==json.loads(LEDGER.read_text())
    else:
        with LEDGER.open('x') as f:
            json.dump(result,f,indent=2)
    print('PASS S57 scoring and S56 identity',sha(LEDGER),'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        main()
