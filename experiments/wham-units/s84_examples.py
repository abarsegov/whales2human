"""Small S84 engineering fixtures only. Uses no acoustic or archived inputs."""
import itertools,sys,time
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s84_lock import margins,PINS
from s84_score import midweight,matrices,randomization,decide,CASES,ARMS,TRI,describe
from s84_verify import reference,geometry,perm


def direct(q,out):
    return sum(int(np.sign(int(q[i])-int(q[j])))*(int(out[i])-int(out[j]))
               for i,j in itertools.combinations(range(len(q)),2))


def fixtures():
    start=time.process_time()
    rng=np.random.default_rng(132)
    for n in (0,3,4,10,30,64):
        x=rng.normal(size=(n,5))
        for g in (x@x.T,np.eye(n),np.zeros((n,n))):
            assert all(np.array_equal(a,b) for a,b in zip(margins(g),geometry(g)))
    v=np.array([0.,1.,3.])
    x,q=margins(np.outer(v,v))
    assert x[0]==1 and q[0]==555556
    x,q=margins(np.eye(3))
    assert x[0]==-1 and not q[0]
    for scores in ([1,1,4,6],[9]*5,[5,3,2,2,2,0,1]):
        w=midweight(np.array(scores))
        for out in itertools.product(range(2),repeat=len(w)):
            assert w@out==direct(scores,out)
    m,n=20,10
    p=rng.integers(-1,3,(m,2,n))
    q=rng.integers(0,4,(m,2,n))
    truth=np.ones(n,int)
    cube,counts=matrices(p,q,truth)
    for i in range(m):
        num,rates=reference(p[i,0],q[i,0],p[:,1],truth)
        assert np.array_equal(num,cube[:,i]) and np.array_equal(counts[:,i],rates[:,i])
        for j in range(m):
            a,b=p[i,0],p[j,1]
            same=(a==b)&(a>=0)
            for z,response in enumerate([b==1,same,(a==1)&(b==1),same&(a!=1),a==1]):
                assert cube[z,i,j]==direct(q[i,0],response)
    p[:]=0
    q[:]=np.arange(n)
    x,y=matrices(p,q,truth)
    assert not x.any() and np.all(y[[1,3]]==n) and not y[[0,2,4]].any()
    p[:]=-1
    assert not matrices(p,q,truth)[1].any()
    p[:,1]=np.arange(n)>=5
    assert np.all(matrices(p,q,truth)[0][0]==25)
    assert np.all(matrices(p,-q,truth)[0][0]==-25)
    assert not matrices(p,q*0,truth)[0].any()
    v=np.arange(5)
    for mat in (v[None,:]-3*v[:,None],np.eye(5,dtype=int),rng.integers(-100,120,(5,5))):
        scores=np.array([mat[v,z].sum() for z in itertools.permutations(v)])
        sim,d=randomization(0,mat)
        assert abs(scores.mean()-d['expectation'])<1e-9 and abs(scores.std()-d['sd'])<1e-9
        assert np.array_equal(sim,mat[v,perm(0,5)].sum(1))
        if scores.std()==0:
            assert d['tailCount']==8191 and d['upper']==1
    m=24
    n=len(TRI)
    q=np.zeros((m,2,n),int)
    q[:,0]=rng.integers(0,2,(m,n))
    p=np.tile(TRI[:,0],(m,2,1))
    p[:,1]=np.where(q[:,0]>0,TRI[:,1],TRI[:,2])
    baseline=np.array([[[direct_dummy,0,0,0,0],[0]*5] for direct_dummy in
                       [int(z.sum()*(n-z.sum())) for z in q[:,0]]])
    s,rows,codes=describe(0,'H','Rank',0,'all',np.arange(m),p,q,baseline,np.ones(n,bool))
    assert s['Aexcess']>.45 and s['extraPass']==1 and s['tailCount']==0
    assert all(v['Aexcess']==m*v['Again']-codes['g'][0,b].sum() for b,v in enumerate(rows))
    summaries=[]
    draws=[]
    for i,a,c in itertools.product(PINS,ARMS,CASES):
        test=a in 'HD' and c=='Rank'
        row=dict(s,panel=i,arm=a,case=c,rawPass=int(test),extraPass=int(test))
        if a=='U':
            for o in 'ABCS':
                row[o+'matched']=0
                row[o+'rate']=1
        summaries.append(row)
        draws.extend(dict(v,panel=i,arm=a,case=c) for v in rows)
    assert all(decide(summaries,draws)['shared'].values())
    next(z for z in summaries if z['arm']=='D' and z['case']=='Flat')['rawPass']=1
    assert not decide(summaries,draws)['shared']['raw']
    next(z for z in summaries if z['arm']=='U' and z['case']=='Rank')['noise']=1
    assert not decide(summaries,draws)['calibration']
    print('PASS engineering fixtures and exact paired gain CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        fixtures()
