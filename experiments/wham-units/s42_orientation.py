"""Exploratory calibration sensitivity, after fitting and before evaluation.
Keep all axes fixed. Omitting records affects only the polarity statistic.
No marks, input times, future streams or group outcomes are used.
"""
import sys,json,csv,io
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s42_acoustic import PIN,MODEL,CAL,sha,frozen


def correlation(x,y):
    x,y=x.ravel(),y.ravel()
    z=np.corrcoef(x,y)[0,1]
    a,b=x-x.mean(),y-y.mean()
    alt=np.dot(a,b)/np.sqrt(np.dot(a,a)*np.dot(b,b))
    assert np.isfinite(z) and abs(z-alt)<1e-12
    return float(z)


def main():
    assert sha(PIN)=='b128e6c5ee1df3c372ed436bd6e6b553088582e180d8ccdaf4c1598f358083d5'
    meta=json.loads(PIN.read_text())
    wa,ref,bias=frozen()
    with np.load(MODEL,allow_pickle=False) as f:
        wh=f['H']
    with np.load(CAL,allow_pickle=False) as f:
        x,h=f['X'],f['H'].astype(float)
    a=x@wa
    y=h@wh
    cent=-(x@np.arange(257))/x.sum(axis=-1)
    rows=[]
    for label,u,v in [('A2_centroid',a[:,:,1],cent),('H2_A2',y[:,:,1],a[:,:,1]),
                      ('H1_A1',y[:,:,0],a[:,:,0])]:
        assert u.shape==v.shape==(24,230)
        r=correlation(u,v)
        if label!='H1_A1':
            assert r>0 and abs(r-meta[label[0]]['orientation'])<1e-10
        deleted=[]
        for j in range(24):
            other=np.arange(24)!=j
            d=correlation(u[other],v[other])
            within=correlation(u[j],v[j])
            deleted.append(d)
            rows.append(dict(pair=label,record=j,full=format(r,'.12g'),
                             within=format(within,'.12g'),omit=format(d,'.12g'),
                             reversal=int(d*r<0)))
        print(label,'full, range, reversals',*(round(t,6) for t in (r,min(deleted),max(deleted))),
              sum(d*r<0 for d in deleted))
    assert len(rows)==72
    s=io.StringIO(newline='')
    w=csv.DictWriter(s,fieldnames=tuple(rows[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    path=ROOT/'s42-orientation.csv'
    if not path.exists():
        with path.open('xb') as out:
            out.write(s.getvalue().encode('ascii'))
    assert path.read_bytes()==s.getvalue().encode('ascii')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    with threadpool_limits(limits=1):
        main()
