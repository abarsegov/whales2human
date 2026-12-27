"""S72. Engineering draw 24 only and artificial gate checks."""
import sys
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s72_source import render,parameters,place,edges,frames,grid,origin,ARMS,CASES,SHIFTS,DEN,TAPS,rng,steps,SETS
from s72_collect import measure as extract,pack
from s72_clean_check import verify
from s72_phase_check import verify_rotation
from s72_bands import clean_check
from s72_checks import verify_clock,verify_layout,derive_clock
from s72_predict import combine,matrices
from s72_score import measure,frame_counts,gates


def rotations(d,waves):
    err=0.
    for v in range(2):
        t,z,norm,sigma,phase,identity=parameters(d,v)
        ix=t[:,None]+np.arange(-512,512)
        noise=np.convolve(rng(d,100*v+8).normal(0,sigma*(1+.1*v),176000),TAPS,'same')
        orig=(waves[0][:4,v]-noise)[:,ix]
        keep=np.ones(176000,bool)
        keep[ix]=False
        for shift in (-3,3):
            rotated=(waves[shift][:4,v]-noise)[:,ix]
            err=max(err,verify_rotation(orig,rotated,shift))
            assert np.array_equal(waves[shift][:4,v,keep],waves[0][:4,v,keep])
    return err


def main():
    w,meta,_=render(24)
    assert verify(24,w,meta)<1.e-10
    waves={0:w,-3:render(24,-3)[0],3:render(24,3)[0]}
    assert rotations(24,waves)<1.e-10
    lo,hi,err=clean_check(24,w)
    assert lo>159 and max(hi,err)<.01
    for k in SHIFTS:
        assert verify_clock(k,grid(k)) and np.array_equal(frames(k),derive_clock(k)[1])
        assert 256<(grid(k)[0]//DEN-origin(k))<(grid(k)[-1]//DEN-origin(k))<159744
        assert np.isin(np.arange(32,384)+steps(k),frames(k)).all()
    for v in range(2):
        packets=edges(24,v)
        for c in range(4):
            for shift in ((0,-3,3) if c!=3 else (0,)):
                ks=[a+p for a,r in SETS if r==shift for p in (0,27)]
                y=np.stack([place(waves[shift],c,v,packets,k) for k in ks])
                assert verify_layout(y,ks)==dict(different=0,worst=0.)
                for j,k in enumerate(ks):
                    for t in meta[v][c+1]['samples']:
                        assert grid(k)[0]+1000*DEN<t*DEN<grid(k)[-1]-1000*DEN
                        idx=t-origin(k)
                        assert np.array_equal(y[j,idx-512:idx+512],waves[shift][c+1,v,t-512:t+512])
    f=np.random.default_rng(1972)
    rows=[None]*2
    buf=dict(ticks=np.zeros((2,459),np.int64),tracks=np.zeros((2,459)))
    for i,k in enumerate((256,283)):
        x=place(w,0,0,edges(24,0),k)
        extract(rows,buf,i,x,f.normal(size=(459,1280)),f.normal(size=(459,32)),
                np.zeros(1280),grid(k),origin(k))
    pack(rows,buf)
    for a in ARMS:
        ready,g=combine([matrices(buf,i)[a] for i in (0,1)])
        assert ready
    z=parameters(24,0)[1][1]
    g=np.outer(z,z)/30
    h=np.outer(np.roll(z,6),np.roll(z,6))/30
    test=measure([g,g,h,h,g,g,h,h],'X')
    assert test['restored'] and test['compensated'] and test['exact']
    assert not measure([g,g,h,h,g,h,h,h],'X')['compensated']
    assert not measure([g,g,h,h,g,g,h,g],'X')['compensated']
    test=measure([g,g,h,h,g,None,h,g],'X')
    assert test['exact'] and not test['allvalid']
    assert measure([g]*8,'X')['stable'] and measure([g]*4+[h]*4,'Flat')['stable']
    assert not measure([None]*4,'Noise')['valid']
    y=f.normal(size=(352,32)).astype(np.float32)
    bad=y.copy()
    bad[:16,1]+=1.
    assert frame_counts([y,y,bad,y])['Pm']==336/352
    totals={a:{c:dict(stable=20,present=0,exact=20,compensated=20,restored=20)
                for c in CASES} for a in ARMS}
    emb={c:dict(pass_count=20) for c in CASES}
    assert all(gates(totals,emb).values())
    totals['D']['Flat']['compensated']=19
    assert not gates(totals,emb)['compensated_shared'] and gates(totals,emb)['compensated']
    totals['U']['Noise']['present']=1
    assert not gates(totals,emb)['exact'] and gates(totals,emb)['embeddings']
    print('PASS S72 engineering 24, source, rotation, full support, exact clocks, paired readouts and gates')


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Assertions and no arguments')
    with threadpool_limits(limits=1):
        main()
