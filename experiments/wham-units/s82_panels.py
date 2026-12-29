"""S82 retrospective. Compare paired middles on the common archived conditions."""
import csv,sys,itertools,json,time
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s82_lock import BIND,PINS,verify_lock,local,path,sha
from s82_intervention import consistency,align,middle,TRI
from s81_predict import MODES
from s81_source import ARMS
from s82_panelcheck import check as audit
SEEDS={76:26122776,78:26122778,79:26122879,80:26122880}
CASES=('Rank','Match','Flat','Burst','Noise')
METHOD=('axis','full')
ROWS=ROOT/'s82-rows.csv'
SUMMARY=ROOT/'s82-summary.csv'
GATES=ROOT/'s82-decisions.json'
LEDGER=ROOT/'s82-ledger.json'
VALUES=('total','pure','mixed','ties','resolved','compatible')


def parameters(i,d,r):
    def stream(s):
        return np.random.default_rng([SEEDS[i],d,s])
    g=stream(100*r)
    t=int(g.integers(35000,36501))+np.r_[0,np.cumsum(g.integers(2850,3251,29))]
    s=stream(1).permutation(np.repeat([-1,1],15))
    y=np.empty(30)
    for k in (-1,1):
        y[s==k]=k*stream(4+k).permutation(np.arange(1,30,2))/30
    ids=stream(20).permutation(30) if r else np.arange(30)
    return t,ids,y[ids]


def records(i,n):
    ledger=json.loads(path(i,'ledger.json').read_text())
    assert all(sha(ROOT/k)==v for k,v in ledger['files'].items())
    out={}
    with path(i,'records.csv').open(newline='') as f:
        for v in csv.DictReader(f):
            for m in (MODES if i==76 else [v['mode']]):
                k=int(v['draw']),v['case'],int(v['receiver']),v['arm'],m
                assert k not in out
                out[k]=v
    assert len(out)==14*n
    return out


def metadata(i,groups,schedules):
    truth=path(i,'truth.json')
    assert sha(truth)==json.loads(path(i,'seal.json').read_text())['truth']
    meta=json.loads(truth.read_text())
    assert len(meta)==12*len(groups)
    ref={}
    for d,r in itertools.product(range(24),range(2)):
        t,ids,y=parameters(i,d,r)
        assert tuple(t) not in schedules
        schedules.add(tuple(t))
        ref[d,r]=t,ids,y
    out={}
    for j,group in enumerate(groups):
        v=meta[group[0,0]]
        d,c,r=v['draw'],v['case'],v['receiver']
        for ph,b in np.ndindex(3,4):
            w=int(group[ph,b])
            assert meta[w]==dict(v,row=w,shift=64*b,phase=ph)
        t,ids,y=ref[d,r]
        if c!='Noise':
            assert v['identity']==ids.tolist() and v['samples']==t.tolist()
        else:
            assert not v['identity'] and not v['samples']
        if c=='Match':
            assert np.array_equal(v['labels'],np.sign(y))
        assert (d,c,r) not in out
        out[d,c,r]=j,ids,y
    assert len(out)==len(groups)
    return out


def assess(x,ids,y):
    target=middle(y)
    common=(np.ptp(np.sign(y[TRI]),axis=1)==0)
    assert common.sum()==910 and min(target)>=0
    ok=x==target
    a=int(np.sum(ok&common))
    b=int(np.sum(ok&~common))
    resolved,coherent=consistency(x)
    return dict(total=a+b,pure=a,mixed=b,ties=int(np.sum(x<0)),ordered=int(a>=455 and b>=1969),
                resolved=resolved,compatible=coherent,canon=align(x,ids))


def paired(q):
    ready=all(v is not None for v in q)
    v=dict(complete=int(ready),ordered=int(ready and all(v['ordered'] for v in q)))
    for k in VALUES:
        v[k]=(q[0][k]+q[1][k])*.5 if ready else -3.
    if ready:
        a,b=[u['canon'] for u in q]
        v['agree']=int(np.sum((a==b)&(a>=0)))
    else:
        v['agree']=-1
    return v


def panel(i,schedules):
    n=PINS[i][0]*48
    old=records(i,n)
    with np.load(path(i,'predictions.npz'),allow_pickle=False) as z:
        groups,g=z['groups'],z['ptr']
    order=metadata(i,groups,schedules)
    with np.load(local(i),allow_pickle=False) as z:
        p,coords,t,vals=[z[k] for k in ('cp','coord','ptr','values')]
    out=[]
    for j,k,d,c in itertools.product(range(7),range(2),range(24),CASES):
        a,m=ARMS[j],MODES[k]
        pair=[[],[]]
        available=0
        for r in (0,1):
            b,ids,y=order[d,c,r]
            h=14*b+2*j+k
            orig=old[d,c,r,a,m]
            suffix=m if i==76 else ''
            act=int(g[h+1]>g[h])
            assert act==int(orig['available'+suffix])
            available+=act
            sig=coords[p[h]:p[h+1]]
            usable=int(orig['valid'+suffix]) and len(sig)==30
            if i==80:
                assert int(usable)==int(orig['complete'])
            if not usable:
                for slot in pair:
                    slot.append(None)
                continue
            raw=vals[t[h]:t[h+1]]
            assert len(raw)==4060
            for l,x in enumerate((middle(sig),raw)):
                obs=assess(x,ids,y)
                if i==80 and not l:
                    for name in ('ordered','total','pure','mixed','ties'):
                        assert obs[name]==int(orig['unresolved' if name=='ties' else name])
                pair[l].append(obs)
        for h,part in zip(METHOD,pair):
            out.append(dict(panel=i,arm=a,mode=m,method=h,draw=d,case=c,available=available,**paired(part)))
    assert len(out)==3360
    return out


