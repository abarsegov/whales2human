"""S70. Engineering draw and fixed toy checks only."""
import sys
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s70_source import render,parameters,crop,grid,ARMS,CASES,SHIFTS,DEN
from s70_collect import measure,pack
from s70_clean_check import verify
from s70_bands import clean_check
from s69_clocks import verify_crops,verify_clock
from s70_predict import combine,pool,matrices
from s70_score import off,clock,test,perms,gates


def main():
    w,meta,_=render(24)
    assert verify(24,w,meta)<1.e-10
    bad=w.copy()
    bad[4,1,5000]+=.01
    try:
        verify(24,bad,meta)
    except ValueError:
        pass
    else:
        raise AssertionError('accepted altered noise')
    lo,hi,err=clean_check(24,w)
    assert lo>159 and max(hi,err)<.01
    for c,r in np.ndindex(5,2):
        assert verify_crops([crop(w,c,r,s) for s in SHIFTS])==28
    for s in SHIFTS:
        assert verify_clock(s,grid(s))
    t,z,*_=parameters(24,0)
    y,u,_,_,_,ids=parameters(24,1)
    assert np.array_equal(u[:,np.argsort(ids)],z) and not np.array_equal(t,y)
    f=np.random.default_rng(381)
    rows=[None]*2
    buf=dict(ticks=np.zeros((2,459),np.int64),tracks=np.zeros((2,459)))
    for i,s in enumerate((0,7105)):
        measure(rows,buf,i,crop(w,1,0,s),f.normal(size=(459,1280)),f.normal(size=(459,32)),
                np.zeros(1280),grid(s),16000-s)
    pack(rows,buf)
    for a in ARMS:
        tracks=[matrices(buf,i)[a] for i in (0,1)]
        ready,g=combine(tracks)
        assert ready
    sh=perms(24,z[0])
    g=np.outer(z[0],z[0])/30
    h=np.outer(z[2],z[2])
    h/=np.linalg.norm(h)
    assert np.linalg.norm(off(g).sum(axis=1))<1.e-10
    q=f.normal(size=30)
    altered=g+q[None,:]+q[:,None]+np.eye(30)
    np.testing.assert_allclose(off(altered),off(g),atol=1.e-10)
    assert off(np.eye(30)) is None
    a,p=test(g,g,sh)
    b,r=test(h,h,sh)
    assert a['hit']==1 and a['grade']==0 and a['within']==199 and abs(a['extra'])<1.e-12
    assert b['hit']==b['grade']==1 and b['within']==0
    assert not test(g,None,sh)[0]['valid']
    assert clock([g,g,h,h])['hit'] and not clock([g,None,h,h])['available']
    for delta,expected in ((0,1),(1120,1),(1121,0)):
        pair=[(t*DEN,g),((t+delta)*DEN,2*g)]
        assert combine(pair)[0]==pool(pair,[g,g,g])[0]==expected
    assert pool([(t*DEN,g)], [g,None,g])==(1,None)
    totals={a:{c:dict(pool=dict(hit=20,grade=20,valid=20),clock=20,gain=20,loss=1)
                for c in CASES} for a in ARMS}
    for a in ARMS:
        totals[a]['Flat']['pool']['hit']=1
        totals[a]['X']['pool']['grade']=1
    for a in ('B','T'):
        totals[a]['X']['pool']['hit']=1
    assert all(gates(totals).values())
    totals['H']['X']['pool']['grade']=2
    assert not gates(totals)['grade'] and gates(totals)['transfer']
    totals['H']['X']['pool']['hit']=19
    assert not gates(totals)['pooling']
    totals['T']['X']['pool']['valid']=19
    assert not gates(totals)['controls'] and gates(totals)['clock']
    print('PASS S70 independent synthesis, correspondence, projections, both permutation nulls, gates')


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Assertions and no arguments')
    with threadpool_limits(limits=1):
        main()
