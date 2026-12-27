"""S68. Engineering draw 24 and artificial decision fixtures only."""
from pathlib import Path
import sys
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s68_source import parameters,render,crop,grid,CASES,ARMS,MODES,DEN,SHIFTS
from s68_predict import matrices,infer,combine,project,search,reference
from s68_search_check import search_check
from s68_score import scene,diagnostic,gates,grade,targets
from s68_collect import measure,pack
from s68_bands import clean_check
from s68_clean_check import verify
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
    refs={}
    for a in ARMS:
        tracks=[v[a] for v in views]
        ready,g=combine(tracks)
        for m in MODES:
            result=infer([0,1],a,m,ready,g,len(tracks[0][0]),refs)
            if m=='Axis':
                assert result['ready'] and verify_axis([w[1] for w in tracks],result['axis'])
    for n,r in ((10,1),(12,2),(30,4),(30,1)):
        for j in range(5):
            u=f.normal(size=(n,r))
            u=np.linalg.qr(u-u.mean(axis=0))[0]
            p=u@u.T
            got=search(p)
            check=search_check(p)
            assert got[0]==check[0] and got[2:]==check[2:] and abs(got[1]-check[1])<1.e-10
    assert project(np.eye(30)-1/30,'Space')==(None,0)
    rank=np.outer(z[0],z[0])/30
    assert search(rank)[2:]==(1,0) and search_check(rank)[2:]==(1,0)
    assert reference(30,1).shape==(199,) and reference(30,4).max()<1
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
        ready,g=combine(tracks)
        p=infer([0,1],'U','Space',ready,g,len(v),refs)
        raw[k,r,q['shift']],_=grade(q,p,tracks)
    passed=scene(24,'U','Space',raw)
    assert passed['joint'] and passed['quiet'] and passed['ref']
    raw['X',0,0].update(complete=0,ok=0,candidate=0)
    bad=scene(24,'U','Space',raw)
    assert bad['ref_only'] and bad['x_detection'] and not bad['joint']
    templates=targets(24)
    views=[(1,u/30)]*4
    test,panel=diagnostic(24,'U','Space','X',views,templates)
    assert len(panel)==200 and test['aligned'] and abs(test['minimum']-1)<1e-12
    views[1]=(0,None)
    assert not diagnostic(24,'U','Space','X',views,templates)[0]['aligned']
    h=dict(ref=20,x=20,x_align=20,ref_align=20,x_candidate=20,ref_candidate=20,
           joint=20,strict=20,sat=20,quiet=20)
    totals={a:{m:h.copy() for m in MODES} for a in ARMS}
    for k in ('B','T'):
        for m in MODES:
            totals[k][m].update(x=1,x_candidate=1,x_align=1)
    pairs={'H':{'Line':{k:dict(gain=6,loss=1) for k in ('','_candidate')}}}
    assert all(gates(totals,pairs).values())
    pairs['H']['Line']['']['loss']=2
    assert not gates(totals,pairs)['issued'] and gates(totals,pairs)['candidate']
    totals['U']['Axis']['x']=19
    assert not any(gates(totals,pairs).values())
    print('PASS S68 draw 24, independent search, ties, rank cut, geometry, gates')


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Require assertions')
    with threadpool_limits(limits=1):
        main()
