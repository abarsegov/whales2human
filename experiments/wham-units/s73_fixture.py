"""S73. Excluded engineering draw and artificial matrix decisions."""
import sys
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s73_source import render,parameters,cycle,place,edges,frames,grid,origin,ARMS,CASES,SHIFTS,DEN
from s73_collect import measure,pack
from s73_clean_check import verify
from s73_phase_check import verify_cycle
from s73_bands import clean_check
from s73_checks import verify_clock,verify_layout,derive_clock
from s73_predict import combine_cycle,matrices,output,slot,unit,split
from s73_score import decide,similarity,gates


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
    f=np.random.default_rng(1973)
    rows=[None]*6
    buf=dict(ticks=np.zeros((6,459),np.int64),tracks=np.zeros((6,459)),
             groups=np.tile(np.arange(6).reshape(1,3,2),(576,1,1)))
    for p,k in enumerate((101,128)):
        for ph,x in enumerate(cycle(place(w,0,0,edges(24,0),k))):
            measure(rows,buf,2*ph+p,x,f.normal(size=(459,1280)),f.normal(size=(459,32)),
                    np.zeros(1280),grid(k),origin(k))
    pack(rows,buf)
    z=output(buf)
    for j,a in enumerate(ARMS):
        tr=[matrices(buf,i)[a] for i in range(6)]
        for ph,(ok,g) in enumerate(combine_cycle(tr)):
            assert ok and z['ready'][0,j,ph]
            pred,cut=slot(z,575,j,ph)
            assert (pred is None and g is None) or np.array_equal(g,pred)
            assert np.array_equal(cut,split(g) if ph in (0,3) else np.empty(0))
    q=parameters(24,0)[1][1]
    g=unit(np.outer(q,q))
    assert np.array_equal(split(g),q*q[0])
    t=np.arange(30)*3000*DEN
    graded=np.linspace(-1,1,30)
    h=unit(np.outer(graded,graded))
    for bad in (None,h,np.eye(30),np.outer(np.arange(30)==4,np.arange(30)==4)):
        assert not len(split(bad))
    for sign in (1,-1):
        for count in (4,5):
            r=sign*q.copy()
            r[:count]*=-1
            assert decide('X',True,q,[q,r,q])==int(count==4)
    assert not decide('Rank',False,None,[[],[],[]])
    assert not decide('Flat',True,None,[[],q,[]])
    assert decide('Noise',False,None,[[],[],[]])
    assert not decide('Noise',False,None,[[],[],q])
    test=combine_cycle([(t,g)]*4+[(t+1121*DEN,h)]*2)
    assert test[2][0] and not test[3][0] and test[3][1] is None
    assert combine_cycle([(t,g)]*5+[(t[:-1],g[:-1,:-1])])[-1][1] is None
    assert combine_cycle([(t,g)]*5+[(t+1120*DEN,g)])[-1][0]
    assert combine_cycle([(t[:9],g[:9,:9])]*6)[-1][1] is None
    a=similarity([[g,h,h,g],[h,g,h,g],[h,h,g,g]],q)
    assert a['similar'] and a['retained'] and a['joint']
    b=similarity([[g,g,g,g]]*3,q)
    assert not b['similar'] and b['retained'] and not b['joint']
    totals={a:{c:dict(hit=20,valid=20,usable=0,joint=20,call=0) for c in CASES} for a in ARMS}
    for a in ('B','T'):
        totals[a]['X']['hit']=1
    cross={a:dict(hit=20) for a in ARMS}
    assert all(gates(totals,cross).values())
    totals['H']['Rank']['call']=2
    assert not gates(totals,cross)['blind'] and gates(totals,cross)['stabilized']
    totals['U']['Noise']['usable']=1
    assert not any(gates(totals,cross).values())
    print('PASS S73 engineering 24, full phase cycle, peak compatibility, 16128 slots and decisions')


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Assertions and no arguments')
    with threadpool_limits(limits=1):
        main()
