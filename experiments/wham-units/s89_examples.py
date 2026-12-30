"""S89 deterministic geometry, label, evaluation and paired-gate unit tests."""
from pathlib import Path
import sys,time,itertools
import numpy as np
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s89_source import panel,grid,SHIFTS,settings
from s89_checks import verify_clock,geometry,verify_layout
from s89_lock import ARMS,MODES,local,foreign,measure
from s89_score import evaluate,comparisons,aggregate,advantage,metric,support
from s89_verify import verify_row,check_native,localization,neighbors,check_numeric,alternate,acoustic,reconstruct


def test():
    cpu=time.process_time()
    assert geometry() and all(verify_clock(k,grid(k)) for k in SHIFTS)
    wave,meta,_=panel(24)
    assert [reconstruct(24,r) for r in range(2)]==meta
    for c,r in np.ndindex(4,2):
        verify_layout(wave[c,:,r],SHIFTS)
    u=settings(24,0)[0]
    ids=np.array([x['ids'] for x in meta])
    probe=abs(u)<.01
    rng=np.random.default_rng(97)
    def integer(v):
        return np.rint(v*1e8).astype(np.int64)
    for j,k in enumerate(SHIFTS):
        x=wave[0,j,0]
        t=check_native(x,k)
        assert len(t)==30
        v=dict(x=x,h=rng.normal(size=(459,64)).astype('f4'),d=rng.normal(size=(459,32)).astype('f4'))
        result=measure(v,t,k,1)
        alt=[alternate(v[a],k,t) for a in ('h','d')]+list(acoustic(x,k,t))
        for a,b in zip(result,alt):
            np.testing.assert_allclose(a,b,atol=1e-10,rtol=1e-10)
            o=rng.normal(size=a.shape)
            for left,right in [(local,localization),(foreign,neighbors)]:
                val=left(a,o)
                check_numeric(right(b,o),val,integer(val))
    for paired in (True,False):
        for mode in ('exact','reverse','ties','random'):
            data=[]
            for j in range(8):
                a=probe[ids[j%2]].astype(int)
                b=probe[ids[1-j%2]].astype(int)
                row=a if paired else abs(a[:,None]-b)
                if mode=='reverse': row=-row
                if mode=='ties': row=row*0
                if mode=='random': row=rng.integers(0,12,size=row.shape)
                data.append(row)
            q=np.stack(data)
            for valid in [True,False]:
                rec=evaluate(q,ids,comparisons(u),valid,paired)
                assert rec['passed']==int(valid and mode=='exact')
                row={k:str(v) for k,v in rec.items()}
                verify_row(dict(**row,noise='0',complete=str(int(valid))),q,u,ids,valid,0)
    assert not support(19) and support(20)
    q=np.full((2,4,8),200)
    q[:,1::2]=166
    assert advantage(q)
    q[1,3,0]=168
    assert not advantage(q)
    win=np.ones((8,112),int)
    win[:,:28]=-1
    assert metric(win,112)['passed']
    win[1,28]=-1
    assert not metric(win,112)['passed']
    dr=[]
    for d,arm,mode in itertools.product(range(24),ARMS,MODES):
        for case,kind in [('Edit','Rel'),('Edit','Direct'),('Null','Rel'),('Null','Direct'),('P','Near'),('B','Near'),('S','Near')]:
            n=1680 if kind=='Near' else 112
            good=case=='Edit' and (mode in ('Same','Whole') or arm=='U') or case=='P' and arm=='U'
            dr.append(dict(draw=d,arm=arm,mode=mode,case=case,score=kind,complete=1,noise=0,
                           **metric(np.full((8,n),int(good)),n)))
    sums,dec=aggregate(dr,[])
    assert len(sums)==168 and dec['primary'] and dec['shared'] and dec['crossCalibration'] and not dec['crossH']
    for row in dr:
        if row['arm']=='H' and row['case']=='Edit' and row['mode']=='Whole' and row['draw']<5:
            row['passed']=0
    assert not aggregate(dr,[])[1]['primary']
    for row in dr:
        if row['arm']=='U' and row['case']=='S' and row['mode']=='Short' and row['draw']<2:
            row['passed']=1
    assert not aggregate(dr,[])[1]['calibration']
    print('PASS S89 geometry, scores, transfer, permutations and decision gates CPU',round(time.process_time()-cpu,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        test()
