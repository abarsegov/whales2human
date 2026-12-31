"""One prespecified native and codec preflight before measuring any S137 response."""
from pathlib import Path
import sys,json,hashlib,time
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s137_source import sha,panel,order,SHIFTS,grid
from s95_guard import verify_or_record
from s89_checks import verify_clock,verify_layout,geometry
PRE=ROOT/'s137-preflight.json'
HASH=ROOT/'s137-preflight.sha256'
from s137_common import pins
PIN=json.loads((ROOT/'s131-inputs.json').read_bytes())


def scripts():
    return pins(True)


def digest(x):
    return hashlib.sha256(x.tobytes()).hexdigest()


def previous():
    scripts()
    from s135_preflight import previous as earlier,manifest as sealed
    from s135_source import settings
    before,after,schedules,h=earlier()
    old=sealed()
    assert sha(ROOT/'s135-preflight.json')=='81bb0f940126397038f70c1f70ff0a635d9ffdf5b95f93653a1746abb56e953a'
    for f,g in old['pairs']+old['engineering']:
        assert f not in before and g not in after
        before.add(f)
        after.add(g)
    for d,r in np.ndindex(25,2):
        s=tuple(settings(d,r)[0]['samples'])
        assert s not in schedules
        schedules.add(s)
    assert (len(before),len(after),len(schedules))==(91645,19033,1560)
    return before,after,schedules,h


def checked(y,d,c,r,stage,raw=None):
    return verify_or_record(verify_layout,y,SHIFTS,ROOT/('s137-layout-'+stage+'.json'),
                            raw=raw,ordinal=d*4+c*2+r)



def manifest():
    x=json.loads(PRE.read_text())
    assert sha(PRE)==HASH.read_text() and x['scripts']==scripts() and x['pins']==PIN
    assert len(x['pairs'])==288 and len(x['layouts'])==144 and x['seconds']<1800
    return x


def main():
    start=time.monotonic()
    assert not PRE.exists() and not HASH.exists() and not (ROOT/'s137-start.json').exists()
    with (ROOT/'s137-preflight-start.txt').open('x') as f:
        f.write(str(time.time()))
    import s4_engine
    from clock_check import adapter
    engine=adapter()
    before,after,schedules,_=previous()
    table=order()
    from s135_source import panel as baseline,order as oldorder
    from s135_preflight import manifest as oldmanifest
    from s137_source import position,origin
    from s137_common import support
    old=oldmanifest()
    ids=oldorder()
    pairs=[None]*288
    layouts=[]
    worst=0.
    assert geometry() and all(verify_clock(k,grid(k)) for k in SHIFTS)
    for d in range(37):
        waves,meta,err=panel(d)
        actual=12+d//3
        ref,prior,_=baseline(actual)
        t=position(d)
        worst=max(worst,err)
        for r,m in enumerate(meta):
            expected=np.asarray(prior[r]['delays'])
            expected[:,t]=np.asarray(prior[1-r]['delays'])[:,t]
            assert np.array_equal(expected,m['delays'])
            assert m['samples']==prior[r]['samples'] and tuple(m['samples']) in schedules
            for c,j in np.ndindex(2,2):
                x=ref[c,j,r]
                support(x,waves[c,j,r],m['samples'][t]-origin(SHIFTS[j]))
                if d<36:
                    assert digest(x)==old['pairs'][ids[actual,c,j,r]][0]
                else:
                    if (c,j,r) in ((0,0,0),(0,1,1)):
                        assert digest(x)==old['engineering'][0 if j==0 else 2][0]
        if d==36:
            eng=[]
            for x in (waves[0,0,0],waves[1,0,0],waves[0,1,1]):
                eng.append([digest(x),digest(engine.codec_input(x))])
            assert all(f not in before and g not in after for f,g in eng)
            assert all(len(set(z))==3 for z in zip(*eng))
            break
        for c,r in np.ndindex(2,2):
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
    assert all(pairs) and len(schedules)==1560 and len(before)==91933 and len(after)==19321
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
