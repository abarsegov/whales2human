"""Score all four measurements of each held physical event after the lock."""
from pathlib import Path
import sys,time
import numpy as np
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s139_fit import P,sha,save,read,table,dump,CODE,METHODS,BANKS,labels,source

EDGES=[0,.125,.25,1.,3.,5.]


def original(ids):
    y=labels(24)
    for side,n in enumerate((131,135)):
        meta=read(f's{n}-truth.json')
        assert np.array_equal(np.array(meta['index'])[:,:2].swapaxes(2,3),ids[side])
        with np.load(P/BANKS[side],allow_pickle=False) as z:
            for d,r in np.ndindex(24,2):
                m=meta['settings'][d][r]
                assert np.array_equal(m['delays'],y[d,:,r])
                times=np.array(m['samples'])*88200
                for c,j in np.ndindex(2,2):
                    num=ids[side][d,c,r,j]
                    for k in ('wh','ac'):
                        ticks=z[f'{num}_{k}']
                        assert len(ticks)==30 and np.max(abs(ticks-times))<=49392000
    return y[12:]


def load():
    lock=read('s139-lock.json')
    assert lock['methods']==METHODS and lock['views']==['A0','A30','F0','F30']
    assert lock['code']=={n:sha(n) for n in CODE}
    assert sha('s139-predictions.npy')==lock['predictions']
    files,ids,support=source()
    assert files==lock['inputs'] and sha('s139-support.csv')==lock['support']
    assert (P/'s139-support.csv').read_bytes()==table(support)
    pred=np.load(P/'s139-predictions.npy',allow_pickle=False)
    assert pred.shape==(8,12,2,2,30,4) and np.isfinite(pred).all()
    return pred,original(ids)


def flags(pred,true):
    assert pred.shape==true.shape+(4,) and np.isfinite(pred).all()
    diff=np.abs(pred-true[...,None])
    span=np.ptp(pred,axis=-1)
    lower=diff.max(axis=-1)
    ok=lower<.25
    conflict=span>=.5
    assert not (ok & conflict).any()
    return dict(ok=ok,signed=ok & np.all(pred*true[...,None]>0,axis=-1),
                A=diff[...,:2].max(axis=-1)<.25,F=diff[...,2:].max(axis=-1)<.25,
                conflict=conflict,short_miss=(~ok)&(~conflict),
                placement=(abs(pred[...,::2]-pred[...,1::2]).max(axis=-1)>=.5),
                rendering=(abs(pred[...,:2]-pred[...,2:]).max(axis=-1)>=.5)),lower,diff


def counts(bits):
    return {k:int(v.sum()) for k,v in bits.items()}


def score(pred,y):
    totals,views,bands,draws=[],[],[],[]
    for a,method in enumerate(METHODS):
        for c,panel in enumerate('BI'):
            tag=dict(method=method,panel=panel)
            true=y[:,c]
            bits,worst,errors=flags(pred[a,:,c],true)
            ok=bits['ok']
            path=ok.all(axis=-1)
            hits=ok.sum(axis=(1,2))
            omit=hits.sum()-hits
            v=np.sort(worst.ravel())
            totals.append(dict(**tag,events=len(v),**counts(bits),paths=int(path.sum()),
                               delete_min=int(omit.min()),delete_max=int(omit.max()),delete_n=660,
                               median=float(v[359]),p95=float(v[683]),maximum=float(v[-1])))
            for j,name in enumerate(('A0','A30','F0','F30')):
                z=errors[...,j]
                views.append(dict(**tag,view=name,n=z.size,hits=int((z<.25).sum()),
                                  mae=float(z.mean()),max_error=float(z.max())))
            group=np.searchsorted(EDGES[1:-1],abs(true),side='right')
            for k in range(5):
                pick=group==k
                bands.append(dict(**tag,lo=EDGES[k],hi=EDGES[k+1],n=int(pick.sum()),
                                  **counts({n:x[pick] for n,x in bits.items()})))
            for i in range(12):
                draws.append(dict(**tag,draw=i+12,n=60,paths=int(path[i].sum()),
                                  **counts({n:x[i] for n,x in bits.items()})))
    good={key:all(r['ok']*20>=19*r['events'] for r in totals if r['method']==key) for key in ['P']}
    sweep={r['panel']:r['paths']==24 for r in totals if r['method']=='H'}
    gates=dict(usable=good['P'],H=sweep,passed=good['P'] and all(sweep.values()))
    return dict(summary=totals,views=views,bands=bands,draws=draws,gates=gates)


def main(check):
    tic=time.process_time()
    outputs={}
    for k,v in score(*load()).items():
        name='s139-'+k+('.json' if k=='gates' else '.csv')
        save(name,dump(v) if k=='gates' else table(v),check)
        outputs[name]=sha(name)
    save('s139-ledger.json',dump(dict(lock=sha('s139-lock.json'),outputs=outputs)),check)
    print('PASS S139 score',sha('s139-ledger.json'),'CPU',round(time.process_time()-tic,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Enable assertions')
    with threadpool_limits(1):
        main('--check' in sys.argv)
