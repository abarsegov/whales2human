"""One prespecified native and codec preflight before measuring any S94 response."""
from pathlib import Path
import sys,json,hashlib,time
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s94_source import sha,panel,order,SHIFTS,grid
from s89_checks import verify_clock,verify_layout,geometry
PRE=ROOT/'s94-preflight.json'
HASH=ROOT/'s94-preflight.sha256'
PIN={
's91-preflight.json':'650663db7d2655f2b40685dbdea687fb5257f0d8684218ac5ccb58a367bdc82d',
's91_preflight.py':'9d0d6e18aae0e87bb9447a62427dae4aa0222a4f4a2fb2a68bcd885db2f1d4a8',
's89_checks.py':'1183889d2d4ca9dd4e4c5ab17b0a8f967ef7ba0ff6852fb91b3d7ae80a8fc9db',
's89_codec.py':'3bba647321b89c5dd6ed5bb9cae5312e68b77761abb3b3fe7e2b97d5e5315116',
's89_lock.py':'ef2a0dbd593ac7caf59ae9d7db1a48e2f776c17c20ac48d718faaa73296b1894',
's89_peaks.py':'59a14e8eec865ee87880be8ffde4b6ff1730e15e09c4867697e3d02441eabca0',
's89_verify.py':'906b9856f6be6bd52d20572b8939f075a579840f9d746c7e6415d231ac644526',
's89_source.py':'d68bb2b409056209c56942ded1a49066e0313328ddfb22b6969eb82e9e8e1729'}


def digest(x):
    return hashlib.sha256(x.tobytes()).hexdigest()


def scripts():
    names=['s94-plan.md']+['s94_'+n+'.py' for n in ['source','preflight','collect','lock','gap','score','examples']]
    return {n:sha(ROOT/n) for n in names}


def previous():
    assert all(sha(ROOT/k)==v for k,v in PIN.items())
    from s91_preflight import previous as earlier, manifest as prior_manifest
    from s91_source import settings
    before,after,schedules,h=earlier()
    old=prior_manifest()
    for f,g in old['pairs']+old['engineering']:
        assert f not in before and g not in after
        before.add(f)
        after.add(g)
    for d in range(25):
        t=tuple(settings(d)['samples'])
        assert t not in schedules
        schedules.add(t)
    assert (len(before),len(after),len(schedules))==(87561,16271,972)
    return before,after,schedules,h


def manifest():
    x=json.loads(PRE.read_text())
    assert sha(PRE)==HASH.read_text() and x['scripts']==scripts() and x['pins']==PIN
    assert len(x['pairs'])==384 and len(x['layouts'])==192 and x['seconds']<1500
    return x


def main():
    start=time.monotonic()
    assert not PRE.exists() and not HASH.exists() and not (ROOT/'s94-start.json').exists()
    with (ROOT/'s94-preflight-start.txt').open('x') as f:
        f.write(str(time.time()))
    import s4_engine
    from clock_check import adapter
    engine=adapter()
    before,after,schedules,_=previous()
    table=order()
    pairs=[None]*384
    layouts=[]
    worst=0.
    copies=0
    assert geometry() and all(verify_clock(k,grid(k)) for k in SHIFTS)
    for d in range(25):
        waves,meta,err=panel(d)
        worst=max(worst,err)
        for m in meta:
            u=tuple(m['samples'])
            assert u not in schedules
            schedules.add(u)
        if d==24:
            eng=[]
            for x in (waves[0,0,0],waves[2,0,0],waves[0,1,1]):
                eng.append([digest(x),digest(engine.codec_input(x))])
            assert all(f not in before and g not in after for f,g in eng)
            assert all(len(set(z))==3 for z in zip(*eng))
            break
        for c,r in np.ndindex(4,2):
            a=waves[c,:,r]
            assert verify_layout(a,SHIFTS)==dict(different=0,worst=0.)
            y=np.stack([engine.codec_input(x) for x in a])
            layouts.append(verify_layout(y,SHIFTS,True))
            for j in range(2):
                f,g=digest(a[j]),digest(y[j])
                if c==1 and not any(meta[r]['bridge']):
                    assert pairs[table[d,0,j,r]]==[f,g]
                    copies+=1
                else:
                    assert f not in before and g not in after
                    before.add(f)
                    after.add(g)
                pairs[table[d,c,j,r]]=[f,g]
        assert time.monotonic()-start<1500
        if d%6==5:
            print('Preflight draws',d+1,round(time.monotonic()-start,1),flush=True)
    assert all(pairs) and len(schedules)==1022 and len(before)==87945-copies and len(after)==16655-copies
    x=dict(scripts=scripts(),pins=PIN,pairs=pairs,layouts=layouts,engineering=eng,
           magnitudeError=worst,seconds=time.monotonic()-start)
    assert x['seconds']<1500
    with PRE.open('x',encoding='utf8',newline='') as f:
        json.dump(x,f,indent=2)
    with HASH.open('x') as f:
        f.write(sha(PRE))
    manifest()
    print('PASS 384 paired inputs, 192 layouts',sha(PRE),'seconds',round(x['seconds'],3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        main()
