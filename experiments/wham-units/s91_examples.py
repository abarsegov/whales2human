"""S91 engineered fixtures. No study recording or measurement is evaluated."""
from pathlib import Path
import sys,time,itertools
import numpy as np
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s91_source import panel,grid,SHIFTS,settings
from s91_checks import verify_clock,geometry,verify_layout
from s91_lock import ARMS,MODES,CLOCKS,CONDS,distances,readings
from s91_score import evaluate,aggregate,metric,support
from s91_verify import check_rank,independent,check_native,check_numeric,alternate,acoustic,reconstruct
from s91_codec import reference


def test():
    cpu=time.process_time()
    assert geometry() and all(verify_clock(k,grid(k)) for k in SHIFTS)
    wave,meta,_=panel(24)
    assert reconstruct(24)==meta
    assert wave.shape==(4,2,4,160000)
    for c,r in np.ndindex(4,4):
        verify_layout(wave[c,:,r],SHIFTS)
    for r in range(4):
        times,ref=reference(24,r)
        for j,t in enumerate(times):
            offset=t-24000
            assert np.max(abs(ref[:,j]-wave[:2,0,r,offset-512:offset+512]))<1e-11
    rng=np.random.default_rng(144)
    def integer(v):
        return np.rint(v*1e8).astype(np.int64)
    for j,k in enumerate(SHIFTS):
        x=wave[0,j,0]
        t=check_native(x,k)
        assert len(t)==30
        v=dict(x=x,h=rng.normal(size=(459,64)).astype('f4'),d=rng.normal(size=(459,32)).astype('f4'))
        result=readings(v,t,k,1)
        alt=[alternate(v[a],k,t) for a in ('h','d')]+list(acoustic(x,k,t))
        for a,b in zip(result,alt):
            np.testing.assert_allclose(a,b,atol=1e-10,rtol=1e-10)
            u,y,z=rng.normal(size=(3,)+a.shape)
            val=distances([a,u],[y,z])
            check_numeric(independent([b,u],[y,z]),val,integer(val))
    roles=np.array(meta['roles'])
    labels=np.where(roles[0]==roles[2],1,-1)
    yes=roles[:2,None,:]==roles[None,2:,:]
    target=np.tile((~yes).transpose(2,0,1).astype(int),(2,2,1,1,1))
    assert np.count_nonzero(labels==1)==15
    for tag,mat in [('perfect',target),('reverse',1-target),('tie',target*0),('random',rng.integers(0,20,target.shape))]:
        for p,mode in enumerate(MODES):
            for ok in (True,False):
                pair=evaluate(mat,labels,p,ok)
                row=[{**v,'complete':int(ok),'noise':0} for v in pair]
                check_rank(mat,roles,mode,row,ok,0)
                assert all(v['passed']==int(ok and tag=='perfect') for v in pair)
    assert support(set(range(20))) and not support(set(range(19)))
    for n in [8,2]:
        votes=np.ones((n,30),int)
        votes[:,:7]=-1
        votes[:,7]=0
        assert metric(votes,True)['passed']
        votes[0,8]=0
        assert not metric(votes,True)['passed']
    groups=[[],[]]
    for d,a,c,m in itertools.product(range(24),ARMS+'WA',CONDS,MODES):
        for w in (CLOCKS if a in ARMS else CLOCKS[:1]):
            for out,n in zip(groups,(8,2)):
                win=c!='Burst' and (a=='U' or a in 'HD' and c=='Held' and m=='Same')
                rec=metric(np.full((n,30),int(win)),True)
                out.append(dict(draw=d,arm=a,clock=w,case=c,mode=m,complete=1,noise=0,**rec))
    sums,rep=aggregate(*groups)
    assert len(sums)==168 and rep['shared'] and rep['carrier'] and rep['calibration'] and not rep['primary']
    for group,n in zip(groups,(8,2)):
        for item in group:
            if item['arm']=='W' and item['case']=='Held' and item['draw']<5:
                item.update(metric(np.ones((n,30),int),True))
    assert not aggregate(*groups)[1]['carrier']
    for item in groups[0]:
        if item['arm']=='U' and item['case']=='Burst' and item['draw']<2:
            item.update(metric(np.ones((8,30),int),True))
    assert not aggregate(*groups)[1]['calibration']
    print('PASS S91 schedules, pulse synthesis, metrics, assignment and gates CPU',round(time.process_time()-cpu,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        test()

