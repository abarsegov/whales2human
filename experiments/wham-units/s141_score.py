"""Signed two-factor decomposition, interference and physical-clock controls."""
from pathlib import Path
import sys,time
import numpy as np
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s141_common import P,sha,dump,save,table,locked,standardized,TOL,METHODS

NAMES='values weights interaction placement r0 r1 t0 t1 residual0 residual1 shift1 shift0'.split()


def terms(z):
    a,b,c,d,e,f=[z[...,k,:] for k in range(6)]
    r0,r1,t0,t1=c-a,d-b,b-a,d-c
    r,t,p=(r0+r1)/2,(t0+t1)/2,d-a
    assert np.max(abs(r+t-p))<=TOL
    return (r,t,d-c-b+a,p,r0,r1,t0,t1,e-a,d-f,d-e,f-a)


def rms(x):
    return float(np.sqrt(np.mean(np.sum(x*x,axis=-1))))


def labels(r,t,k):
    if max(r,t)<=TOL:
        return 'zero','neutral'
    return ('values' if r>=2*t else 'weights' if t>=2*r else 'mixed',
            'cancel' if k>=.5 else 'reinforce' if k<=-.5 else 'neutral')


def stats(x):
    v=dict(zip(NAMES,map(rms,x)))
    r,t,p=v['values'],v['weights'],v['placement']
    denom=r*r+t*t
    dot=float(np.mean(np.sum(x[0]*x[1],axis=-1)))
    assert abs(denom+2*dot-p*p)<=TOL
    k=0. if max(r,t)<=TOL else 1-p*p/denom
    return dict(**v,K=k)


def decision(tag,cs,group):
    a,b=labels(cs['values'],cs['weights'],cs['K'])
    votes={x:sum(y['effect']==x or y['direction']==x for y in group)
           for x in ('values','weights','cancel','reinforce')}
    return dict(**tag,**cs,**{x+'_votes':n for x,n in votes.items()},
                dominant=a if votes.get(a,0)>=10 else 'unresolved',
                pattern=b if votes.get(b,0)>=10 else 'unresolved')


def gaps(z):
    v=terms(z[...,None])
    p=v[3][...,0]
    raw=abs(p)>=.5
    r0,r1,t0,t1,e,f=[x[...,0] for x in v[4:10]]
    def both(a,b):
        return (abs(a)>=.5)&(abs(b)>=.5)
    def same(a,b):
        return raw&both(a,b)&(a*p>0)&(b*p>0)
    return dict(placement=raw,r0=abs(r0)>=.5,r1=abs(r1)>=.5,t0=abs(t0)>=.5,t1=abs(t1)>=.5,
                both_r=both(r0,r1),both_t=both(t0,t1),persist_r=same(r0,r1),persist_t=same(t0,t1),
                residual0=abs(e)>=.5,residual1=abs(f)>=.5)


def measure(pred,prior,cross,scale):
    summary,draws,counts=[],[],[]
    for ai,m in enumerate(METHODS):
        orig,extra=prior[m],cross[m]
        for c,panel in enumerate('BI'):
            for s,render in enumerate('AF'):
                x=standardized(orig,extra,(s,slice(None),c),m,scale)
                p=pred[ai,s,:,c]
                for j,anchor in enumerate('01A'):
                    obj=dict(method=m,panel=panel,source=render,anchor=anchor)
                    flags=gaps(p[...,j,:])
                    counts.append(dict(**obj,n=720,**{k:int(a.sum()) for k,a in flags.items()}))
                    for domain,z in [('vector',x[...,j,:,:]),('ms',p[...,j,:,None])]:
                        tag=dict(**obj,domain=domain)
                        parts=terms(z)
                        group=[]
                        for d in range(12):
                            v=stats([a[d] for a in parts])
                            a,b=labels(v['values'],v['weights'],v['K'])
                            group.append(dict(**tag,draw=d+12,**v,effect=a,direction=b))
                        summary.append(decision(tag,stats(parts),group))
                        draws.extend(group)
                        del parts
                del x
        del orig,extra
    out={}
    for m in METHODS:
        for domain in ('vector','ms'):
            for mode,keys in [('wh','01'),('ac','A')]:
                rows=[r for r in summary if r['method']==m and r['domain']==domain and r['anchor'] in keys]
                assert len(rows)==4*len(keys)
                def joint(k):
                    return rows[0][k] if len({r[k] for r in rows})==1 else 'unresolved'
                out['_'.join((m,domain,mode))]=dict(dominant=joint('dominant'),pattern=joint('pattern'))
    return dict(summary=summary,draws=draws,gaps=counts,gates=out)


def main(check):
    start=time.process_time()
    pred=locked()
    with (np.load(P/'s140-cells.npz',allow_pickle=False) as old,
          np.load(P/'s141-cells.npz',allow_pickle=False) as new,
          np.load(P/'s140-scales.npz',allow_pickle=False) as scale):
        out=measure(pred,old,new,scale)
    outputs={}
    for key,data in out.items():
        name='s141-'+key+('.json' if key=='gates' else '.csv')
        save(name,dump(data) if key=='gates' else table(data),check)
        outputs[name]=sha(name)
    save('s141-ledger.json',dump(dict(lock=sha('s141-lock.json'),outputs=outputs)),check)
    print('PASS S141 score',sha('s141-ledger.json'),'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Enable assertions')
    with threadpool_limits(1):
        main('--check' in sys.argv)
