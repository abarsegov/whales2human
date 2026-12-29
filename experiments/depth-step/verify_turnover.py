"""Compare independent exact-count and greedy certificates. Rebuild selected examples."""
import sys
from pathlib import Path
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from count_dp import minimum, synthetic
from turnover import optimum, locked, MODES, subset
from roster import tables, assemble, sample


def check(d,t,mode):
    k,x,y,w=optimum(d,t,mode)
    n,a,b=minimum(d.h,d.p,d.y,d.file,t,mode)
    assert n==k,(mode,t,n,k)
    for u,v in ((x,a),(y,b)):
        if u is None:
            assert v is None
        else:
            assert abs(u-v)<1e-5,(mode,t,u,v)
    return n,w


def main():
    assert synthetic()
    d=locked()
    print("DP synthetic checks passed")
    cases=sample(assemble(tables())[0],1,False,False)
    for t in (0.,0.05):
        for mode in MODES:
            k,w=check(d,t,mode)
            print("verified",t,mode,k)
            if mode=="all":
                chosen,values=w
                print("example only, row order file minute B H P supplied")
                for i in chosen:
                    r=cases[i]
                    assert r["y"] is None and d.names[d.file[i]]==r["rec"]+"/"+r["file"]
                    print(int(i),d.names[d.file[i]],r["m"],r["b"],f"{d.h[i]:.4f}",f"{d.p[i]:.4f}",values[i])
    for block in sorted(set(d.block)):
        a=subset(d,d.block!=block)
        for t in (0.,0.05):
            check(a,t,"all")
    print("DP confirms all 8 main decisions and 54 block checks")


if __name__=="__main__":
    main()