def med(x):
    return float(np.median(x)) if x else None


def summaries(rows):
    index={(v['panel'],v['arm'],v['mode'],v['method'],v['case'],v['draw']):v for v in rows}
    assert len(index)==len(rows)==13440
    result={}
    for i,a,m,h in itertools.product(PINS,ARMS,MODES,METHOD):
        q={c:[index[i,a,m,h,c,d] for d in range(24)] for c in CASES}
        n={c:sum(v['complete'] for v in q[c]) for c in CASES}
        accurate={c:{v['draw'] for v in q[c] if v['ordered']} for c in CASES}
        valid={d for d in range(24) if q['Rank'][d]['complete'] and q['Match'][d]['complete']}
        delta={d:q['Rank'][d]['agree']-q['Match'][d]['agree'] for d in valid}
        direct={d for d in valid if q['Rank'][d]['agree']>=2030 and delta[d]>=406}
        both=accurate['Rank']&direct
        null=all(n[c]>=20 and len(accurate[c])<=1 for c in CASES[1:4])
        row=dict(panel=i,arm=a,mode=m,method=h,common=len(valid),accuracy=len(accurate['Rank']),
                 direct=len(direct),both=len(both),nullOK=int(null),diff=med(list(delta.values())))
        row['pass']=int(len(both)>=20 and null)
        wins=set(both)
        for name,measure in [('gain','total'),('repeatGain','agree')]:
            change={d:q['Rank'][d][measure]-index[i,a,m,'axis','Rank',d][measure] for d in valid}
            row[name]=med(list(change.values())) if h=='full' else 0
            row[name+'Positive']=sum(x>0 for x in change.values())
            row[name+'Negative']=sum(x<0 for x in change.values())
            wins.intersection_update(d for d,x in change.items() if x>=203)
        row['margin']=len(wins)
        for c in CASES[:-1]:
            row[c+'Complete']=n[c]
            row[c+'Ordered']=len(accurate[c])
            for key in VALUES+('agree',):
                row[c+'_'+key]=med([v[key] for v in q[c] if v['complete']])
        row['NoiseAvailable']=sum(v['available'] for v in q['Noise'])
        result[i,a,m,h]=row
    def passes(a,h):
        return {i for i in PINS if result[i,a,'V4',h]['pass']}
    control=all(len(passes('U',h))==4 for h in METHOD)
    for i,h in itertools.product(PINS,METHOD):
        control=control and result[i,'U','V4',h]['NoiseAvailable']==0
        for a in ('B','T'):
            t=result[i,a,'V4',h]
            control=control and min(t['RankComplete'],t['MatchComplete'])>=20 and t['both']<=1
    gates=dict(control=control)
    for a in ('H','D'):
        f,b=passes(a,'full'),passes(a,'axis')
        loss=not b and all(result[i,a,'V4','full']['margin']>=20 for i in PINS)
        gates[a]=dict(full=control and len(f)==4,axis=control and len(b)==4,loss=control and len(f)==4 and loss)
    gates['shared']={k:gates['H'][k] and gates['D'][k] for k in ('full','axis','loss')}
    return list(result.values()),gates


def write_csv(p,rows,check):
    if check:
        with p.open(newline='') as f:
            assert list(csv.DictReader(f))==[{k:'' if x is None else str(x) for k,x in v.items()} for v in rows]
    else:
        with p.open('x',newline='') as f:
            w=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
            w.writeheader()
            w.writerows(rows)


def main(check):
    start=time.process_time()
    verify_lock()
    rows=[]
    schedules=set()
    for i in PINS:
        rows.extend(panel(i,schedules))
        print('Panel',i,'CPU',round(time.process_time()-start,3),flush=True)
    assert len(schedules)==192
    summary,decision=summaries(rows)
    assert audit(rows,summary,decision)
    write_csv(ROWS,rows,check)
    write_csv(SUMMARY,summary,check)
    for p,v in [(GATES,decision),(LEDGER,None)]:
        if v is None:
            v=dict(bound=sha(BIND),files={a.name:sha(a) for a in (ROWS,SUMMARY,GATES)})
        if check:
            assert json.loads(p.read_text())==v
        else:
            with p.open('x',encoding='utf8',newline='') as f:
                json.dump(v,f,indent=2,allow_nan=False)
    print('PASS four panels and 13440 rows',sha(LEDGER),'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Assertions and optional --check only')
    with threadpool_limits(limits=1):
        main(bool(sys.argv[1:]))
