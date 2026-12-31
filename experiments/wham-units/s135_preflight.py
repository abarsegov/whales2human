"""One prespecified native and codec preflight before measuring any S135 response."""
from pathlib import Path
import sys,json,hashlib,time
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s135_source import sha,panel,order,SHIFTS,grid
from s95_guard import verify_or_record
from s89_checks import verify_clock,verify_layout,geometry
PRE=ROOT/'s135-preflight.json'
HASH=ROOT/'s135-preflight.sha256'
from s135_common import pins
PIN=json.loads((ROOT/'s131-inputs.json').read_bytes())


def scripts():
    return pins(True)


def digest(x):
    return hashlib.sha256(x.tobytes()).hexdigest()


def previous():
    scripts()
    from s131_preflight import previous as earlier,manifest as sealed
    from s131_source import settings
    before,after,schedules,h=earlier()
    old=sealed()
    assert sha(ROOT/'s131-preflight.json')=='2516fc1cc174941dff3792e6fdaeb7e7566027de76045bc2a0ab7f864ccd2f8a'
    for f,g in old['pairs']+old['engineering']:
        assert f not in before and g not in after
        before.add(f)
        after.add(g)
    for d,r in np.ndindex(25,2):
        s=tuple(settings(d,r)[0]['samples'])
        assert s not in schedules
        schedules.add(s)
    assert (len(before),len(after),len(schedules))==(91354,18742,1510)
    return before,after,schedules,h


def checked(y,d,c,r,stage,raw=None):
    return verify_or_record(verify_layout,y,SHIFTS,ROOT/('s135-layout-'+stage+'.json'),
                            raw=raw,ordinal=d*6+c*2+r)



def manifest():
    x=json.loads(PRE.read_text())
    assert sha(PRE)==HASH.read_text() and x['scripts']==scripts() and x['pins']==PIN
    assert len(x['pairs'])==288 and len(x['layouts'])==144 and x['seconds']<1800
    return x


def main():
    start=time.monotonic()
    assert not PRE.exists() and not HASH.exists() and not (ROOT/'s135-start.json').exists()
    with (ROOT/'s135-preflight-start.txt').open('x') as f:
        f.write(str(time.time()))
    import s4_engine
    from clock_check import adapter
    engine=adapter()
    before,after,schedules,_=previous()
    table=order()
    from s131_source import settings as source
    pairs=[None]*288
    layouts=[]
    worst=0.
    assert geometry() and all(verify_clock(k,grid(k)) for k in SHIFTS)
    for d in range(25):
        waves,meta,err=panel(d)
        worst=max(worst,err)
        for r,m in enumerate(meta):
            original=source(d,r)[0]
            assert np.array(m['delays']).tobytes()==np.array(original['delays']).tobytes()
            assert m['samples']!=original['samples']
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
        for c,r in np.ndindex(3,2):
            a=waves[c,:,r]
            assert verify_layout(a,SHIFTS)==dict(different=0,worst=0.)
            y=np.stack([engine.codec_input(x) for x in a])
            layouts.append(checked(y,d,c,r,'preflight',np.stack([engine.resample(x) for x in a])))
            for j in range(2):
                f,g=digest(a[j]),digest(y[j])
                assert f not in before and g not in after
                before.add(f)
                after.add(g)
                pairs[table[d,c,j,r]]=[f,g]
        assert time.monotonic()-start<1800
        if d%6==5:
            print('Preflight draws',d+1,round(time.monotonic()-start,1),flush=True)
    assert all(pairs) and len(schedules)==1560 and len(before)==91642 and len(after)==19030
    x=dict(scripts=scripts(),pins=PIN,pairs=pairs,layouts=layouts,engineering=eng,
           magnitudeError=worst,seconds=time.monotonic()-start)
    assert x['seconds']<1800
    with PRE.open('x',encoding='utf8',newline='') as f:
        json.dump(x,f,indent=2)
    with HASH.open('x') as f:
        f.write(sha(PRE))
    manifest()
    print('PASS 288 paired inputs, 144 layouts',sha(PRE),'seconds',round(x['seconds'],3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        main()
