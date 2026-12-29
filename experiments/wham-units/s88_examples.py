"""S88. Analytic fixtures and engineering draw 24 only."""
from pathlib import Path
import sys,time
import numpy as np
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s88_source import panel,settings,grid,origin,SHIFTS
from s88_lock import all_scores,factorial,view,SCALE,ARMS,PAIRS
from s88_score import metrics,parts,lower,SINGLES,aggregate
from s88_verify import reconstruct,values,check_numeric,check_native,component_check,row_check,SETS


def run():
    start=time.process_time()
    rng=np.random.default_rng(82)
    wave,meta,_=panel(24)
    assert meta==[reconstruct(24,r) for r in (0,1)]
    u=np.asarray(meta[0]['u'])
    ids=np.stack([v['ids'] for v in meta])
    hit=abs(u)==1/1024
    base=np.sign(u)[:,None]
    changed=base*np.where(hit,.65,1.)[:,None]
    identity={k:base for k in ['Pp','Pb','Bp','Bb','Oo','Po','Ss','Sb','Bs']}
    signal=dict(identity,Pp=changed,Pb=changed,Po=changed)
    move=dict(identity,Pp=changed,Bp=changed)
    joint=dict(identity,Pp=changed)
    for z in (identity,signal,move,joint):
        score,p=all_scores(z)
        alt,q=values({k.lower():v for k,v in z.items()})
        check_numeric(alt,score,np.rint(score*SCALE).astype('i8'))
        np.testing.assert_allclose(p,q,atol=1e-13)
        component_check(q,hit,parts(p,hit))
        if z is signal:
            assert not p[:,1:4].any() and np.all(p[hit,0]>0)
            for name in ('Total','FixedB','FixedP'):
                n=list(PAIRS).index(name)
                for vec in score[2*n:2*n+2]:
                    vals=np.stack([vec[ids[i%2]] for i in range(4)])
                    r=metrics(vals,u,ids,True)
                    assert r['passed'] and r['same']==112 and r['q0']==224
                    row_check(vals,u,ids,True,dict(r,complete=1))
                    assert not metrics(-vals,u,ids,True)['passed']
            assert not score[6:10].any()
        elif z is move:
            assert not p[:,0].any() and not p[:,2].any() and not score[2:6].any()
        elif z is joint:
            assert np.all(p[hit,2]>0) and np.allclose(p[:,0],p[:,1])
        else:
            assert not p.any()
    q=np.zeros((4,30))
    assert metrics(q,u,ids,True)['ties']==448 and not metrics(q,u,ids,False)['passed']
    assert lower(19)>.5 and lower(20)>.5 and lower(0)==0
    records=[]
    for d in range(24):
        for a in ARMS+'WA':
            labels=[('Movement','Timing')] if a in 'WA' else ([(t,j) for t in PAIRS for j in ['Rel','Direct']]+[(n,'Centrality') for n in SINGLES])
            for name,kind in labels:
                passed=int(d<20 and name in ('Total','FixedB','FixedP','CrossFixed','Single'))
                records.append(dict(arm=a,case=name,draw=d,kind=kind,passed=passed,noise=0,complete=1,
                                    q0=167+passed,q1=168,q2=168,q3=168,same=56,ties=0))
    assert aggregate(records,[])[1]['shared']
    next(v for v in records if v['arm']=='H' and v['case']=='FixedB' and v['kind']=='Direct')['passed']=0
    assert not aggregate(records,[])[1]['primary']
    next(v for v in records if v['arm']=='U' and v['case']=='Single')['passed']=0
    assert not aggregate(records,[])[1]['calibration']
    bank={}
    for c,k in np.ndindex(3,2):
        x=wave[c,k,0]
        t=check_native(x,SHIFTS[k])
        assert t.shape==(30,)
        bank[c,k,0]=dict(h=rng.normal(size=(459,64)).astype('f4'),d=rng.normal(size=(459,32)).astype('f4'),
                         x=x,ac=t,wh=t+np.arange(30,dtype=np.int64))
    for m in (0,1):
        for group in view(bank,0,0,m):
            s,p=all_scores(group)
            a,b=values({k.lower():v for k,v in group.items()})
            check_numeric(a,s,np.rint(s*SCALE))
            np.testing.assert_allclose(p,b,rtol=1e-9,atol=1e-9)
    print('PASS S88 engineered signal, timing, interaction and gate checks CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        run()
