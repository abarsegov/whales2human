"""Separate mathematical diagnostic after S77 stopped. No audio or model features."""
from pathlib import Path
import json,sys
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s77_geometry_check import reference
from s77_predict import geometry,split


def example(x):
    n=len(x)
    x=x-x.mean(axis=0)
    g=x@x.T
    g/=np.linalg.norm(g)
    radius,lead,direction,decision=geometry(g)
    other=reference(g)
    np.testing.assert_allclose(other[:2],[radius,lead],rtol=0,atol=1.e-9)
    assert tuple(v.tolist() for v in (direction,decision))==other[2:]
    if x.shape[1]==1:
        u=x[:,0]/np.linalg.norm(x)
        assert abs(radius-(n*np.sum(u**4)-1))<1.e-10
        assert abs(lead-1)<1.e-10
        gap=float(max(np.diff(np.sort(u)))/np.ptp(u))
    else:
        assert abs(radius)<1.e-10 and abs(lead-(n-3)/(2*(n-2)))<1.e-10
        gap=None
    return dict(R=round(float(radius),10),L=round(float(lead),10),
                gap=None if gap is None else round(gap,10),distinct=len(np.unique(x,axis=0)),
                sizes=sorted([int(sum(decision==i)) for i in (1,-1)]) if len(decision) else [],
                call=bool(len(decision)),old_call=bool(len(split(g))) if n==30 else None)


def main(check):
    rows=[]
    for n in (30,60,120):
        u=(2*np.arange(n)+1-n)/n
        y=np.tanh(np.pi*u)
        assert np.all(np.diff(y)>0)
        theta=np.pi*u
        for name,v in [('binary',np.sign(u)[:,None]),('linear',u[:,None]),
                       ('smooth',y[:,None]),('circle',np.column_stack((np.cos(theta),np.sin(theta))))]:
            # One common mean squared radius. Gram normalization also removes the scalar.
            x=v*np.sqrt((899/108)/np.mean(np.sum(v*v,axis=1)))
            row=example(x)
            rows.append(dict(n=n,curve=name,**row))
    result=dict(scope='Mathematical examples only. No model scores.',rows=rows)
    path=ROOT/'s77-ideal.json'
    if check:
        assert result==json.loads(path.read_text())
    else:
        with path.open('x') as f:
            json.dump(result,f,indent=2,allow_nan=False)
    print('PASS mathematical examples, smooth map',
          [(r['n'],r['R'],r['gap'],r['call']) for r in rows if r['curve']=='smooth'])


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        main(bool(sys.argv[1:]))
