"""S74. Excluded engineering draw and artificial matrix decisions."""
import sys
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s74_source import render,parameters,cycle,place,edges,frames,grid,origin,ARMS,CASES,SHIFTS,DEN
from s74_collect import measure,pack
from s74_clean_check import verify
from s74_phase_check import verify_cycle
from s74_bands import clean_check
from s74_checks import verify_clock,verify_layout,derive_clock
from s74_predict import matrices,output,slot,unit,split,pool,projector,MODES,PERIOD
from s74_score import measure as score,direction,scene,permutations,gates
from s74_projection_check import reference


def main():
    w,meta,_=render(24)
    assert verify(24,w,meta)<1.e-10
    lo,hi,err=clean_check(24,w)
    assert lo>159 and max(hi,err)<.01
    for k in SHIFTS:
        assert verify_clock(k,grid(k)) and np.array_equal(frames(k),derive_clock(k)[1])
        assert 256<(grid(k)[0]//DEN-origin(k))<(grid(k)[-1]//DEN-origin(k))<159744
    for r in range(2):
        packets=edges(24,r)
        for c in range(4):
            y=np.stack([place(w,c,r,packets,k) for k in SHIFTS])
            assert verify_layout(y,SHIFTS)==dict(different=0,worst=0.)
            for k,x in zip(SHIFTS,y):
                assert verify_cycle(*cycle(x))<1.e-10
                for t in meta[r][c+1]['samples']:
                    assert grid(k)[0]+1000*DEN<t*DEN<grid(k)[-1]-1000*DEN
                    idx=t-origin(k)
                    assert np.array_equal(x[idx-512:idx+512],w[c+1,r,t-512:t+512])
    f=np.random.default_rng(1974)
    rows=[None]*6
    buf=dict(ticks=np.zeros((6,459),np.int64),tracks=np.zeros((6,459)),
             groups=np.tile(np.arange(6).reshape(1,3,2),(384,1,1)))
    for p,k in enumerate((64,91)):
        for ph,x in enumerate(cycle(place(w,0,0,edges(24,0),k))):
            measure(rows,buf,2*ph+p,x,f.normal(size=(459,1280)),f.normal(size=(459,32)),
                    np.zeros(1280),grid(k),origin(k))
    pack(rows,buf)
    z=output(buf)
    truth=[dict(meta[0][1],shift=64)]*6
    found={q:{a:t for a,(t,g) in matrices(buf,q).items()} for q in range(6)}
    perm=permutations(24)
    for n in (10,30,48):
        t=np.cumsum(f.integers(2500,3500,n))*DEN
        for mode,name in zip(MODES,('raw','clock','sham')):
            p=projector(t,mode)
            np.testing.assert_allclose(p,reference(t,name),atol=1.e-10,rtol=0)
            np.testing.assert_allclose(p,projector(t+341234,mode),atol=1.e-10,rtol=0)
    for j,a in enumerate(ARMS):
        tr=[matrices(buf,i)[a] for i in range(6)]
        for k,mode in enumerate(MODES):
            g=pool(tr,mode)
            pred,cut=slot(z,383,j,k)
            assert (pred is None and g is None) or np.array_equal(g,pred)
            assert np.array_equal(cut,split(g))
        part=score(24,'X',0,j,0,truth,found,z,perm[0])
        row=scene(24,'X',a,[part]*4)
        if a=='U':
            assert row['validR'] and row['hitR']
    q=parameters(24,0)[1][1]
    g=unit(np.outer(q,q))
    t=np.arange(30)*3000*DEN
    assert np.array_equal(split(g),q*q[0])
    assert not len(split(np.eye(30)))
    assert direction(g,q,perm[0]) is None
    assert projector(np.arange(30)*PERIOD,'C') is None
    assert pool([(t,g)]*4+[(t+1121*DEN,g)]*2,'R') is None
    assert pool([(t,g)]*5+[(t[:-1],g[:-1,:-1])],'R') is None
    assert pool([(t,g)]*5+[(t+1120*DEN,g)],'R') is not None
    assert pool([(t[:9],g[:9,:9])]*6,'R') is None
    eig=np.diag([5.,4.,3.,2.,1.]+[0.]*25)
    for q,expected in [(np.eye(30)[0],(1.,1.,1.)),(np.eye(30)[2],(0.,1.,1.)),
                       ((np.eye(30)[1]+np.eye(30)[2])/np.sqrt(2),(0.,.5,1.))]:
        vals,null=direction(eig,q,perm[0])
        np.testing.assert_allclose([vals[k] for k in ('L','A','F')],expected,atol=1.e-10)
        assert null.shape==(199,)
    totals={a:{c:dict(validR=24,availableR=0,hitR=0,clock=20,callC=0,spectral=24,
                     covered=int(c=='X')*20,beyond=20,spread=20) for c in CASES} for a in ARMS}
    cross={a:dict(R=24,C=20,winR=12,winV=12,loseV=1,loseR=1) for a in ARMS}
    assert all(gates(totals,cross).values())
    totals['H']['Flat']['covered']=2
    assert not gates(totals,cross)['covered'] and gates(totals,cross)['blind']
    totals['D']['Flat']['callC']=2
    assert not gates(totals,cross)['blind_shared']
    totals['U']['Noise']['availableR']=1
    assert not any(gates(totals,cross).values())
    print('PASS S74 engineering 24, clocks, signed cycle, 8064 slots, spectral and blind decisions')


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Assertions and no arguments')
    with threadpool_limits(limits=1):
        main()
