"""S89. Open generator roles only after checking the frozen measurement arrays."""
from pathlib import Path
import sys,time,json,csv,itertools
import numpy as np
from scipy.stats import beta
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s89_lock import ROOT,ARMS,MODES,SEAL,LOCK,SCORES,binding,validate
from s89_source import sha,settings,order,DEN
TRUTH=ROOT/'s89-truth.json'
DRAWS=ROOT/'s89-draws.csv'
ACC=ROOT/'s89-cross.csv'
SUMMARY=ROOT/'s89-summary.csv'
DEC=ROOT/'s89-decisions.json'
LEDGER=ROOT/'s89-ledger.json'

def inspect(d,idx,meta,counts):
    roles=[]
    ready=[True,True]
    with np.load(ROOT/f's89-chunk-{d:02d}.npz',allow_pickle=False) as z:
        for r in range(2):
            u,ids,t,*_=settings(d,r)
            assert meta[d][r]==dict(u=u.tolist(),ids=ids.tolist(),samples=t.tolist())
            roles.append((u,ids))
            for m,clock in enumerate(('wh','ac')):
                for c,k in np.ndindex(4,4):
                    y=z[f'{idx[d,c,k,r]}_{clock}']
                    assert counts[m,c,2*k+r]==len(y)
                    if c!=3 and (len(y)!=30 or np.max(abs(y-DEN*t))>DEN*560):
                        ready[m]=False
    assert np.array_equal(roles[0][0],roles[1][0])
    return roles[0][0],np.stack([v[1] for v in roles]),ready


def comparisons(u):
    probe=abs(u)==1/1024
    sign=(u[:,None]*u[None,:])>0
    a,b=np.where(probe[:,None]&~probe[None,:]&sign)
    assert len(a)==112
    same=(probe[:,None]==probe[None,:])&sign
    diff=(probe[:,None]!=probe[None,:])&sign
    x,y,z=np.where(same[:,:,None]&diff[:,None,:])
    assert len(x)==1680 and np.all(np.bincount(x)==56)
    return a,b,x,y,z


def metric(win,n):
    if win is None:
        q=np.full(8,-1)
        same=ties=-1
    else:
        assert win.shape==(8,n)
        q=n+win.sum(1)
        same=int((win>0).all(0).sum())
        ties=int((win==0).sum())
    passed=int(q.min()*2>=3*n and same*2>=n)
    return dict(**{f'q{i}':int(v) for i,v in enumerate(q)},same=same,ties=ties,passed=passed)


def evaluate(q,ids,comp,valid,paired):
    n=112 if paired else 1680
    if not valid:
        return metric(None,n)
    a,b,x,y,z=comp
    first=np.argsort(ids,axis=1)
    views=[]
    for j,v in enumerate(q):
        u=first[j%2]
        if paired:
            views.append(np.sign(v[u[a]]-v[u[b]]))
        else:
            w=first[1-j%2]
            views.append(np.sign(v[u[x],w[z]]-v[u[x],w[y]]))
    return metric(np.stack(views),n)


def score():
    validate()
    assert json.loads(LOCK.read_text())==binding() and sha(TRUTH)==json.loads(SEAL.read_text())['truth']
    truth=json.loads(TRUTH.read_text())
    idx=order()
    assert np.array_equal(idx,truth['index'])
    with np.load(SCORES,allow_pickle=False) as z:
        pair,cross,counts=[z[k] for k in ['localq','foreignq','counts']]
    rows,foreign=[],[]
    for d in range(24):
        u,ids,ready=inspect(d,idx,truth['settings'],counts[d])
        comp=comparisons(u)
        for a,arm in enumerate(ARMS):
            m=int(a>=2)
            base=dict(draw=d,arm=arm,complete=int(ready[m]),noise=int(np.min(counts[d,m,3])>=30))
            for p,mode in enumerate(MODES):
                for h,label in enumerate(('Edit','Null')):
                    for f,score in enumerate(('Rel','Direct')):
                        q=pair[d,a,h,p,f]
                        rows.append(dict(**base,mode=mode,case=label,score=score,
                                         **evaluate(q,ids,comp,ready[m],True)))
                for c,label in enumerate(('P','B','S')):
                    q=cross[d,a,c,p]
                    foreign.append(dict(**base,mode=mode,case=label,score='Near',
                                        **evaluate(q,ids,comp,ready[m],False)))
    assert len(rows)==2304 and len(foreign)==1728
    return rows,foreign


def bound(n):
    return float(beta.ppf(.05,n,25-n)) if n else 0.


def support(num):
    return bool(num>=20 and bound(num)>.5)


