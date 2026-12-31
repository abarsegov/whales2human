"""One prespecified native and codec preflight before measuring any S91 response."""
from pathlib import Path
import sys,json,hashlib,time
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s91_source import sha,panel,order,SHIFTS,grid
from s91_checks import verify_clock,verify_layout,geometry
PRE=ROOT/'s91-preflight.json'
HASH=ROOT/'s91-preflight.sha256'
PIN={
's90-stop.json':'deb997d871c2a18df3fbb5531a10625c71c994498bc8cd7b782f829322056c96',
's90-preflight.json':'af3d4ea9377b466225e1e70bf85d0ceaf2697773fc6c8a173e61ebcb01f4469a',
's90-start.json':'75b66d8ede1ddef3f65c25b1f4f013cc6312936d628e7e43e94f0d94d1248edd',
's89-preflight.json':'1413eb75a19cac1750a9a873e46c681bf5403036ae11651ec41ff8a29c786269',
's89-seal.json':'011d6a9bf674d445f92c9c18873664ca94f27b74b665a68c83bc8d121d18a032',
's89-ledger.json':'47e5b862490105ec328d28f3bd5ba1eeb16e679b8274f554ad4d71af33d0919b',
's88-preflight.json':'2c8e5fcf32625fd6686ee42bbc29029e15ebeba0ae718332a8f7e36d812ada18',
's88-seal.json':'a04954072c3c28aa0d5028218f92830cc5116b410a704eb084b65a79fc1aed57',
's88-ledger.json':'5cdf8e53cb75c00c701c27abfa7f365c26d3fa55d32ba2bf4981a524443a0fb3',
's86-preflight.json':'f942d30069ad3e348b8daaac5d2a76129604e39fcb9bf973bdfdf4c8b28d78c1',
's86-seal.json':'ff10539e886d79eddd6afcd8a88104a73b2939112f666e943e6c207391e42848',
's87-lock.json':'8907fdb3c60488aab5710c6d7f8b2dd80a6988704550b157f366095de8c111d8',
's61_audit.py':'5c979a4fa272bb73176ee26ed66d4be584667a511d4c8b241a2a8eb0ebe50b16',
's59_source.py':'dccb3bfafc10e0ba274e14d71f7258a2d82c3e1fe33ca09815dc4112d90d0c95',
's80_source.py':'51ef75e806556eea926d500ff01d1562ee13e3fe3bcaf7c8501e556f8784e5da',
's80-seal.json':'0b42c1cc0013f293e77c2fcd39fcba44cf0acc649c843267ff79e741ddf226e3',
's81-preflight.json':'45160309a53f663be1003722ed6e3bac06c4c8888d29bfd101b1d246320280fc',
's85-grid.json':'d5c2eb7f969afda5cbbe1d07bf5a97da3893ebcbadbf9ae8464b98d910c46b05',
's61_features.py':'6d9187109b7d5eaa34b0a72b6fab6dd86d6b23f8101af6a1a8a321daddd26516',
's80_bands.py':'31e559ee0337f844d30785bfc278a3ba597331768447ef09a0d62a87af005115',
's80_checks.py':'12044a8b71099e8f44126f316d1c377f5f71d0d8e40bb16e39fab69ae3aa43bc',
's52_collect.py':'f593e16981d1cd0c7b563ce125c18260fe57274d43f6eeb08faca980950fd757',
's80_collect.py':'747e45957c958032003aaba978782d5a3d7e39e13483045fb218171ce0600d70',
's59_broadband.py':'307eab059c5f1bd81f238f6b0100ba30c3e63f049c55da9de9321abe0f1d9e1e',
's4_engine.py':'6d6a30befa22c766bb17c5b237e184f9ba25bcfeddbdde0682a900c677df0ade'}


def digest(x):
    return hashlib.sha256(x.tobytes()).hexdigest()


def scripts():
    names=['s91-plan.md']+['s91_'+n+'.py' for n in ['source','checks','preflight','collect','lock','score','verify','codec','peaks','examples']]
    return {n:sha(ROOT/n) for n in names}


