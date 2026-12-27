"""S67. Engineering draw 24 and artificial decision fixtures only."""
from pathlib import Path
import sys
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s67_source import parameters,render,crop,grid,CASES,ARMS,MODES,DEN,SHIFTS
from s67_predict import matrices,infer,combine
from s67_score import scene,diagnostic,gates,grade,targets
from s67_collect import measure,pack
from s67_bands import clean_check
from s67_clean_check import verify
from s66_clocks import verify_clock,verify_crops
from s65_cross import verify_axis


def main():
    wave,info,_=render(24)
    assert verify(24,wave,info)<1.e-10
    wrong=wave.copy()
    wrong[1,0,info[0]['samples'][0]]+=.001
    try:
        verify(24,wrong,info)
    except ValueError:
        pass
    else:
        raise AssertionError('corrupt pulse accepted')
    lo,hi,err=clean_check(24,wave)
    assert lo>159 and max(hi,err)<.01
    t,z,*_=parameters(24)
    for s in SHIFTS:
        assert verify_clock(s,grid(s))
    for c,r in np.ndindex(8,2):
        assert verify_crops([crop(wave,c,r,s) for s in SHIFTS])==6
    bank={'ticks':np.zeros((2,459),np.int64),'tracks':np.zeros((2,459))}
    rows=[None]*2
    for r,s in enumerate(SHIFTS[::2]):
        f=np.random.default_rng(670+r)
        h=f.normal(size=(459,1280))
        d=f.normal(size=(459,32))
        measure(rows,bank,r,crop(wave,1,0,s),h,d,np.zeros(1280),grid(s),16000-s)
    pack(rows,bank)
    views=[matrices(bank,j) for j in range(2)]
    for a in ARMS:
        for m in MODES:
            result=infer([0,1],a,m,views)
            grams=[views[i][a][1] for i in result['rows']]
            assert result['ready'] and verify_axis(grams,result['axis'])
    u=np.outer(z[0],z[0])
    for delta,ready in [(0,1),(1120,1),(1121,0)]:
        match,g=combine([(t*DEN,u),((t+delta)*DEN,9*u)])
        assert match==ready
    assert combine([(t*DEN,u),(t[:-1]*DEN,u[:-1,:-1])])==(0,None)
    raw={}
    for c,r,b in np.ndindex(8,2,2):
        k=CASES[c]
        q=dict(row=0,case=k,receiver=r,shift=SHIFTS[b],draw=24,**info[c])
        v=z[c] if k!='Noise' else np.empty(0)
        tracks=[(np.array(q['samples'],np.int64)*DEN,np.outer(v,v))]*2
        p=infer([0,1],'U','Half',[{'U':w} for w in tracks])
        raw[k,r,q['shift']],_=grade(q,p,tracks)
    passed=scene(24,'U','Half',raw)
    assert passed['joint'] and passed['quiet'] and passed['ref']
    raw['X',0,0].update(complete=0,ok=0)
    bad=scene(24,'U','Half',raw)
    assert bad['ref_only'] and bad['x_detection'] and not bad['joint']
    templates=targets(24)
    views=[(1,u/30)]*4
    test,panel=diagnostic(24,'U','Half','X',views,templates)
    assert len(panel)==200 and test['aligned'] and abs(test['minimum']-1)<1e-12
    views[1]=(0,None)
    assert not diagnostic(24,'U','Half','X',views,templates)[0]['aligned']
    h=dict(ref=20,x=20,ref_only=2,joint=20,strict=20,quiet=20,ref_align=20,x_align=20)
    totals={k:{'Half':dict(h)} for k in ('H','U','B','T')}
    for k in ('B','T'):
        totals[k]['Half'].update(x=1,x_align=1)
    assert all(gates(totals).values())
    totals['H']['Half']['ref_only']=3
    assert not gates(totals)['binary'] and gates(totals)['alignment']
    totals['U']['Half']['x']=19
    assert not any(gates(totals).values())
    print('PASS S67 draw 24 reconstruction, corruption, bands, clocks, geometry, gates')


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Require assertions')
    with threadpool_limits(limits=1):
        main()
