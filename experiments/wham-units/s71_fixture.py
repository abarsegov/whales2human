"""S71. Engineering draw 24, signal invariants and synthetic decision checks."""
import sys
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s71_source import render,parameters,variants,edges,frames,grid,origin,ARMS,CASES,SHIFTS,DEN
from s71_collect import measure,pack
from s71_clean_check import verify
from s71_bands import clean_check
from s71_checks import verify_clock,verify_layout,derive_clock
from s71_predict import combine,matrices
from s71_score import off,metrics,gates


def main():
    w,meta,_=render(24)
    assert verify(24,w,meta)<1.e-10
    lo,hi,err=clean_check(24,w)
    assert lo>159 and max(hi,err)<.01
    for k in SHIFTS:
        assert verify_clock(k,grid(k)) and np.array_equal(frames(k),derive_clock(k)[1])
        assert 256<(grid(k)[0]//DEN-origin(k))<(grid(k)[-1]//DEN-origin(k))<159744
    for v in range(2):
        packets=edges(24,v)
        for c in range(4):
            y=variants(w,c,v,packets)
            assert verify_layout(y)==dict(different=0,worst=0.)
            for j,k in enumerate(SHIFTS):
                for t in meta[v][c+1]['samples']:
                    assert grid(k)[0]+1000*DEN<t*DEN<grid(k)[-1]-1000*DEN
                    idx=t-origin(k)
                    assert np.array_equal(y[1,j,idx-512:idx+512],w[c+1,v,t-512:t+512])
    y[1,2,50000]+=.001
    with np.testing.assert_raises(ValueError):
        verify_layout(y)
    y=variants(w,0,0,edges(24,0))
    f=np.random.default_rng(1971)
    rows=[None]*2
    buf=dict(ticks=np.zeros((2,459),np.int64),tracks=np.zeros((2,459)))
    for i,j in enumerate((1,5)):
        k=SHIFTS[j]
        measure(rows,buf,i,y[0,j],f.normal(size=(459,1280)),f.normal(size=(459,32)),
                np.zeros(1280),grid(k),origin(k))
    pack(rows,buf)
    for a in ARMS:
        tracks=[matrices(buf,i)[a] for i in (0,1)]
        ready,g=combine(tracks)
        assert ready
    z=parameters(24,0)[1][1]
    g=np.outer(z,z)/30
    h=np.outer(np.roll(z,6),np.roll(z,6))/30
    for case,flags in [([[g]*4,[g]*4],(1,0,0,0)),([[g,g,h,h]]*2,(0,1,1,1)),
                       ([[g,g,h,h],[h,h,g,g]],(0,1,0,0)),([[g,g,g,h]]*2,(0,1,1,0))]:
        result=metrics(case,off(g))
        for a in result:
            assert tuple(a[k] for k in ('stable','position','beyond','bilateral'))==flags
    assert not metrics([[g]*4,[g,g,g,None]],None)[0]['valid']
    totals={a:{c:dict(stable=20,position=20,beyond=20,bilateral=20,present=0)
                for c in CASES} for a in ARMS}
    assert all(gates(totals).values())
    totals['D']['Flat']['bilateral']=19
    assert not gates(totals)['bilateral_shared'] and gates(totals)['bilateral']
    totals['U']['Noise']['present']=1
    assert not any(gates(totals).values())
    print('PASS S71 engineering 24, native support, exact clocks, independent source, edge and position gates')


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Assertions and no arguments')
    with threadpool_limits(limits=1):
        main()
