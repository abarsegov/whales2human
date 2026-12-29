"""S87 engineered checks only, no S86 file access."""
from pathlib import Path
import sys,time
import numpy as np
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s87_lock import distances,pair,single,SCALE,ARMS,specs
from s87_score import gate,roles,test,aggregate,lower
from s87_verify import reconstruction,matrix,compare


def check():
    start=time.process_time()
    u,ids,t=roles(24)
    rng=np.random.default_rng(81)
    inner=np.abs(u)==1/1024
    p=np.sign(u)*np.where(inner,.625,1.)
    b=np.sign(u)
    def points(x):
        q=np.zeros((30,3))
        q[:,0]=x
        return q
    x,y=points(p),points(b)
    a,c=distances(x),distances(y)
    score,edge=pair(a,c)
    assert np.all(score[inner]>0) and np.all(score[~inner]==0)
    assert not pair(a,a)[0].any() and not pair(a,a)[1].any()
    assert not pair(a,distances(x+5))[0].any()
    assert not single(np.zeros((30,30))).any()
    assert not pair(a*0,a*0)[0].any()
    for z,d in [(x,a),(y,c),(rng.normal(size=(30,19)),None)]:
        if d is None:
            d=distances(z)
        assert np.array_equal(single(d),reconstruction(matrix(z))[0])
        r=np.linalg.qr(rng.normal(size=(z.shape[1],z.shape[1])))[0]
        q=distances(z@r+rng.normal(size=(1,len(r))))
        assert np.array_equal(single(d),single(q))
        assert all(np.array_equal(m,n) for m,n in zip(pair(c,d),reconstruction(matrix(y),q)))
    for v,expected in [(score,224),(single(a),224),(-score,0),(single(c),112)]:
        view=np.stack([v[ids[k]] for k in (0,1,0,1)])
        values,ties,same=test(view,u,ids)
        assert np.all(values==expected) and same==(112 if expected==224 else 0)
        assert np.all(ties==(112 if expected==112 else 0))
        left,count=compare(dict(enumerate(v)),u)
        assert 2*len(left)+count==expected and count==ties[0]
    v=np.array([score,-score,score,-score])
    assert not test(v,u,np.stack([ids[0],ids[0]]))[2]
    assert gate([168]*4,56) and not gate([168,167],56) and not gate([168]*4,55)
    assert lower(20)>.5 and lower(0)==0
    rows=[]
    edges=[]
    for d in range(24):
        for tag,a in specs():
            win=tag in ('Pair','Cross','Single') and a in 'HDU'
            n=4 if tag!='Shift' else 2
            v=dict(draw=d,method=tag,arm=a,views=n,minQ=224 if win else 112,
                   same=112 if win else 0,ties=0 if win else 112*n,passed=int(win))
            v.update({'q'+str(j):v['minQ'] for j in range(n)})
            rows.append(v)
        for a in ARMS:
            edges.append(dict(draw=d,arm=a,anchor=0,between=.2,changed=.3))
    s,result=aggregate(rows,edges)
    assert len(s)==57 and result['primary'] and result['shared'] and result['arms']['H']['incremental']
    for v in rows:
        if v['method']=='Pair' and v['arm']=='W':
            v['q1']=213
    assert not aggregate(rows,edges)[1]['arms']['H']['incremental']
    for v in rows:
        if v['method']=='Shift' and v['arm']=='H' and v['draw']<20:
            v['passed']=1
    assert not aggregate(rows,edges)[1]['primary']
    for v in rows:
        if v['method']=='Single' and v['arm']=='U' and v['draw']<5:
            v['passed']=0
    assert not aggregate(rows,edges)[1]['calibration']
    print('PASS fixture registration, rotations, ties and threshold edges CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        check()
