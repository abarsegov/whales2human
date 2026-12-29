"""S81. Freeze the complete synthetic input panel before loading WhAM."""
from pathlib import Path
import sys,time,json,hashlib
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s81_source import SHIFTS,CASES,render,place,edges,cycle,code,sha,grid,rng,curves,parameters
from s81_checks import verify_layout,verify_clock
from s81_clean_check import verify
from s81_phase_check import verify_cycle
from s81_bands import clean_check
FILE=ROOT/'s81-preflight.json'
HASH=ROOT/'s81-preflight.sha256'
FAIL=ROOT/'s81-preflight-stop.json'
LIMIT=3600
N=6912


def manifest():
    assert not FAIL.exists() and HASH.read_text().strip()==sha(FILE)
    x=json.loads(FILE.read_text())
    assert len(x['inputs'])==N and len(x['layouts'])==576 and x['seconds']<LIMIT
    assert all(code(ROOT/n)==h for n,h in x['scripts'].items())
    return x


def fp(x):
    return hashlib.sha256(x.tobytes()).hexdigest()


def check_all():
    start=time.monotonic()
    assert not any(p.exists() for p in (FILE,HASH,FAIL,ROOT/'s81-seal.json'))
    assert not any(ROOT.glob('s81-draw-*.npz'))
    from s81_collect import pins,schedules_old
    assert code(ROOT/'clock_check.py')=='68d11d18a86570d69da068ea0da8b276a7b42adc2786cfb08c7f8a96b08d3dbe'
    from clock_check import adapter
    engine=adapter()
    prior,_=pins()
    schedules=schedules_old()
    scripts={p.name:code(p) for p in sorted(ROOT.glob('s81_*.py'))}
    assert all(verify_clock(s,grid(s)) for s in SHIFTS)
    demo=render(24)[0]
    native=[place(demo,c,r,edges(24,r),64) for c,r in [(0,0),(1,0),(4,1)]]
    eng=dict(native=[fp(x) for x in native],codec=[fp(engine.codec_input(x)) for x in native])
    before=set(eng['native'])
    after=set(eng['codec'])
    assert len(before)==len(after)==3 and prior.isdisjoint(before)
    order=rng(24,81).permutation(N).reshape(24,12,3,4,2)
    hashes=[None]*N
    layouts=[]
    clean=[]
    distinct=[]
    location={}
    rotation=wave_error=0.
    try:
        for d in range(24):
            location=dict(draw=d)
            w,info,_=render(d)
            wave_error=max(wave_error,verify(d,w,info))
            diag=clean_check(d,w)
            assert diag[0]>159 and max(diag[1:])<.01
            clean.append(diag.tolist())
            for r in (0,1):
                times,z,*_=parameters(d,r)
                assert tuple(times) not in schedules
                schedules.add(tuple(times))
                distinct.append([len(np.unique(v)) for v in curves(z[2])])
            for c,name in enumerate(CASES):
                for r in (0,1):
                    location=dict(draw=d,case=name,receiver=r)
                    p=edges(d,r)
                    a=np.stack([place(w,c,r,p,k) for k in SHIFTS])
                    assert verify_layout(a,SHIFTS)==dict(different=0,worst=0.)
                    converted=[]
                    for j,x in enumerate(a):
                        triple=cycle(x)
                        rotation=max(rotation,verify_cycle(*triple))
                        for ph,v in enumerate(triple):
                            y=engine.codec_input(v)
                            i=int(order[d,c,ph,j,r])
                            f,h=fp(v),fp(y)
                            assert f not in prior and f not in before and h not in after and hashes[i] is None
                            before.add(f)
                            after.add(h)
                            hashes[i]=dict(input=f,codec=h)
                            if ph==0:
                                converted.append(y)
                    layouts.append(verify_layout(np.stack(converted),SHIFTS,True))
                    assert time.monotonic()-start<LIMIT
            if d==0 or d%4==3:
                print('Preflight draws',d+1,'unique',len(before)-3,'seconds',round(time.monotonic()-start,1),flush=True)
        assert len(before)==len(after)==N+3 and all(hashes)
        assert len(schedules)==792 and len(layouts)==576 and rotation<1.e-10 and wave_error<1.e-10
        assert scripts=={p.name:code(p) for p in sorted(ROOT.glob('s81_*.py'))}
        stamp=dict(inputs=hashes,layouts=layouts,engineering=eng,scripts=scripts,prior=len(prior),
                   clean=clean,distinct=distinct,phase=rotation,reconstruction=wave_error,
                   seconds=time.monotonic()-start)
        assert stamp['seconds']<LIMIT
    except Exception as error:
        with FAIL.open('x') as file:
            json.dump(dict(location=location,reason=type(error).__name__,elapsed=time.monotonic()-start,
                           fingerprints=sorted(before-set(eng['native'])),completed_layouts=len(layouts)),file)
        raise
    with FILE.open('x') as file:
        json.dump(stamp,file,allow_nan=False)
    with HASH.open('x') as file:
        file.write(sha(FILE)+'\n')
    assert manifest()==stamp
    print('PASS preflight 6912 inputs, 576 layouts',sha(FILE),flush=True)


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Assertions and no arguments required')
    with threadpool_limits(limits=1):
        check_all()