def previous():
    assert all(sha(ROOT/k)==v for k,v in PIN.items())
    from s80_collect import pins,schedules_old
    from s80_source import parameters
    prior,h=pins()
    schedules=schedules_old()
    codecs=set()
    for name in ('s80-seal.json','s81-preflight.json'):
        old=json.loads((ROOT/name).read_text())
        for pair in old['inputs']:
            assert pair['input'] not in prior and pair['codec'] not in codecs
            prior.add(pair['input'])
            codecs.add(pair['codec'])
    for d,r in np.ndindex(24,2):
        schedules.add(tuple(parameters(d,r)[0]))
        g=np.random.default_rng([26122981,d,100*r])
        t=int(g.integers(35000,36501))+np.r_[0,np.cumsum(g.integers(2850,3251,29))]
        schedules.add(tuple(t))
    assert len(schedules)==792 and len(prior)==85114 and len(codecs)==13824
    old=json.loads((ROOT/'s86-preflight.json').read_text())
    for f,g in old['pairs']+old['engineering']:
        assert f not in prior and g not in codecs
        prior.add(f)
        codecs.add(g)
    for d,r in np.ndindex(25,2):
        g=np.random.default_rng([26122986,d,3+100*r])
        t=int(g.integers(35000,36501))+np.r_[0,np.cumsum(g.integers(2850,3251,29))]
        schedules.add(tuple(t))
    assert len(schedules)==842 and len(prior)==85501 and len(codecs)==14211
    old=json.loads((ROOT/'s88-preflight.json').read_text())
    for f,g in old['pairs']+old['engineering']:
        assert f not in prior and g not in codecs
        prior.add(f)
        codecs.add(g)
    for d,r in np.ndindex(25,2):
        g=np.random.default_rng([26122988,d,3+100*r])
        t=int(g.integers(35000,36501))+np.r_[0,np.cumsum(g.integers(2850,3251,29))]
        schedules.add(tuple(t))
    assert len(schedules)==892 and len(prior)==85888 and len(codecs)==14598
    old=json.loads((ROOT/'s89-preflight.json').read_text())
    for f,g in old['pairs']+old['engineering']:
        assert f not in prior and g not in codecs
        prior.add(f)
        codecs.add(g)
    for d,r in np.ndindex(25,2):
        g=np.random.default_rng([26123089,d,3+100*r])
        t=int(g.integers(35000,36501))+np.r_[0,np.cumsum(g.integers(2850,3251,29))]
        schedules.add(tuple(t))
    assert len(schedules)==942 and len(prior)==86659 and len(codecs)==15369
    source=original()
    assert all(sha(ROOT/n)==v for n,v in {**source['scripts'],**source['pins']}.items())
    existing=set(order()[:20].ravel())
    assert len(existing)==640
    for j,(f,g) in enumerate(source['pairs']+source['engineering']):
        if j not in existing:
            assert f not in prior and g not in codecs
            prior.add(f)
            codecs.add(g)
    for d in range(20,25):
        g=np.random.default_rng([26123090,d,2])
        t=int(g.integers(35000,36501))+np.r_[0,np.cumsum(g.integers(2850,3251,29))]
        schedules.add(tuple(t))
    assert len(schedules)==947 and len(prior)==86790 and len(codecs)==15500
    return prior,codecs,schedules,h


def original():
    for name in ('s90-stop.json','s90-preflight.json','s90-start.json'):
        assert sha(ROOT/name)==PIN[name]
    assert json.loads((ROOT/'s90-start.json').read_text())['preflight']==PIN['s90-preflight.json']
    return json.loads((ROOT/'s90-preflight.json').read_text())


def inventory():
    obj=json.loads((ROOT/'s90-stop.json').read_text())
    assert obj['preflight']==PIN['s90-preflight.json']
    assert obj['collectionStarted']==PIN['s90-start.json']
    assert obj['lastLoggedDrawCount']==len(obj['files'])==20 and not obj['seal'] and not obj['scoreRun']
    return {f['path']:f for f in obj['files']}


