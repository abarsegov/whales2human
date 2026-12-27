"""Input-only investigation after the S77 collection veto. No weights, features or scoring."""
from pathlib import Path
import sys,json,math,runpy,hashlib
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s77_source import SHIFTS,CASES,render,edges,place
from s77_checks import verify_layout
from s77_clean_check import verify
codec=runpy.run_path(str(ROOT/'s77-codec.py'))


def raw(x):
    # Equivalent interpolation, exposed before reductions.
    base,h=codec['BASE'],codec['WEIGHTS']
    rows=np.lib.stride_tricks.sliding_window_view(np.pad(x,64),129)
    return np.column_stack([np.einsum('ij,j->i',rows[s::160],v) for s,v in zip(base,h)]).ravel()


def normal(y,stable=False):
    mean=(math.fsum(y)/len(y) if stable else float(y.mean()))
    t=y-mean
    e=t*t
    rms=math.sqrt(math.fsum(e)/len(e) if stable else float(e.mean()))
    t*=.05/rms
    peak=float(np.max(np.abs(t)))
    t*=min(1.,.99/peak)
    return mean,rms,peak,t


def aligned(y,k):
    v=y.reshape(1000,-1)
    i,j=29+k,681+k
    return np.concatenate((v[i:j],v[1:18],v[981:998],v[:1],v[18:i],v[j:981],v[998:])).ravel()


def digest(y):
    return hashlib.sha256(y.tobytes()).hexdigest()


def investigate(adapter):
    d=19
    w,info,_=render(d)
    assert verify(d,w,info)<1.e-10
    checked=0
    for c,case in enumerate(CASES):
        for r in (0,1):
            x=np.stack([place(w,c,r,edges(d,r),k) for k in SHIFTS])
            assert verify_layout(x,SHIFTS)==dict(different=0,worst=0.)
            before=[raw(row) for row in x]
            values=[normal(y) for y in before]
            converted=np.stack([z[-1].astype('f4') for z in values])
            for row,y,t in zip(x,before,converted):
                assert digest(t)==digest(codec['converted'](row))
                if adapter is not None:
                    assert digest(y)==digest(adapter.resample(row))
                    assert digest(t)==digest(adapter.codec_input(row))
            canonical=[aligned(y,k) for k,y in zip(SHIFTS,before)]
            ref=canonical[0]
            assert all(np.array_equal(z,ref) for z in canonical)
            checked+=1
            try:
                verify_layout(converted,SHIFTS,True)
            except AssertionError:
                notes=[]
                nominal=aligned(converted[0],0)
                for n,k in enumerate(SHIFTS):
                    test=aligned(converted[n],k)
                    diff=abs(nominal.astype(float)-test)
                    mask=(diff!=0)&(np.nextafter(nominal,test)!=test)
                    fail=np.flatnonzero(mask|(diff>1.e-7))
                    errors=[]
                    for j in fail[:6]:
                        a,b=nominal[j],test[j]
                        ulps=abs(int(a.view('u4'))-int(b.view('u4'))) if np.signbit(a)==np.signbit(b) else None
                        errors.append(dict(index=int(j),pre=float(ref[j]),reference=float(a),moved=float(b),
                                           steps=ulps,absolute=float(diff[j])))
                    avg,rms,peak,t=values[n]
                    notes.append(dict(k=k,mean=avg,rms=rms,peak=peak,mean_change=avg-values[0][0],
                                      different=int((diff>0).sum()),worst=float(diff.max()),
                                      over_absolute=int((diff>1.e-7).sum()),over_steps=int(mask.sum()),
                                      examples=errors,sha256=digest(converted[n])))
                assert any(row['over_steps'] or row['over_absolute'] for row in notes)
                stable=np.stack([normal(y,True)[-1].astype('f4') for y in before])
                diagnostic=verify_layout(stable,SHIFTS,True)
                assert diagnostic['different']==0
                return dict(scope='Input-only diagnosis. No study decisions.',draw=d,receiver=r,case=case,
                            layouts_to_first_failure=checked,raw_max_delta=0.,positions=notes,
                            diagnostic_fsum=diagnostic)
    raise RuntimeError('Failure was not reproduced')


if __name__=='__main__':
    if not __debug__ or not set(sys.argv[1:]).issubset({'--pinned','--check'}):
        raise ValueError('Assertions required')
    adapter=None
    if '--pinned' in sys.argv:
        from clock_check import adapter as get_adapter
        adapter=get_adapter()
    with threadpool_limits(limits=1):
        d=investigate(adapter)
    path=ROOT/'s77-numerics.json'
    if '--check' in sys.argv:
        assert d==json.loads(path.read_text())
    else:
        with path.open('x') as f:
            json.dump(d,f,indent=2,allow_nan=False)
    print('PASS reproduced conversion veto',d['case'],d['receiver'],d['layouts_to_first_failure'],
          [(n['k'],n['over_absolute'],n['over_steps']) for n in d['positions']])
