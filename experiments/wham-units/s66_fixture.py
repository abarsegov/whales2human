"""Engineering-only S66 checks before study collection."""
from pathlib import Path
import sys
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s66_source import render,crop,parameters,grid,SHIFTS,INDEX,ARMS,DEN,MODES,CASES
from s66_predict import infer,matrices,combine,edge,reject
from s66_edge_check import check_edge
from s66_score import grade,scene,diagnostic,targets
from s66_pair_check import verify
from s66_clocks import verify_clock,verify_crops
from s66_collect import measure,pack
from s65_cross import verify_axis,reference


def main():
    wave,info,_=render(24)
    t,z,_,_,_,perm=parameters(24)
    assert verify(24,wave,info,perm.tolist())<1e-11
    for s in SHIFTS:
        assert verify_clock(s,grid(s))
    for c,r in np.ndindex(9,2):
        assert verify_crops([crop(wave,c,r,s) for s in SHIFTS])==6
    for s in (0,34):
        assert np.all(grid(s)-grid(s+7105)==12261000)
    # Test synthetic event detection in anonymous pairs on the two clocks.
    bank={'ticks':np.zeros((2,459),np.int64),'tracks':np.zeros((2,459))}
    rows=[None]*2
    for r,s in enumerate(SHIFTS[::2]):
        f=np.random.default_rng(650+r)
        h=f.normal(size=(459,1280))
        d=f.normal(size=(459,32))
        measure(rows,bank,r,crop(wave,0,0,s),h,d,np.zeros(1280),grid(s),16000-s)
    pack(rows,bank)
    views=[matrices(bank,j) for j in range(2)]
    for a in ARMS:
        for m in MODES:
            result=infer([0,1],a,m,views)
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
    assert not reject(1,np.nextafter(.10,0.)) and reject(1,.1) and not reject(0,1.)
    rng=np.random.default_rng(660)
    for b in [z[0],z[1],np.tile([-1,1],15),[-1]*15+[1]*15,
              [-1,-1,1,1,-1,-1,-1,1,1,1],[-1,-1,-1,1,1,1,-1,-1,1,1]]:
        x=rng.normal(size=(len(b),5))
        gram=x@x.T
        valid,value=edge(gram,b)
        ok,ref=check_edge(gram,b)
        assert valid==ok and abs(ref-value)<1e-10
    sparse=[-1,1,-1,1,-1,-1,-1,1,1,1]
    assert not edge(np.eye(10),sparse)[0] and not check_edge(np.eye(10),sparse)[0]
    for a in ARMS:
        for mode in MODES:
            raw={}
            for c,r,b in np.ndindex(9,2,2):
                i=INDEX[c]
                k=CASES[c]
                q=dict(row=0,case=k,receiver=r,shift=SHIFTS[b],draw=24,**info[i])
                v=z[i] if k!='Noise' else np.empty(0)
                tracks=[(np.array(q['samples'],np.int64)*DEN,np.outer(v,v))]*2
                p=infer([0,1],a,mode,[{a:w} for w in tracks])
                raw[k,r,q['shift']],_=grade(q,p,[tracks[j] for j in p['rows']])
            g=scene(24,a,mode,raw)
            assert g['raw_recovery'] and g['quiet'] and not g['incompatible']
    for j in (0,1):
        u,v=z[2+2*j:4+2*j]
        q,w=targets(24,j,u,v)
        members=[(i,1,np.outer(y,y)) for i,y in enumerate((u,v))]
        row,b=diagnostic(24,j,u,q,w,'Z','Exact',members)
        assert row['success'] and len(b)==199
        assert not diagnostic(24,j,u,w,q,'Z','Exact',members)[0]['success']
        members[1]=(1,0,None)
        assert not diagnostic(24,j,u,q,w,'Z','Exact',members)[0]['complete']
    print('PASS S66 engineering pair, scale, incompatible tracks, edge checks, known assignments')


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        main()
