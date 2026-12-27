"""Engineering-only S65 checks before study collection."""
from pathlib import Path
import sys
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s65_source import render,crop,parameters,grid,SHIFTS,INDEX,ARMS,DEN,MODES,CASES
from s65_predict import infer,matrices,combine
from s65_score import grade,scene,compare,summarize
from s65_pair_check import verify
from s65_clocks import verify_clock,verify_crops
from s65_collect import measure,pack
from s65_cross import verify_axis,reference


def main():
    wave,info,_=render(24)
    t,z,_,_,_,perm=parameters(24)
    assert verify(24,wave,info,perm.tolist())<1e-11
    for s in SHIFTS:
        assert verify_clock(s,grid(s))
    for c,r in np.ndindex(6,2):
        assert verify_crops([crop(wave,c,r,s) for s in SHIFTS])==15
    for s in (0,34):
        assert np.all(grid(s)-grid(s+6966)==1200) and np.all(grid(s)-grid(s+7105)==12261000)
    # Test synthetic event detection in anonymous triples on the three clocks.
    bank={'ticks':np.zeros((3,459),np.int64),'tracks':np.zeros((3,459))}
    rows=[None]*3
    for r,s in enumerate(SHIFTS[::2]):
        f=np.random.default_rng(650+r)
        h=f.normal(size=(459,1280))
        d=f.normal(size=(459,32))
        measure(rows,bank,r,crop(wave,0,0,s),h,d,np.zeros(1280),grid(s),16000-s)
    pack(rows,bank)
    views=[matrices(bank,j) for j in range(3)]
    for a in ARMS:
        for m in MODES:
            result=infer([0,1,2],a,m,views)
            grams=[views[i][a][1] for i in result['rows']]
            assert result['ready'] and verify_axis(grams,result['axis'])
            assert len(result['axis'])==(30 if a in ('J','K','B') else 0)
    # Changing sign does not cancel Gram information. Check the alignment boundary.
    u=np.outer(z[0],z[0])
    for delta,ready in [(0,1),(1120,1),(1121,0)]:
        first=(t*DEN,u)
        second=((t+delta)*DEN,9*u)
        match,g=combine([first,second])
        assert match==ready
        if ready:
            assert np.max(abs(g-reference([u,9*u])))<1e-12
        else:
            assert g is None
    assert combine([first,(t[:-1]*DEN,u[:-1,:-1])])==(0,None)
    assert combine([(np.array([]),np.zeros((0,0)))])==(1,None)
    assert combine([first,(t*DEN,np.ones_like(u))])==(1,None)
    all_scenes=[]
    tests=[]
    for a in ARMS:
        group={}
        for mode in MODES:
            raw={}
            geom={}
            for c,r,b in np.ndindex(6,2,2):
                i=INDEX[c]
                k=CASES[c]
                q=dict(row=0,case=k,receiver=r,shift=SHIFTS[b],draw=24,**info[i])
                v=z[i] if k!='Noise' else np.empty(0)
                tracks=[(np.array(q['samples'],np.int64)*DEN,np.outer(v,v))]*3
                p=infer([0,1,2],a,mode,[{a:w} for w in tracks])
                raw[k,r,q['shift']],geom[k,r,q['shift']]=grade(q,p,[tracks[j] for j in p['rows']])
            g=scene(24,a,mode,raw,geom)
            assert g['recovery'] and g['quiet'] and not g['changes'] and g['drift']==0
            group[mode]=g
            all_scenes.extend([dict(g,draw=d) for d in range(24)])
        v=compare(group)
        assert not v['geom'] and not v['fewer'] and v['stable']
        tests.extend([dict(v,draw=d) for d in range(24)])
    assert not summarize(all_scenes,tests)['passed']
    synth=dict(One=dict(g,mode='One',drift=.125,changes=1),
               Near=dict(g,mode='Near',drift=.125,changes=2),
               Half=dict(g,mode='Half',drift=.09375,changes=0))
    assert compare(synth)['geom'] and compare(synth)['fewer']
    synth['Half']['drift']=np.nextafter(.09375,1.)
    assert not compare(synth)['geom']
    print('PASS S65 draw 24, phase clocks, overlaps, anonymous triples, scale, missing peaks and thresholds')


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        main()
