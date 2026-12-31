"""Prespecified symmetric time and placement contrasts. No held labels are read."""
from pathlib import Path
import sys,time,csv
import numpy as np
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s140_common import P,sha,read,dump,table,save,checked,CELL,METHODS,MS
from s140_fit import features,stored_params

NAMES=('grid','peak','interaction','observed','fixed0','fixed30','midpoint')


def components(z):
    a,b,c,d=[z[...,i,j,:] for i,j in np.ndindex(2,2)]
    g=((c-a)+(d-b))/2
    m=((b-a)+(d-c))/2
    assert np.max(abs(g+m-(d-a)))<1.e-10
    return g,m,d-c-b+a,d-a,c-a,d-b,z[...,1,2,:]-z[...,0,2,:]


def direction(g,m):
    if max(g,m)<=1.e-7:
        return 'zero'
    return 'grid' if g>=2*m else 'peak' if m>=2*g else 'mixed'


def decide(g,m,directions):
    k=direction(g,m)
    return k if k in ('grid','peak') and directions.count(k)>=10 else 'unresolved'


def magnitude(z):
    return float(np.sqrt(np.mean(np.sum(z*z,axis=-1))))


def measure(z,tag):
    terms=components(z)
    scores=dict(zip(NAMES,map(magnitude,terms)))
    draws=[]
    for i in range(12):
        v={name:magnitude(arr[i]) for name,arr in zip(NAMES[:4],terms)}
        draws.append(dict(**tag,draw=12+i,**v,larger=direction(v['grid'],v['peak'])))
    votes=[r['larger'] for r in draws]
    return dict(**tag,**scores,grid_draws=votes.count('grid'),peak_draws=votes.count('peak'),
                result=decide(scores['grid'],scores['peak'],votes)),draws


def gapflags(v):
    change=v[...,1,:]-v[...,0,:]
    delta=v[...,1,1]-v[...,0,0]
    old=abs(delta)>=.5
    a,b,u=[abs(change[...,j])>=.5 for j in range(3)]
    same=(np.sign(change[...,0])==np.sign(delta))&(np.sign(change[...,1])==np.sign(delta))
    return dict(original=old,fixed0=a,fixed30=b,both=a&b,midpoint=u,persistent=old&a&b&same,
                lost=old&~a&~b,new_any=~old&(a|b),new_both=~old&a&b)


def analyze(pred,cells,scales):
    summary,draws,gaps,paired,timing=[],[],[],[],[]
    with (P/'s139-summary.csv').open(encoding='ascii',newline='') as f:
        old={(r['method'],r['panel']):int(r['placement']) for r in csv.DictReader(f)}
    for a,m in enumerate(METHODS):
        x=features(cells[m],stored_params(m,scales))
        for b,p in enumerate('BI'):
            for s,name in enumerate('AF'):
                tags=dict(method=m,panel=p,source=name)
                for label,z in [('vector',x[s,:,b]),('ms',pred[a,s,:,b,...,None])]:
                    row,group=measure(z,dict(**tags,domain=label))
                    summary.append(row)
                    draws.extend(group)
                flags=gapflags(pred[a,s,:,b])
                gaps.append(dict(**tags,n=720,**{k:int(v.sum()) for k,v in flags.items()}))
            combined=gapflags(pred[a,:,:,b])
            counts={k:int(combined[k].any(axis=0).sum()) for k in ('original','both','midpoint','persistent')}
            if m!='W':
                assert counts['original']==old[m,p]
            paired.append(dict(method=m,panel=p,n=720,**counts))
        del x
    t=cells['peaks']
    for s,b,q in np.ndindex(2,2,2):
        dt=np.abs(np.diff(t[s,:,b,...,q,:],axis=-1).ravel())/MS
        timing.append(dict(source='AF'[s],panel='BI'[b],detector=('wh','ac')[q],n=len(dt),
                           moved=int(np.count_nonzero(dt)),mean=float(dt.mean()),
                           rms=float(np.sqrt(np.mean(dt**2))),maximum=float(dt.max())))
    verdict={}
    for m in METHODS:
        for label in ('vector','ms'):
            outcomes=[v['result'] for v in summary if v['method']==m and v['domain']==label]
            assert len(outcomes)==4
            verdict[m+'_'+label]=outcomes[0] if len(set(outcomes))==1 else 'unresolved'
    return dict(summary=summary,draws=draws,gaps=gaps,paired=paired,timing=timing,gates=verdict)


def main(check):
    start=time.process_time()
    checked()
    lock=read('s140-lock.json')
    assert lock['cells']==sha('s140-cell-lock.json')
    assert lock['predictions']==sha('s140-predictions.npy') and lock['scales']==sha('s140-scales.npz')
    pred=np.load(P/'s140-predictions.npy',allow_pickle=False)
    assert pred.shape==(4,*CELL) and np.isfinite(pred).all()
    with np.load(P/'s140-cells.npz',allow_pickle=False) as z,np.load(P/'s140-scales.npz',allow_pickle=False) as scales:
        out=analyze(pred,z,scales)
    outputs={}
    for key,data in out.items():
        name='s140-'+key+('.json' if key=='gates' else '.csv')
        save(name,dump(data) if key=='gates' else table(data),check)
        outputs[name]=sha(name)
    save('s140-ledger.json',dump(dict(lock=sha('s140-lock.json'),outputs=outputs)),check)
    print('PASS S140 score',sha('s140-ledger.json'),'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Enable assertions')
    with threadpool_limits(1):
        main('--check' in sys.argv)
