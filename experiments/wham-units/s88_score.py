"""S88. Open generator roles only after checking the frozen factorial measurement arrays."""
from pathlib import Path
import sys,time,json,csv,itertools
import numpy as np
from scipy.stats import beta
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s88_lock import ROOT,ARMS,PAIRS,SEAL,LOCK,SCORES,binding,validate
from s88_source import sha,settings,order,DEN
TRUTH=ROOT/'s88-truth.json'
DRAWS=ROOT/'s88-draws.csv'
FACT=ROOT/'s88-components.csv'
SUMMARY=ROOT/'s88-summary.csv'
DEC=ROOT/'s88-decisions.json'
LEDGER=ROOT/'s88-ledger.json'
SINGLES=['Single','OneBinary','OneBurst']
N=112


def inspect(d,idx,meta,counts):
    roles=[]
    ready=[True,True]
    with np.load(ROOT/f's88-chunk-{d:02d}.npz',allow_pickle=False) as z:
        for r in range(2):
            u,ids,t,*_=settings(d,r)
            assert meta[d][r]==dict(u=u.tolist(),ids=ids.tolist(),samples=t.tolist())
            roles.append((u,ids))
            for m,clock in enumerate(('wh','ac')):
                for c,k in np.ndindex(4,2):
                    y=z[f'{idx[d,c,k,r]}_{clock}']
                    assert counts[m,c,2*k+r]==len(y)
                    if c!=3 and (len(y)!=30 or np.max(abs(y-DEN*t))>DEN*560):
                        ready[m]=False
    assert np.array_equal(roles[0][0],roles[1][0])
    return roles[0][0],np.stack([v[1] for v in roles]),ready


def metrics(q,u,ids,eligible):
    if not eligible:
        return dict(q0=-1,q1=-1,q2=-1,q3=-1,same=-1,ties=-1,passed=0)
    inner=np.abs(u)==1/1024
    i,j=np.where(inner[:,None]&~inner[None,:]&(u[:,None]*u[None,:]>0))
    assert len(i)==N and np.all(np.unique(i,return_counts=True)[1]==8)
    a=np.stack([q[k,np.argsort(ids[k%2])] for k in range(4)])
    hit=np.sign(a[:,i]-a[:,j])
    wins=N+hit.sum(axis=1)
    same=int((hit>0).all(0).sum())
    passed=int(min(wins)>=168 and same>=56)
    return dict(**{f'q{j}':int(v) for j,v in enumerate(wins)},same=same,ties=int((hit==0).sum()),passed=passed)


def parts(p,which):
    a,b,i,d,e=p[which].sum(axis=0)
    n=int(which.sum())
    assert n in [14,16]
    assert np.isclose(a+b+d,e,rtol=1e-9,atol=1e-9)
    return dict(F=float(np.sqrt(a/n)),T=float(np.sqrt(b/n)),total=float(np.sqrt(e/n)),
                ratio=float(a/(a+b)) if a+b else '',interaction=float(np.sqrt(i/(a+b))) if a+b else '',
                cross=float(d/(a+b)) if a+b else '')


def score():
    validate()
    assert json.loads(LOCK.read_text())==binding() and sha(TRUTH)==json.loads(SEAL.read_text())['truth']
    truth=json.loads(TRUTH.read_text())
    idx=order()
    assert np.array_equal(idx,truth['index'])
    with np.load(SCORES,allow_pickle=False) as z:
        q,p,moves,counts=[z[k] for k in ['q','powers','moves','counts']]
    rows,components=[],[]
    for d in range(24):
        u,ids,ready=inspect(d,idx,truth['settings'],counts[d])
        for a,arm in enumerate(ARMS+'WA'):
            m=int(arm not in 'HDW')
            ok=ready[m]
            base=dict(draw=d,arm=arm,complete=int(ok),noise=int(np.all(counts[d,m,3]>=30)))
            def append(case,kind,v):
                rows.append(dict(**base,case=case,kind=kind,**metrics(v,u,ids,ok)))
            if a>=6:
                append('Movement','Timing',moves[d,m])
                continue
            for j,name in enumerate(PAIRS):
                for i,kind in enumerate(('Rel','Direct')):
                    append(name,kind,q[d,a,:,2*j+i])
            for j,name in enumerate(SINGLES):
                append(name,'Centrality',q[d,a,:,20+j])
            if ok:
                for j in range(4):
                    mask=abs(u[ids[j%2]])==1/1024
                    for name,which in [('edited',mask),('anchor',~mask)]:
                        components.append(dict(draw=d,arm=arm,view=j,group=name,**parts(p[d,a,j],which)))
    assert len(rows)==3360
    return rows,components


