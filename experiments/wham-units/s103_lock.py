"""S103 signed projections using S102 training quartets. No simulator target access."""
import sys
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s103_common import ROOT,ARMS,K,anonymous,inputs,encode,put,h,supported


def normalize(v):
    length=np.linalg.norm(v)
    assert length>0 and np.isfinite(length)
    return v/length


def adjust(w,D):
    assert np.allclose(D,D.T,atol=1.e-14,rtol=0)
    peak=float(np.linalg.eigvalsh(D)[-1])
    if peak==0:
        assert not D.any()
        return w.copy(),0.
    assert peak>0
    ridge=peak/4
    v=normalize(np.linalg.solve(D+ridge*np.eye(len(w)),w))
    assert w@v>=np.sqrt(5)/3-1.e-11
    return v,ridge


def train(items,w):
    G=np.zeros((len(w),len(w)))
    assert items
    for X in items:
        M=X.mean(0)
        Z=(X-M)/np.linalg.norm(M)
        q=Z.reshape(-1,len(w))
        G+=q.T@q
    return adjust(w,G/(4*len(items)))


def main(check):
    fingerprint=inputs()
    target=ROOT/'s103-blind.npz'
    if not check:
        put('s103-start.json',encode(fingerprint))
    axes={}
    saved={}
    detail=[]
    with np.load(ROOT/'s102-blind.npz',allow_pickle=False) as old:
        for a in 'HDUT':
            axes[a]=old[a]
            assert axes[a].shape[0]==2 and np.max(abs(np.linalg.norm(axes[a],axis=1)-1))<1e-10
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
                for a in 'HDUT':
                    features={}
                    for fold,group in with_views:
                        if ready[group[0]]:
                            m=np.stack([z[f'{i}_{a}'] for i in group])
                            assert m.shape[1]==counts['wh'][group[0]] and m.shape[2]==axes[a].shape[1]
                            assert m.dtype==np.float64 and np.isfinite(m).all()
                            features[group[0]]=m-m.mean(axis=1,keepdims=True)
                    if b==102 and a in 'HD':
                        fitted=[]
                        for fold in (0,1):
                            w=axes[a][fold]
                            items=[features[g[0]] for g in folds[fold] if ready[g[0]]]
                            v,lam=train(items,w)
                            detail.append(dict(arm=a,train=fold,recordings=len(items),ridge=lam,cosine=float(v@w)))
                            fitted.append(v)
                        axes[a+'R']=np.stack(fitted)
                    for r,group in with_views:
                        i=group[0]
                        for arm in ((a,a+'R') if a in 'HD' else (a,)):
                            out=np.array([])
                            if ready[i]:
                                f=features[i]
                                out=f@axes[arm][1-r]
                                assert np.isfinite(out).all() and min(np.linalg.norm(out,axis=1))>0
                                assert np.linalg.norm(out.mean(0))>0
                                if b==102 and arm==a:
                                    prev=old[f'{i}_{a}']
                                    assert np.max(abs(out/np.linalg.norm(f.mean(0))-prev))<1e-7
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
    put('s103-lock.json',encode(dict(files=fingerprint,predictions=h(target.name),fit=detail)),check)
    print('PASS S103 blind lock',h('s103-lock.json'))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Use assertions')
    with threadpool_limits(1):
        main('--check' in sys.argv)
