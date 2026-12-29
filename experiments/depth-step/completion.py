"""Exact sensitivity of a fixed pair of continuous forecasts to missing outcomes."""
import math
import sys
from pathlib import Path
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from completion_inputs import HERE, forecasts, signature

T = 0.05


class Problem:
    def __init__(self,base,actual,own,full,weight,file):
        self.w=weight/weight.sum()
        self.base,self.actual,self.o,self.f=base,actual,own,full
        k=np.isfinite(actual)
        self.blank=~k
        self.file=file[~k]
        self.v=self.w[~k]
        self.lower=-base[~k]-own[~k]
        self.d=(full-own)[~k]
        self.B=self.w[k] @ (actual[k]-own[k])**2
        self.G=self.B-self.w[k] @ (actual[k]-full[k])**2
        self.Q=self.norm2(self.d)
        self.c=self.G-self.Q
        assert self.B>0 and self.Q>0

    def norm2(self,x):
        return self.v @ (x*x)

    def score(self,r):
        target=self.actual.copy()
        target[self.blank]=self.o[self.blank]+r
        original=self.w @ (target-self.o)**2
        extra=self.w @ (target-self.f)**2
        return 1-extra/original

    def project(self,kind):
        if kind=="free":
            return self.d
        g=self.file if kind=="file" else np.zeros(len(self.d),dtype=int)
        _,index=np.unique(g,return_inverse=True)
        group=np.bincount(index,self.v*self.d)/np.bincount(index,self.v)
        p=group[index]
        assert abs(self.v @ (p*(self.d-p)))<1e-9
        return p

    def endpoints(self,kind="free"):
        h=self.project(kind)
        P=self.norm2(h)
        assert P>0
        a=math.hypot(self.c,2*math.sqrt(self.B*P))
        wide=(self.c+math.copysign(a,self.c))/(2*self.B)
        out=sorted((wide,-P/(wide*self.B)))
        for t in out:
            assert abs(self.score(h/t)-t)<1e-10
        return tuple(out)

    def physical(self):
        ans=[]
        for edge in self.endpoints():
            def residual(t):
                return np.maximum(self.lower,self.d/t)
            def objective(t):
                r=residual(t)
                return self.c-t*self.B+self.v @ (r*(2*self.d-t*r))
            if np.all(self.d/edge>=self.lower):
                ans.append(edge)
                continue
            # Each support function is strictly decreasing. At zero the
            # required sign follows from at least one free favorable direction.
            if edge>0:
                assert np.any(self.d>0) or self.c+2*self.v @ (self.d*self.lower)>0
            else:
                assert np.any(self.d<0) or self.c+2*self.v @ (self.d*self.lower)<0
            l,h=sorted((0.,edge))
            for _ in range(90):
                t=(l+h)/2
                if objective(t)>0:
                    l=t
                else:
                    h=t
            assert abs(self.score(residual(t))-t)<1e-10
            ans.append(t)
        return tuple(ans)

    def margin(self,t):
        assert t>0
        return self.c-t*self.B+self.Q/t

    def cost(self,t):
        # Shortest distance to the score level from the zero residual vector.
        length=math.sqrt(self.Q)
        if t==0:
            a=-self.c/(2*length)
        elif self.c>=t*self.B:
            return 0.
        elif self.margin(t)<-1e-11:
            return math.inf
        else:
            a=(t*self.B-self.c)/(length+math.sqrt(max(0.,t*self.margin(t))))
        assert abs(self.score(a*self.d/length)-t)<1e-10
        return abs(a)/math.sqrt(self.v.sum())


def problem(p,o,f,mask=None,equal=False):
    if mask is None:
        mask=np.ones(len(o),dtype=bool)
    weights=np.ones(len(o)) if equal else p.w
    return Problem(p.x[mask,0],p.y[mask],o[mask],f[mask],weights[mask],p.file[mask])


def calculate(p,o,f):
    a=problem(p,o,f)
    out={key:a.endpoints(key) for key in ("free","file","global")}
    out["nonnegative"]=a.physical()
    out["equal"]=problem(p,o,f,equal=True).endpoints()
    for outer,inner in (("free","file"),("free","nonnegative"),("file","global")):
        l,h=out[outer]
        assert l-1e-11<=out[inner][0]<=out[inner][1]<=h+1e-11
    return a,out


def synthetic():
    x=T/math.sqrt(1-T)
    a=Problem(np.zeros(2),np.array([1.,np.nan]),np.zeros(2),
              np.array([0.,x]),np.ones(2),np.array([1,1]))
    assert abs(a.endpoints()[1]-T)<1e-12
    assert abs(a.margin(T))<1e-12
    assert abs(a.physical()[0]+x*x)<1e-12 and a.physical()[0]>a.endpoints()[0]
    b=Problem(np.zeros(4),np.array([2.,np.nan,np.nan,np.nan]),np.zeros(4),
              np.array([0.,-1.,3.,2.]),np.array([1.,1.,3.,1.]),np.array([5,5,5,6]))
    assert np.allclose(b.project("file"),[2,2,2])
    assert b.endpoints()[1]>b.endpoints("file")[1]
    assert b.physical()[1]<b.endpoints()[1]

def fixed(xs):
    return " ".join(f"{v:+.10f}" for v in xs)


def main():
    synthetic()
    print("synthetic checks passed")
    _,p,o,f,k=forecasts()
    assert "predictions "+signature(p,o,f) in (HERE/"completion_inputs.txt").read_text().splitlines()
    a,out=calculate(p,o,f)
    print("observed B G, missing Q, intercept G-Q",fixed([a.B,a.G,a.Q,a.c]))
    print("B and G use all-issuance weights, conditional ratio",fixed([a.G/a.B]))
    print("zero residual and unchanged depth",fixed([a.score(np.zeros_like(a.d)),a.score(-o[~k])]))
    print("limits on fractional saving, low high")
    for key,interval in out.items():
        print(key,fixed(interval))
    for t in out["free"]:
        r=a.d/t
        print("witness",fixed([t]),"negative depths",int(np.sum(r<a.lower)),
              "residual RMS",fixed([math.sqrt(a.norm2(r)/a.v.sum())]))
    print("5 percent maximum margin m2",fixed([a.margin(T)]))
    print("minimum missing residual RMS to tie and to reach 5 percent",fixed([a.cost(0),a.cost(T)]))
    print("omit n files low high reaches5pct")
    blocks=sorted(set(p.block))
    assert len(blocks)==23
    upper=[]
    for day in blocks:
        q=p.block!=day
        lo,hi=problem(p,o,f,q).endpoints()
        upper.append(hi)
        print(day,int(q.sum()),len(set(p.file[q])),fixed([lo,hi]),int(hi>=T))
    print("deletions upper range",fixed([min(upper),max(upper)]),
          "reach",sum(x>=T for x in upper),"of",len(blocks))
    print("five percent reachable",out["free"][1]>=T,
          "all omissions below",max(upper)<T)


if __name__=="__main__":
    main()
