"""S91. Open generator roles only after checking the frozen measurement arrays."""
from pathlib import Path
import sys,time,json,csv,itertools
import numpy as np
from scipy.stats import beta
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s91_lock import ROOT,ARMS,MODES,CONDS,CLOCKS,SEAL,LOCK,SCORES,binding,validate
from s91_source import sha,settings,order,DEN
TRUTH=ROOT/'s91-truth.json'
DRAWS=ROOT/'s91-query.csv'
ACC=ROOT/'s91-assignment.csv'
SUMMARY=ROOT/'s91-summary.csv'
DEC=ROOT/'s91-decisions.json'
LEDGER=ROOT/'s91-ledger.json'


def inspect(d,idx,meta,counts):
    assert settings(d)==meta
    t=np.array(meta['samples'])
    eligible=[True,True]
    with np.load(ROOT/f's91-chunk-{d:02d}.npz',allow_pickle=False) as f:
        for c,k,r in np.ndindex(4,2,4):
            for m,clock in enumerate(('wh','ac')):
                y=f[f'{idx[d,c,k,r]}_{clock}']
                assert counts[m,c,k,r]==len(y)
                if c!=3 and (len(y)!=30 or np.max(abs(y-DEN*t))>DEN*560):
                    eligible[m]=False
    a,u,b,v=np.array(meta['roles'])
    assert (a+u==1).all() and (b+v==1).all() and sum(a==b)==15
    return np.where(a==b,1,-1),eligible


def margins(z):
    p,q,r,s=z.reshape(30,4).T
    return np.stack([q-p,r-s,r-p,q-s]),q+r-p-s


def metric(win,ok):
    n=len(win)
    assert win.shape==(n,30) and n in (2,8)
    if not ok:
        credit=np.full(n,-1)
        same=ties=-1
    else:
        credit=30+np.sum(win,axis=1)
        same=int(np.sum(np.all(win>0,axis=0)))
        ties=int((win==0).sum())
    return dict(**{f'q{i}':int(v) for i,v in enumerate(credit)},same=same,ties=ties,
                passed=int(min(credit)>=45 and same>=15))


def evaluate(q,answer,p,ok):
    one=[]
    two=[]
    for k in (0,1):
        first,second=margins(q[k,k^p])
        one.extend(first)
        two.append(second)
    return [metric(np.sign(np.array(z)*answer),ok) for z in (one,two)]


def score():
    validate()
    assert json.loads(LOCK.read_text())==binding() and sha(TRUTH)==json.loads(SEAL.read_text())['truth']
    truth=json.loads(TRUTH.read_text())
    idx=order()
    assert np.array_equal(idx,truth['index'])
    with np.load(SCORES,allow_pickle=False) as z:
        q,counts=z['q'],z['counts']
    rows=[[],[]]
    for d in range(24):
        answer,ready=inspect(d,idx,truth['settings'][d],counts[d])
        for a,arm in enumerate(ARMS+'WA'):
            m=int(arm not in 'HDW')
            base=dict(draw=d,arm=arm,complete=int(ready[m]),noise=int(np.min(counts[d,m,3])>=30))
            for w,clock in enumerate(CLOCKS if a<6 else CLOCKS[:1]):
                for c,case in enumerate(CONDS):
                    for p,mode in enumerate(MODES):
                        output=evaluate(q[d,a,w,c],answer,p,ready[m])
                        for bucket,rec in zip(rows,output):
                            bucket.append(dict(**base,clock=clock,case=case,mode=mode,**rec))
    assert all(len(r)==2016 for r in rows)
    return rows


def bound(n):
    return float(beta.ppf(.05,n,25-n)) if n else 0.


def support(s):
    return len(s)>=20 and bound(len(s))>.5


