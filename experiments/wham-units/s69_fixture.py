"""S69. Engineering draw 24 and artificial decision fixtures only."""
from pathlib import Path
import sys
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s69_source import parameters,render,crop,grid,CASES,ARMS,MODES,DEN,SHIFTS,BASE,INDEX
from s69_predict import matrices,infer,combine,project,search,reference
from s68_search_check import search_check
from s69_score import transport,gates,grade,scene
from s69_collect import measure,pack
from s69_bands import clean_check
from s69_clean_check import verify
from s69_clocks import verify_clock,verify_crops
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
    for c,r in np.ndindex(5,2):
        assert verify_crops([crop(wave,c,r,s) for s in SHIFTS])==28
    bank={'ticks':np.zeros((2,459),np.int64),'tracks':np.zeros((2,459))}
    rows=[None]*2
    for r,s in enumerate(SHIFTS[::4]):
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
    # Uniform phases, available only in this constructed unit test.
    times=np.rint((np.arange(30)*11+(np.arange(30)+.13)/30)*16000*768/44100).astype(int)
    def cycle(s):
        return np.where(np.sin(2*np.pi*(times+s)*44100/(16000*768))>0,1,-1)
    labels=[cycle(s) for s in BASE]
    result=transport(times,labels)
    assert result['predict'] and result['move'] and result['M']>.7
    assert transport(times,[labels[0],-labels[1],labels[2],-labels[3]])==result
    mirrored=transport(times,[cycle(-s) for s in BASE])
    assert not mirrored['predict'] and mirrored['move'] and mirrored['W']>.7
    assert transport(times,[labels[0]]*4)['stable']
    assert transport(times,labels[:3]+[[]]) is None
    assert transport(np.zeros(30),labels) is None
    raw={}
    y={}
    for r,b in np.ndindex(2,4):
        q=dict(row=0,case='X',receiver=r,shift=BASE[b],draw=24,**info[1])
        tracks=[(t*DEN,u)]*2
        ready,g=combine(tracks)
        p=infer([0,1],'U','Space',ready,g,30,refs)
        raw[r,q['shift']],_=grade(q,p,tracks)
        y[r,q['shift']]=p['labels']
    passed,_=scene(24,'U','Space','X',raw,y,t)
    assert passed['issued'] and passed['stable_recovery'] and not passed['move']
    raw[0,0].update(complete=0,ok=0,candidate=0)
    bad,_=scene(24,'U','Space','X',raw,y,t)
    assert not bad['usable'] and not bad['ok'] and not bad['stable_recovery']
    totals={a:{m:{c:dict(ok=20,stable_recovery=20,move=20,predict=20)
            for c in CASES} for m in MODES} for a in ARMS}
    for a in ('B','T'):
        totals[a]['Axis']['X']['ok']=1
    assert all(gates(totals).values())
    totals['H']['Space']['Flat']['predict']=19
    assert gates(totals)==dict(controls=True,movement=True,grid=False,shared=False)
    totals['U']['Space']['X']['stable_recovery']=19
    assert not any(gates(totals).values())
    print('PASS S69 engineering 24, independent search, clocks, reversal, movement, direction, gates')


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Require assertions')
    with threadpool_limits(limits=1):
        main()