def lower(n):
    return float(beta.ppf(.05,n,25-n)) if n else 0.


def med(values):
    z=[x for x in values if x!='']
    return float(np.median(z)) if z else None


def aggregate(rows,components):
    groups={}
    for v in rows:
        groups.setdefault((v['arm'],v['case'],v['kind']),[]).append(v)
    summary=[]
    success={}
    for (arm,name,kind),group in groups.items():
        assert len(group)==24 and len({v['draw'] for v in group})==24
        ok=[v for v in group if v['complete']]
        hit={v['draw'] for v in group if v['passed']}
        success[arm,name,kind]=hit
        s=dict(arm=arm,case=name,kind=kind,complete=len(ok),noise=sum(v['noise'] for v in group),
               hits=len(hit),lower=lower(len(hit)))
        x=np.array([[v[f'q{j}'] for j in range(4)] for v in ok],float)/224
        for j in range(4):
            s['view'+str(j)]=float(x[:,j].mean()) if ok else ''
        s['mean']=float(x.mean()) if ok else ''
        s['joint']=float(np.mean([v['same'] for v in ok])/112) if ok else ''
        s['ties']=float(np.mean([v['ties'] for v in ok])/448) if ok else ''
        summary.append(s)
    assert len(summary)==140
    def rates(a,tag):
        return success[a,tag,'Rel']&success[a,tag,'Direct']
    def passes(n):
        return n>=20 and lower(n)>.5
    details={}
    for a in ARMS:
        r=next(v for v in summary if v['arm']==a)
        coverage=r['complete']>=20 and r['noise']<20
        clean=coverage and all(len(success[a,tag,k])<20 for tag in ('NullTotal','NullFixed','NullTime') for k in ('Rel','Direct'))
        single=coverage and all(len(success[a,tag,'Centrality'])<20 for tag in SINGLES[1:])
        cases={}
        for tag in PAIRS:
            n=len(rates(a,tag))
            cases[tag]=dict(n=n,lower=lower(n),passed=clean and passes(n))
        p=cases['FixedB']['passed']
        donors=len(rates(a,'FixedB')&rates(a,'FixedP'))
        cross=len(rates(a,'FixedB')&rates(a,'CrossFixed'))
        data=[v for v in components if v['arm']==a]
        medians={g:{k:med([v[k] for v in data if v['group']==g]) for k in ('F','T','ratio','interaction','cross','total')}
                 for g in ['edited','anchor']}
        ratios=[]
        for d in range(24):
            values=[v['ratio'] for v in data if v['draw']==d and v['group']=='edited' and v['ratio']!='']
            if len(values)==4:
                ratios.append(min(values))
        details[a]=dict(controls=clean,singleControls=single,complete=r['complete'],noise=r['noise'],cases=cases,
                        single=single and passes(len(success[a,'Single','Centrality'])),donors=donors,
                        consistent=p and cases['FixedP']['passed'] and donors>=20,cross=cross,
                        robust=p and cases['CrossFixed']['passed'] and cross>=20,medians=medians,
                        ratiosDefined=len(ratios),minRatioMedian=med(ratios),magnitude=sum(v>=.75 for v in ratios))
    u=details['U']
    cal=u['single'] and all(u['cases'][tag]['passed'] for tag in ['Total','FixedB','FixedP','CrossFixed'])
    common=len(rates('H','FixedB')&rates('D','FixedB'))
    base=cal and details['H']['cases']['FixedB']['passed']
    return summary,dict(calibration=cal,primary=base,overlap=common,
                        shared=base and details['D']['cases']['FixedB']['passed'] and common>=20,arms=details)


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
    outputs=[DRAWS,FACT,SUMMARY,DEC]
    if not check:
        assert not any(f.exists() for f in outputs+[LEDGER])
    rows,comp=score()
    summary,decision=aggregate(rows,comp)
    for f,z in zip(outputs,(rows,comp,summary)):
        write(f,z,check)
    dump(DEC,decision,check)
    dump(LEDGER,dict(lock=sha(LOCK),truth=sha(TRUTH),files={f.name:sha(f) for f in outputs}),check)
    print('PASS 3360 draw rows, 140 view summaries',len(comp),'component rows',sha(LEDGER),'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        main(bool(sys.argv[1:]))