def aggregate(rows,other):
    summary=[]
    details={}
    passing={}
    gain={}
    for arm in ARMS+'WA':
        clean=True
        clocks=CLOCKS if arm in ARMS else CLOCKS[:1]
        ok={}
        rates={}
        for tag,items,n in [('Query',rows,8),('Assignment',other,2)]:
            bykey={}
            for v in items:
                if v['arm']==arm:
                    bykey.setdefault((v['clock'],v['case'],v['mode']),[]).append(v)
            for clock,case,mode in itertools.product(clocks,CONDS,MODES):
                group=bykey[clock,case,mode]
                assert [v['draw'] for v in group]==list(range(24))
                complete=sum(r['complete'] for r in group)
                noise=sum(r['noise'] for r in group)
                passed={d for d,r in enumerate(group) if r['passed']}
                ok[tag,clock,case,mode]=passed
                clean=clean and noise<=1 and (case!='Burst' or len(passed)<=1)
                scores=np.array([[r['q'+str(i)] for i in range(n)] for r in group])
                rates[tag,clock,case,mode]=scores.sum(1)
                summary.append(dict(arm=arm,clock=clock,case=case,mode=mode,score=tag,complete=complete,noise=noise,
                                    passed=len(passed),lower=bound(len(passed)),
                                    rate=float(scores[scores[:,0]>=0].mean()/60) if complete else '',
                                    joint=sum(r['same'] for r in group if r['complete'])/(30*complete) if complete else ''))
        passed={}
        for case,mode in itertools.product(CONDS,MODES):
            passed[case+mode]=set.intersection(*(v for k,v in ok.items() if k[2:]==(case,mode)))
        passing[arm]=passed
        g=passed['HeldSame'].copy()
        for clock in clocks:
            for tag,n in [('Query',8),('Assignment',2)]:
                delta=rates[tag,clock,'Held','Same']-rates[tag,clock,'Free','Same']
                g.intersection_update(np.flatnonzero(delta>=9*n).tolist())
        gain[arm]=g
        every=set.intersection(*(passed[c+m] for c,m in itertools.product(CONDS[:2],MODES)))
        details[arm]=dict(clean=clean,noise=noise,complete=complete,counts={k:len(v) for k,v in passed.items()},
                          every=len(every),gain=sorted(g),freeLower=bound(len(passed['FreeSame'])))
    cal=details['U']['clean'] and details['U']['every']>=20 and bound(details['U']['every'])>.5
    qualified={}
    for arm in ARMS:
        timing='W' if arm in 'HD' else 'A'
        q=passing[arm]
        same=q['FreeSame']
        unique=same-passing[timing]['FreeSame']
        robust=same&q['FreeShift']
        gains=gain[arm]-passing[timing]['HeldSame']
        qualified[arm]=gains
        calibrated=cal and details[arm]['clean']
        primary=calibrated and support(same)
        details[arm].update(robust=len(robust),unique=len(unique),specific=primary and support(unique) and details[timing]['clean'],
                            validated=primary,transfer=primary and support(robust),qualified=sorted(gains),
                            gainLower=bound(len(gains)),carrier=calibrated and details[timing]['clean'] and
                            len(same)<=4 and support(gains))
    for arm,success in passing.items():
        every=set.intersection(*(success[c+m] for c,m in itertools.product(CONDS[:2],MODES)))
        groups=dict(**success,Every=every,Gain=gain[arm])
        if arm in ARMS:
            groups['Qualified']=qualified[arm]
        details[arm]['prefixSuffix']={name:[len(v&set(range(20))),len(v&set(range(20,24)))] for name,v in groups.items()}
    common=qualified['H']&qualified['D']
    h=details['H']
    return summary,dict(calibration=cal,primary=h['validated'],robust=h['transfer'],specific=h['specific'],
                        carrier=h['carrier'],shared=h['carrier'] and details['D']['carrier'] and support(common),
                        overlap=len(common),arms=details)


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
    print('PASS 2016 queries, 168 summaries',len(comp),'assignments',sha(LEDGER),'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        main(bool(sys.argv[1:]))

