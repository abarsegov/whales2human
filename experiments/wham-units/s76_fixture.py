"""S76. Excluded engineering draw and artificial matrix decisions."""
import sys
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s76_source import render,parameters,cycle,place,edges,frames,grid,origin,ARMS,CASES,SHIFTS,DEN
from s76_collect import measure,pack,compact
from s76_clean_check import verify
from s76_phase_check import verify_cycle
from s76_bands import clean_check
from s76_checks import verify_clock,verify_layout,derive_clock
from s76_predict import matrices,output,slot,unit,split,combine,quartet,MODES
from s76_score import measure as score,scene,gates
from s76_gram_check import reference,check_equal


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
        for c in range(6):
            y=np.stack([place(w,c,r,packets,k) for k in SHIFTS])
            assert verify_layout(y,SHIFTS)==dict(different=0,worst=0.)
            for k,x in zip(SHIFTS,y):
                assert verify_cycle(*cycle(x))<1.e-10
                for t in meta[r][c+1]['samples']:
                    assert grid(k)[0]+1000*DEN<t*DEN<grid(k)[-1]-1000*DEN
                    idx=t-origin(k)
                    assert np.array_equal(x[idx-512:idx+512],w[c+1,r,t-512:t+512])
    f=np.random.default_rng(1976)
    rows=[None]*12
    buf=dict(ticks=np.zeros((12,459),np.int64),tracks=np.zeros((12,459)),
             groups=np.tile(np.arange(12).reshape(1,3,4),(288,1,1)))
    for p,k in enumerate(SHIFTS):
        for ph,x in enumerate(cycle(place(w,0,0,edges(24,0),k))):
            measure(rows,buf,4*ph+p,x,f.normal(size=(459,1280)),f.normal(size=(459,32)),
                    np.zeros(1280),grid(k),origin(k))
    for ids in buf['groups'][0]:
        compact(rows,ids)
    pack(rows,buf)
    z=output(buf)
    truth=[dict(meta[0][1],shift=0)]*12
    tracks=[matrices(buf,i) for i in range(12)]
    found={q:{a:t for a,(t,g) in tr.items()} for q,tr in enumerate(tracks)}
    for j,a in enumerate(ARMS):
        tr=[u[a] for u in tracks]
        ok,energy,gs=combine(tr)
        assert z['ready'][0,j].tolist()==ok
        assert np.allclose(energy,z['energy'][0,j])
        for m,g in enumerate(gs):
            pred,cut=slot(z,287,j,m)
            assert (pred is None and g is None) or np.array_equal(g,pred)
            assert np.array_equal(cut,split(g))
        item=score(24,'X',0,j,0,truth,found,z)
        row=scene(24,'X',a,[item,item])
        if a=='U':
            assert row['full'] and row['hitK4'] and row['hitV4']
    signs=parameters(24,0)[1][1][:,None]
    t=np.arange(30)*3000*DEN
    x=[signs*i for i in (1,2,4,8)]
    k,v,e=quartet(x)
    assert abs(e-1)<1.e-12
    check_equal((k,v),reference(x))
    assert np.allclose(k,v) and np.array_equal(split(v),signs[:,0]*signs[0,0])
    for x in ([signs,-signs,signs,-signs],[signs]*3+[np.zeros_like(signs)]):
        k,v,e=quartet(x)
        check_equal((k,v),reference(x))
        assert v is None
    for dim in (1,4,32,1280):
        x=[f.normal(size=(30,dim)) for _ in range(4)]
        check_equal(quartet(x)[:2],reference(x))
    # A balanced quadrature across grid phases cancels the time-varying terms.
    theta=2*np.pi*np.arange(30)/30
    x=[np.column_stack((signs,np.cos(theta+h),np.sin(theta+h),np.cos(2*theta+2*h)))
       for h in np.pi*np.arange(4)/2]
    k,v,e=quartet(x)
    check_equal((k,v),reference(x))
    assert e>0 and np.linalg.norm(k-v)>.1
    assert combine([(t,signs)]*11+[(t+1121*DEN,signs)])[2]==[None,None]
    assert combine([(t,signs)]*11+[(t[:-1],signs[:-1])])[2]==[None,None]
    assert combine([(t,signs)]*11+[(t+1120*DEN,signs)])[2][1] is not None
    totals={a:{c:dict(validK4=24,validV4=24,full=24,availableK4=0,availableV4=0,hitK4=0,hitV4=0,
                     clock=20,callV4=0) for c in CASES} for a in ARMS}
    for a in ARMS:
        totals[a]['Burst']['hitV4']=20
    cross={a:dict(K4=20,V4=20,baseK4=20,baseV4=20) for a in ARMS}
    paired={a:{k:dict(higher=20) for k in ('shapeV4','scaleV4')} for a in ARMS}
    test=lambda: gates(totals,cross,paired)
    assert all(test().values())
    totals['H']['Rank']['clock']=19
    assert not test()['alignment'] and test()['shape']
    totals['D']['Burst']['hitV4']=19
    assert test()['blind'] and not test()['blind_shared'] and not test()['burst_shared']
    totals['H']['Flat']['callV4']=2
    assert not test()['blind'] and test()['burst']
    paired['H']['shapeV4']['higher']=19
    assert not test()['shape'] and test()['scale']
    totals['U']['Noise']['availableK4']=1
    assert not any(test().values())
    from s76_score import contrasts
    from s76_predict import gap_fraction
    sample=[dict(arm=a,draw=d,receiver=r,case=c,gapK4=h,gapV4=1-h)
            for a in ARMS for d in range(24) for r in (0,1)
            for c,h in zip(('X','Match','Rank'),(.9,.6,.2))]
    h=contrasts(sample)['H']
    assert h['shapeK4']['higher']==h['scaleV4']['lower']==24
    sample[1]['gapV4']=-3.
    assert contrasts(sample)['H']['shapeV4']['n']==23
    assert gap_fraction(None)==gap_fraction(np.eye(30))==-3.
    assert abs(gap_fraction(signs@signs.T)-1)<1.e-10
    rank=parameters(24,0)[1][2]
    assert abs(gap_fraction(np.outer(rank,rank))-1/29)<1.e-10
    print('PASS S76 engineering draw 24, common coordinates, 4032 slots and decisions')


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Assertions and no arguments')
    with threadpool_limits(limits=1):
        main()
