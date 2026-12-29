"""Rebuild all reported endpoints from direct completed losses and a separate fit."""
import sys
from pathlib import Path
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from completion import forecasts, calculate, problem, T, fixed
from recount import verify, _synthetic_checks, _predict, _weights, _extrema


def main():
    _synthetic_checks()
    rows,p,o,f,k=forecasts()
    independent=verify(rows)
    _,bounds=calculate(p,o,f)
    assert set(independent)==set(bounds)
    for label,original in bounds.items():
        new=independent[label]
        assert np.max(np.abs(np.subtract(new,original)))<1e-8
        assert (new[1]>=T)==(original[1]>=T)
        print(label,fixed(new),"verified")
    train=[r for r in rows if r["side"]==0 and r["y"] is not None and r["x"] is not None]
    later=[r for r in rows if r["side"]==1 and r["x"] is not None]
    x,y=[_predict(train,later,flag) for flag in (False,True)]
    assert np.allclose(x,o,atol=1e-8,rtol=0) and np.allclose(y,f,atol=1e-8,rtol=0)
    count=0
    for block in sorted(set(p.block)):
        keep=p.block!=block
        filtered=[r for r in later if r["block"]!=block]
        vals=np.array([r["y"]-r["x"][0] if r["y"] is not None else np.nan for r in filtered])
        a=_extrema(x[keep],y[keep],vals,_weights(filtered))
        b=problem(p,o,f,keep).endpoints()
        assert max(abs(s-t) for s,t in zip(a,b,strict=True))<1e-8
        assert (a[1]>=T)==(b[1]>=T)
        count+=1
    print("verified",len(x),"forecast pairs and",count,"omissions at 1e-8")


if __name__=="__main__":
    main()
