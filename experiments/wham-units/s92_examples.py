"""Deterministic engineering examples. No original observations are opened."""
import sys,time
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s92_lock import effects,preferences,ratio
from s92_score import margins,adjust,metric,lower,aggregate
from s92_verify import compute,exact


def main():
    start=time.process_time()
    g=np.random.default_rng(92)
    t=np.r_[np.ones(15,int),-np.ones(15,int)]
    roles=np.array([np.zeros(30),np.ones(30),t<0,t>0])
    for shift in [0,1,3,-3]:
        # The two points of A and B differ by one. Translate B together.
        x=np.array([0,1])
        y=x+shift
        q=np.tile((x[:,None]-y)**2,(2,30,1,1))
        q[:,15:]=q[:,15:,:,::-1].copy()
        raw=q.astype(float)
        z,loss=margins(effects(q),preferences(raw),t,q)
        assert metric(z[0])[0]['ok']
        assert metric(z[1])[0]['ok']==int(shift==0)
        assert loss['Both']==30*int(shift!=0)
    for p in [np.zeros((2,30,2,2)),g.random((2,30,2,2)),g.integers(0,5,size=(2,30,2,2))/4]:
        q=np.rint(p*1.e8).astype(int)
        e,r,v,l=compute(q,p,roles)
        assert np.array_equal(e,effects(q)) and np.array_equal(r,preferences(p))
        z,loss=margins(e,r,t,q)
        loss['changed']=int(np.count_nonzero(np.sign(z[1])-np.sign(z[6])))
        assert loss==l
        assert all(np.array_equal(np.sign(a).reshape(-1,30),b) for a,b in zip(z,v))
        assert np.array_equal(preferences(p*8),r)
    for a,b in [(0,0),(1,1),(1,0),(1.e-299,2.e-299),(199999999,200000001),(200000003,199999997)]:
        assert ratio(a,b)==exact(a,b)
    x=g.integers(-90,90,size=(2,4,30))
    minus,plus=adjust(x)
    y=x.copy()
    y[:,:,:15]*=-1
    flipped=adjust(y)[0]
    assert np.array_equal(flipped[:,:,15:],plus[:,:,15:])
    assert np.array_equal(-flipped[:,:,:15],plus[:,:,:15])
    for n in (2,8):
        hit=np.ones((n,30),int)
        hit[:,:7]=-1
        hit[:,7]=0
        assert metric(hit)[0]['ok']
        hit[0,8]=0
        assert not metric(hit)[0]['ok']
    assert lower(20)>.5 and lower(0)==0.
    from s92_lock import entries
    from s92_score import LABELS
    cells=[]
    for d,a,w,c,m in entries():
        row=dict(draw=d,arm=a,clock=w,case=c,mode=m,noise=0,changed=0,Both=0,Conly=0,Ronly=0)
        for tag in LABELS:
            ok=c!='Burst' and (a=='U' or (tag in ['A2','Minus'] and d<20))
            row[tag+'_ok']=int(ok)
            row[tag+'_points']=(120 if tag in ['A2','A0','A1','B0','B1'] else 480)*int(ok)
            row[tag+'_joint']=30*int(ok)
        cells.append(row)
    sums,dec=aggregate(cells)
    assert len(sums)==84 and dec['diagnostic'] and dec['details']['H']['FreeBoth']['robust']
    next(x for x in cells if x['arm']=='H' and x['case']=='Held' and x['mode']=='Same' and x['clock']=='Common')['A2_ok']=0
    assert not aggregate(cells)[1]['diagnostic']
    print('PASS S92 translations, reversals, ties, sham, matched counts and gates CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Assertions required')
    main()