def prefix_checks(table,source,h):
    # Only structural and numerical consistency checks. No role, time or choice labels.
    from s91_verify import check_native
    from s91_peaks import peaks
    inv=inventory()
    assert set(inv)=={p.name for p in ROOT.glob('s90-chunk-*.npz')}
    for d in range(20):
        path=ROOT/f's90-chunk-{d:02d}.npz'
        entry=inv[path.name]
        assert path.stat().st_size==entry['size'] and sha(path)==entry['sha256']
        with np.load(path,allow_pickle=False) as z:
            assert len(z.files)==169 and np.array_equal(z['projection'],h)
            for c,k,r in np.ndindex(4,2,4):
                i=table[d,c,k,r]
                track,wh,ac=[z[f'{i}_{name}'] for name in ('track','wh','ac')]
                assert track.shape==(459,) and np.isfinite(track).all()
                assert np.array_equal(sorted(peaks(track,grid(SHIFTS[k]))),wh)
                assert all(a.dtype==np.int64 and np.all(np.diff(a)>0) for a in (wh,ac))
                if c<3:
                    x,H,D=[z[f'{i}_{name}'] for name in ('x','h','d')]
                    assert digest(x)==source['pairs'][i][0]
                    assert np.array_equal(ac,check_native(x,SHIFTS[k]))
                    assert H.shape==(459,1280) and D.shape==(459,32)
                    assert H.dtype==D.dtype==np.float32
                    assert all(np.isfinite(a).all() for a in [x,H,D])
                    assert np.max(abs(H.astype(float)@h-track))<1.e-8
    print('Prefix integrity passed for 20 checkpoints',flush=True)


def manifest():
    x=json.loads(PRE.read_text())
    assert sha(PRE)==HASH.read_text() and x['scripts']==scripts() and x['pins']==PIN
    assert len(x['pairs'])==768 and len(x['layouts'])==384 and x['seconds']<1500
    source=original()
    table=order()
    assert all(x['pairs'][i]==source['pairs'][i] for i in table[:20].ravel())
    assert x['layouts'][:320]==source['layouts'][:320]
    assert len(set(v[0] for v in x['pairs']))==len(set(v[1] for v in x['pairs']))==768
    for j in range(2):
        old={e[j] for e in source['pairs']+source['engineering']}
        assert not old.intersection([x['pairs'][i][j] for i in table[20:].ravel()]+[e[j] for e in x['engineering']])
    return x


def main():
    start=time.monotonic()
    assert not PRE.exists() and not HASH.exists() and not (ROOT/'s91-start.json').exists()
    with (ROOT/'s91-preflight-start.txt').open('x') as f:
        f.write(str(time.time()))
    import s4_engine
    from clock_check import adapter
    engine=adapter()
    before,after,schedules,h=previous()
    table=order()
    prefix_checks(table,original(),h)
    pairs=[None]*768
    layouts=[]
    worst=0.
    assert geometry() and all(verify_clock(k,grid(k)) for k in SHIFTS)
    for d in range(25):
        waves,meta,err=panel(d)
        worst=max(worst,err)
        u=tuple(meta['samples'])
        assert u not in schedules
        schedules.add(u)
        if d==24:
            eng=[]
            for x in (waves[0,0,0],waves[1,0,0],waves[0,1,1]):
                eng.append([digest(x),digest(engine.codec_input(x))])
            assert all(f not in before and g not in after for f,g in eng)
            assert all(len(set(z))==3 for z in zip(*eng))
            break
        for c,r in np.ndindex(4,4):
            a=waves[c,:,r]
            assert verify_layout(a,SHIFTS)==dict(different=0,worst=0.)
            y=np.stack([engine.codec_input(x) for x in a])
            layouts.append(verify_layout(y,SHIFTS,True))
            for j in range(2):
                f,g=digest(a[j]),digest(y[j])
                assert f not in before and g not in after
                before.add(f)
                after.add(g)
                pairs[table[d,c,j,r]]=[f,g]
        assert time.monotonic()-start<1500
        if d%6==5:
            print('Preflight draws',d+1,round(time.monotonic()-start,1),flush=True)
    assert all(pairs) and len(schedules)==972 and len(before)==87558 and len(after)==16268
    x=dict(scripts=scripts(),pins=PIN,pairs=pairs,layouts=layouts,engineering=eng,
           magnitudeError=worst,seconds=time.monotonic()-start)
    assert x['seconds']<1500
    with PRE.open('x',encoding='utf8',newline='') as f:
        json.dump(x,f,indent=2)
    with HASH.open('x') as f:
        f.write(sha(PRE))
    manifest()
    print('PASS 768 inputs, 384 layouts',sha(PRE),'seconds',round(x['seconds'],3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        main()