def advantage(q):
    # Rel, Direct by mode by view. 20 * sum difference >= 3 * denominator.
    for mode,slots in [(1,list(range(8))),(3,[2,3,4,5]),(3,[0,1,6,7])]:
        gap=q[:,2,slots]-q[:,mode,slots]
        if np.min(gap.sum(1))*20<3*224*len(slots):
            return False
    return True


def aggregate(rows,foreign):
    summary=[]
    details={}
    for arm in ARMS:
        data=[r for r in rows+foreign if r['arm']==arm]
        complete=sum(r['complete'] for r in data)//28
        noise=sum(r['noise'] for r in data)//28
        clean=noise<=1
        success={}
        q=np.zeros((24,2,4,8),dtype=int)
        for p,mode in enumerate(MODES):
            for label,score in [('Edit','Rel'),('Edit','Direct'),('Null','Rel'),('Null','Direct'),
                                ('P','Near'),('B','Near'),('S','Near')]:
                r=[v for v in data if (v['mode'],v['case'],v['score'])==(mode,label,score)]
                assert [v['draw'] for v in r]==list(range(24))
                ok={i for i,v in enumerate(r) if v['passed']}
                success[mode,label,score]=ok
                if label in ('B','S','Null') and len(ok)>1:
                    clean=False
                x=np.array([[v['q'+str(i)] for i in range(8)] for v in r])
                n=1680 if score=='Near' else 112
                if label=='Edit':
                    q[:,int(score=='Direct'),p]=x
                kept=x[x[:,0]>=0]
                def mean(y):
                    return float(np.mean(y)/(2*n)) if complete else ''
                summary.append(dict(arm=arm,mode=mode,case=label,score=score,complete=complete,
                                    noise=noise,passed=len(ok),lower=bound(len(ok)),auc=mean(kept),
                                    middle=mean(kept[:,2:6]),outer=mean(kept[:,[0,1,6,7]]),
                                    joint=sum(v['same'] for v in r if v['complete'])/(n*complete) if complete else ''))
        paired={mode:success[mode,'Edit','Rel']&success[mode,'Edit','Direct'] for mode in MODES}
        both=paired['Same']&paired['Whole']
        core={d for d in both if advantage(q[d])}
        cross=set.intersection(*(success[m,'P','Near'] for m in MODES))
        allfour=set.intersection(*paired.values())
        phase=clean and support(len(core)) and max(len(paired[m]) for m in ['Short','Long'])<=4
        details[arm]=dict(complete=complete,noise=noise,clean=clean,paired={m:len(v) for m,v in paired.items()},
                          allFour=len(allfour),both=len(both),core=sorted(core),lower=bound(len(core)),
                          phase=phase,unpaired=len(cross),unpairedLower=bound(len(cross)))
    u,h,d=[details[a] for a in 'UHD']
    cal=u['clean'] and support(u['allFour'])
    base=cal and h['clean'] and support(h['paired']['Same'])
    primary=base and h['phase']
    common=len(set(h['core'])&set(d['core']))
    independent=cal and support(u['unpaired'])
    return summary,dict(calibration=cal,baseline=base,primary=primary,common=common,
                        shared=primary and d['phase'] and support(common),crossCalibration=independent,
                        crossH=independent and h['clean'] and support(h['unpaired']),arms=details)


def write(f,rows,check):
    if check:
        with f.open(newline='') as stream:
            assert list(csv.DictReader(stream))==[{k:str(v) for k,v in r.items()} for r in rows]
    else:
        with f.open('x',encoding='utf8',newline='') as stream:
            if rows:
                w=csv.DictWriter(stream,fieldnames=list(rows[0]),lineterminator='\n')
                w.writeheader()
                w.writerows(rows)


def dump(f,x,check):
    if check:
        assert json.loads(f.read_text())==x
    else:
        with f.open('x',encoding='utf8',newline='') as stream:
            json.dump(x,stream,indent=2,allow_nan=False)


def main(check):
    start=time.process_time()
    outputs=[DRAWS,ACC,SUMMARY,DEC]
    if not check:
        assert not any(f.exists() for f in outputs+[LEDGER])
    rows,comp=score()
    summary,decision=aggregate(rows,comp)
    for f,z in zip(outputs,(rows,comp,summary)):
        write(f,z,check)
    dump(DEC,decision,check)
    dump(LEDGER,dict(lock=sha(LOCK),truth=sha(TRUTH),files={f.name:sha(f) for f in outputs}),check)
    print('PASS 2304 paired rows, 168 summaries',len(comp),'cross rows',sha(LEDGER),'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        main(bool(sys.argv[1:]))
