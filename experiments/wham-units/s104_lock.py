"""S104 signed projections using S102 training quartets. No simulator target access."""
import sys
from pathlib import Path
import numpy as np
from scipy.linalg import eigh
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s104_common import ROOT,ARMS,K,anonymous,inputs,encode,put,h,supported


def train(items):
    # All instances in a quartet share the scale of its four centered observations.
    assert items and all(len(m)==4 for m in items)
    units=[m/np.sqrt(np.square(m).sum()/4) for m in items]
    d=items[0].shape[-1]
    stack=np.concatenate([x.reshape(-1,d) for x in units],axis=0)
    means=np.vstack([x.mean(0) for x in units])
    T=stack.T@stack/(4*len(units))
    A=(4*(means.T@means/len(units))-T)/3
    assert abs(np.trace(T)-1)<1.e-10
    ridge=float(np.trace(T)/d)
    values,basis=eigh(A,T+ridge*np.eye(d),driver='gvd')
    best=float(values[-1])
    assert np.isfinite(best) and best>0
    gap=float(values[-1]-values[-2]) if d>1 else None
    assert d==1 or gap>np.max(abs(values))*1e-9
    v=basis[:,-1]
    w=v/np.linalg.norm(v)*np.sign(v[np.argmax(abs(v))])
    raw=float((w@A@w)/(w@T@w))
    assert np.isfinite(raw) and raw<=1+1.e-9
    return w,dict(recordings=len(items),ridge=ridge,leading=best,gap=gap,unpenalized=raw)


def main(check):
    fingerprint=inputs()
    target=ROOT/'s104-blind.npz'
    if not check:
        put('s104-start.json',encode(fingerprint))
    axes={}
    saved={}
    detail=[]
    with np.load(ROOT/'s103-blind.npz',allow_pickle=False) as old:
        axes['P']=old['HR']
        assert axes['P'].shape==(2,1280)
        for b in K:
            folds=anonymous(b)
            key=str(b)+'_'
            seen=set()
            ready={}
            with np.load(ROOT/f's{b}-events.npz',allow_pickle=False) as z:
                with_views=[(fold,group) for fold in range(2) for group in folds[fold]]
                n=240*len(K[b])
                assert len(z.files)==8*n
                counts={name:np.full(n,-1,dtype='i4') for name in ('wh','ac')}
                for fold,group in with_views:
                    assert len(set(group))==len(K[b]) and not seen.intersection(group)
                    seen.update(group)
                    times={(i,channel):z[f'{i}_{channel}'] for i in group for channel in counts}
                    for (i,channel),arr in times.items():
                        counts[channel][i]=len(arr)
                    ready[group[0]]=bool(supported(list(times.values())))
                assert seen==set(range(n))
                for channel,values in counts.items():
                    assert min(values)>=0
                    saved[key+channel]=values
                for a in 'HDJKUT':
                    features={}
                    for fold,group in with_views:
                        if ready[group[0]]:
                            m=np.stack([z[f'{i}_{a}'] for i in group])
                            assert m.shape[1]==counts['wh'][group[0]] and m.shape[2]==dict(H=1280,D=32,J=1280,K=32,U=4,T=1)[a]
                            assert m.dtype==np.float64 and np.isfinite(m).all()
                            features[group[0]]=m-m.mean(axis=1,keepdims=True)
                    if b==102:
                        fitted=[]
                        for fold in (0,1):
                            items=[features[g[0]] for g in folds[fold] if ready[g[0]]]
                            v,report=train(items)
                            detail.append(dict(arm=a,train=fold,**report))
                            fitted.append(v)
                        axes[a]=np.stack(fitted)
                    for r,group in with_views:
                        i=group[0]
                        for arm in ((a,'P') if a=='H' else (a,)):
                            out=np.array([])
                            if ready[i]:
                                f=features[i]
                                out=f@axes[arm][1-r]
                                assert np.isfinite(out).all() and min(np.linalg.norm(out,axis=1))>0
                                assert np.linalg.norm(out.mean(0))>0
                                if arm=='P':
                                    assert np.max(abs(out-old[f'{b}_{i}_HR']))<1.e-7
                            saved[f'{b}_{i}_{arm}']=out
    assert set(axes)==set(ARMS)
    saved.update(axes)
    if check:
        with np.load(target,allow_pickle=False) as fixed:
            assert set(fixed.files)==set(saved) and all(np.array_equal(fixed[n],u) for n,u in saved.items())
    else:
        with target.open('xb') as f:
            np.savez_compressed(f,**saved)
    assert fingerprint==inputs()
    put('s104-lock.json',encode(dict(files=fingerprint,predictions=h(target.name),fit=detail)),check)
    print('PASS S104 blind lock',h('s104-lock.json'))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Use assertions')
    with threadpool_limits(1):
        main('--check' in sys.argv)
