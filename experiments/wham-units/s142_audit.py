"""Rebuild all graph entries with archived detector tables and direct distances."""
from pathlib import Path
import sys,time,math
import numpy as np
from scipy.spatial.distance import pdist,squareform
from threadpoolctl import threadpool_limits
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from s136_verify import check_signals,records,expect
from s142_graph import locked


def support(side):
    n=(131,135)[side]
    items=records(f's{n}-detectors.csv')
    report=records('s142-support.csv')
    assert len(report)==24
    for c,m,j in np.ndindex(3,2,2):
        panel='BIN'[c]
        detector=['wh','ac'][m]
        selected=[x for x in items if x['panel']==panel and x['detector']==detector and int(x['ms'])==30*j]
        counts=[int(x['count']) for x in selected]
        error=max(int(x['max_error_ticks'] or 0) for x in selected)
        assert len(counts)==48 and error<=49392000
        expect(report[12*side+4*c+2*m+j],source=n,panel=panel,detector=detector,ms=j*30,
               peaks=sum(counts),positive=sum(v>0 for v in counts),allowed=0 if c==2 else 48,largest_error_ticks=error)


def direct(z,ids,method):
    cols={'H':['H','HS'],'D':['D','DS'],'U':['U']}[method]
    parts=[]
    for col in cols:
        x=np.array([z[str(i)+'_'+col] for i in ids.flat],dtype=float).reshape(192,30,-1)
        centered=x-x.sum(axis=1,keepdims=True)/30
        unit=math.sqrt(np.dot(centered[:96].ravel(),centered[:96].ravel())*len(cols)/2880)
        parts.append(centered[96:]/unit)
    points=np.concatenate(parts,axis=-1)
    d=np.stack([squareform(pdist(row,'sqeuclidean')) for row in points])
    return np.rint(d*1000000).astype(np.int64).reshape(12,2,2,2,30,30).transpose(1,0,2,3,4,5)


def row_edges(d):
    a=np.zeros(d.shape)
    for i in range(30):
        row=d[i]
        selected=sorted((int(x),j) for j,x in enumerate(row) if i!=j)
        val=selected[2][0]
        less=sum(v<val for v,j in selected)
        same=sum(v==val for v,j in selected)
        for v,j in selected:
            if v>val:
                break
            a[i,j]=1 if v<val else (3-less)/same
    return a


def main():
    start=time.process_time()
    d,e=locked()
    for s,n in enumerate([131,135]):
        index=check_signals(s)
        support(s)
        with np.load(P/f's{n}-events.npz',allow_pickle=False) as z:
            for k,name in enumerate('HDU'):
                assert np.array_equal(d[k,s],direct(z,index,name))
            for p,i,r,j in np.ndindex(2,12,2,2):
                at=(s,p,i,r,j)
                t=z[str(index[i+12,p,r,j])+'_wh'].astype(np.int64)
                phase=t%24576000
                delta=np.abs(np.subtract.outer(phase,phase))
                assert np.array_equal(d[(3,*at)],abs(np.subtract.outer(t,t)))
                assert np.array_equal(d[(4,*at)],np.where(delta>12288000,24576000-delta,delta))
                assert np.array_equal(d[(5,*at)],np.abs(np.subtract.outer(range(30),range(30))))
    err=max(float(np.max(abs(row_edges(a)-b))) for a,b in zip(d.reshape(-1,30,30),e.reshape(-1,30,30)))
    assert err<=1.e-12
    print('PASS S142 detector summaries, distances, ties and 34560 edge rows, max difference',err,
          'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Enable assertions')
    with threadpool_limits(1):
        main()
