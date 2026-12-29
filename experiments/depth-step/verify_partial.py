"""Verify every file's 5% margin using the independent fit and file-mean search."""
import sys
from pathlib import Path
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from partial import Choices, forecasts, T
from filecheck import file_margins, synthetic
from recount import _predict


def main():
    synthetic()
    rows,p,o,f,k=forecasts()
    train=[r for r in rows if r["side"]==0 and r["x"] is not None and r["y"] is not None]
    later=[r for r in rows if r["side"]==1 and r["x"] is not None]
    a,b=[_predict(train,later,flag) for flag in (False,True)]
    x=file_margins(p.y,a,b,p.file)
    c=Choices(p.y,o,f,p.file)
    assert set(x)==set(c.ids) and len(x)==329
    actual=np.array([x[j] for j in c.ids],dtype=float)
    expected=c.per_file(T)
    assert max(abs(actual-expected))<1e-8
    assert np.allclose(actual.sum(),expected.sum(),atol=1e-7,rtol=0)
    print("all",len(x),"file margins match at 1e-8, sum",f"{actual.sum():.6f}")
    assert (actual.sum()>=0)==(c.limit()>=T)
    totals=[]
    for block in sorted(set(p.block)):
        chosen=p.block!=block
        total=sum(x[j] for j in set(p.file[chosen]))
        d=Choices(p.y[chosen],o[chosen],f[chosen],p.file[chosen])
        assert (total>=0)==(d.limit()>=T)
        totals.append(total)
    print("deletion decisions verified",len(totals),"reach",sum(t>=0 for t in totals))


if __name__=="__main__":
    main()
