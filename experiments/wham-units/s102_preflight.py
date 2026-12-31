"""One prespecified native and codec preflight before measuring any S102 response."""
from pathlib import Path
import sys,json,hashlib,time
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s102_source import sha,panel,order,SHIFTS,grid
from s102_guard import verify_or_record
from s102_checks import verify_clock,verify_layout,geometry
PRE=ROOT/'s102-preflight.json'
HASH=ROOT/'s102-preflight.sha256'
PIN={
's100-stop.json':'306a5616fc86c81797fd0b9550b9a3ce4236737d0d18bdecb2da6c635579a34e',
's99-ledger.json':'013cc34c95140f16c8f21ca0d7babe10476faa5e4602033145ba8ed441caec1d',
's101-ledger.json':'c3d5b0dc03468a48553b924b79db1252423b86e6d805193c7b8e45bb3ddf546f',
's99_preflight.py':'3a16e98eb9dda649326f4f77633c29aa9be1eb97a7268fd6f79640b94f0a308a',
's99_source.py':'1cd4ca30e831de6cdcfeb9c2a48b011a63d0d4bfe392ce0d8f200d32350a5e57',
's99-preflight.json':'96870c678f0f30425282fb05f38ae6127a6782ce7f673a439f216218ceed0d7c',
's97_preflight.py':'707af0d237b3a21f57d57982b0f043201c0a5b5e21afea57d582d74e0be97499',
's97_source.py':'9eb586ee69697cd4ded31559565902bb41c517688303d3a00d4990475976bea2',
's97-native.json':'e4c57f596b3c1df0fc43aa02ea1c5daab18eef277ee53cad62b0c9bd8be3b3f0',
's97-preflight.json':'5e2592ea77b723a5169f81f42845aaa40292a136deda8ba42b8b011fa01fcabf',
's96_preflight.py':'5c78368a95245581eb9ad828ff57a024ba8257ebce38bf2b04f2642de8be5f9e',
's96_source.py':'b7edc81bb0fd4282bb5b1a55410d369263df8bea5eb95f50c2c9192f7b82df14',
's96-preflight.json':'8997119d1ae43ec867321d8ff9d456004d299e29434a7b6fd6b815f3469ee6de',
's95_guard.py':'2b87f385b106e511aa72ec81020478a80559f1443babfa83d862f26ed37cd0f9',
's95-details.json':'eda1a9dbeec32b7cf3670f5e7fb49f65c4c3d7e3425f2e9098713765aa4591b9',
's94-stop.json':'88c112b8b830cd71e8fd5008b90b2a12aca18f633b2860f88973df9555f80f93',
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
    from s102_common import CODE,ident
    return ident(CODE)


def previous():
    assert all(sha(ROOT/k)==v for k,v in PIN.items())
    from s99_preflight import previous as earlier,manifest as sealed
    from s99_source import settings
    before,after,schedules,h=earlier()
    old=sealed()
    for f,g in old['pairs']+old['engineering']:
        assert f not in before and g not in after
        before.add(f)
        after.add(g)
    for d,r in np.ndindex(25,2):
        s=tuple(settings(d,r)[0]['samples'])
        assert s not in schedules
        schedules.add(s)
    assert (len(before),len(after),len(schedules))==(90100,17488,1410)
    return before,after,schedules,h


def checked(y,d,c,r,stage,raw=None):
    return verify_or_record(verify_layout,y,SHIFTS,ROOT/('s102-layout-'+stage+'.json'),
                            raw=raw,ordinal=d*10+c*2+r)



def manifest():
    x=json.loads(PRE.read_text())
    assert sha(PRE)==HASH.read_text() and x['scripts']==scripts() and x['pins']==PIN
    assert x['prefix']==sha(ROOT/'s102-prefix.jsonl')
    assert len(x['pairs'])==960 and len(x['layouts'])==240 and x['seconds']<1800
    return x


def main():
    start=time.monotonic()
    assert not (ROOT/'s102-prefix.jsonl').exists() and not PRE.exists() and not HASH.exists() and not (ROOT/'s102-start.json').exists()
    with (ROOT/'s102-preflight-start.txt').open('x') as f:
        f.write(str(time.time()))
    import s4_engine
    from clock_check import adapter
    engine=adapter()
    before,after,schedules,_=previous()
    table=order()
    pairs=[None]*960
    layouts=[]
    worst=0.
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
        for c,r in np.ndindex(5,2):
            a=waves[c,:,r]
            assert verify_layout(a,SHIFTS)==dict(different=0,worst=0.)
            y=np.stack([engine.codec_input(x) for x in a])
            for j in range(4):
                f,g=digest(a[j]),digest(y[j])
                assert f not in before and g not in after
                before.add(f)
                after.add(g)
                pairs[table[d,c,j,r]]=[f,g]
            with (ROOT/'s102-prefix.jsonl').open('a',encoding='utf8',newline='') as log:
                log.write(json.dumps([d,c,r,meta[r]['samples'],[pairs[i] for i in table[d,c,:,r]]])+'\n')
            layouts.append(checked(y,d,c,r,'preflight',np.stack([engine.resample(x) for x in a])))
        assert time.monotonic()-start<1800
        if d%6==5:
            print('Preflight draws',d+1,round(time.monotonic()-start,1),flush=True)
    assert all(pairs) and len(schedules)==1460 and len(before)==91060 and len(after)==18448
    x=dict(prefix=sha(ROOT/'s102-prefix.jsonl'),scripts=scripts(),pins=PIN,pairs=pairs,layouts=layouts,engineering=eng,
           magnitudeError=worst,seconds=time.monotonic()-start)
    assert x['seconds']<1800
    with PRE.open('x',encoding='utf8',newline='') as f:
        json.dump(x,f,indent=2)
    with HASH.open('x') as f:
        f.write(sha(PRE))
    manifest()
    print('PASS 960 paired inputs, 240 layouts',sha(PRE),'seconds',round(x['seconds'],3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        main()
