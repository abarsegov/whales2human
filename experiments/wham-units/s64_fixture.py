"""S64 engineering checks. No model or study draws."""
from pathlib import Path
import sys,itertools
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s64_source import render,parameters,grid,SHIFTS,CASES,crop,INDEX,ARMS,DEN
from s64_clocks import verify_clock,verify_crops
from s64_pair_check import verify
from s64_score import grade,group,scene,shape,summary
from s64_collect import measure,pack
from s64_predict import infer,matrices


def check():
    wave,info,_=render(24)
    t,z,_,_,_,perm=parameters(24)
    assert verify(24,wave,info,perm.tolist())<1e-11
    for k,s in enumerate(SHIFTS):
        assert verify_clock(s,grid(s))
        assert np.all(grid(0)-grid(s)==[0,2998800,1200,3000000][k])
    for c,r in np.ndindex(6,2):
        assert verify_crops([crop(wave,c,r,s) for s in SHIFTS])==6
    # Check all six arms including empty H peaks, using an input to centroid detection.
    bank={'ticks':np.zeros((2,459),np.int64),'tracks':np.zeros((2,459))}
    rows=[None]*2
    for r,s in enumerate((34,6966)):
        f=np.random.default_rng(640+r)
        h=f.normal(size=(459,1280))
        d=f.normal(size=(459,32))
        direction=np.zeros(1280)
        measure(rows,bank,r,crop(wave,0,r,s),h,d,direction,grid(s),16000-s)
    pack(rows,bank)
    for r in (0,1):
        m=matrices(bank,r)
        assert set(m)==set(ARMS)
        assert len(m['H'][0])==len(m['D'][0])==len(m['T'][0])==0
        assert len(m['B'][0])==len(m['J'][0])==len(m['K'][0])==30
        assert m['J'][1].shape==m['K'][1].shape==(30,30)
    # Exhaustively contrast first and second factor patterns, plus invalid geometry.
    x=np.r_[-np.ones(15),np.ones(15)]
    y=np.tile(np.arange(-7,8),2).astype(float)
    u,v=[shape(np.outer(a,a)) for a in (x,y)]
    for bits in itertools.product((0,1),repeat=4):
        records=[dict(call=b,complete=1) for b in bits]
        q=group(24,'H','X',0,records,[(u,v)[b] for b in bits])
        assert q['short']-q['long']==2*(q['short_only']-q['long_only'])
        assert q['constant']+q['short_only']+q['long_only']+q['checker']+q['isolated']==1
        assert abs(q['d01']+q['d23']-q['short'])<1e-10
        assert abs(q['d02']+q['d13']-q['long'])<1e-10
        records[2]['complete']=0
        assert not group(24,'H','X',0,records,[u]*4)['valid']
    assert shape(np.zeros((30,30))) is None
    all_records=[]
    groups=[]
    for c,k in enumerate(CASES):
        i=INDEX[c]
        for r in (0,1):
            rows=[]
            for s in SHIFTS:
                truth=dict(row=0,draw=24,case=k,receiver=r,shift=s,**info[i])
                a=z[i] if k!='Noise' else np.empty(0)
                prediction=infer(0,'H',np.array(info[i]['samples'],np.int64)*DEN,np.outer(a,a))
                rows.append(grade(truth,prediction))
            all_records+=rows
            groups.append(group(24,'H',k,r,rows,[u,v,u,v]))
    scene0=scene(24,'H',all_records,groups)
    assert scene0['geom_short'] and not scene0['geom_long'] and scene0['recovery'] and scene0['quiet']
    result=summary([dict(scene0,draw=d,arm=a) for d in range(24) for a in ARMS])
    assert not result['gates']['drift_short']
    print('PASS technical scene 24, absolute clocks, six arms, four-corner patterns and accounting')


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        check()
