"""FL36b. Exact subset envelope under equal file weights after partial recovery."""
from itertools import product
import sys
from pathlib import Path
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from completion import T, Problem, forecasts, signature, HERE, fixed


class Choices:
    def __init__(self,actual,o,f,file):
        self.actual,self.o,self.f,self.file=actual,o,f,file
        self.d=f-o
        self.options=[]
        self.starts=[]
        self.ids=[]
        self.missing=[]
        self.known=np.isfinite(actual)
        for j in sorted(set(file)):
            rows=np.flatnonzero(file==j)
            known=rows[self.known[rows]]
            unknown=rows[~self.known[rows]]
            self.ids.append(j)
            self.starts.append(len(self.options))
            loss=(actual[known]-o[known])**2
            best=loss-(actual[known]-f[known])**2
            # For 0<t<=1 maximize and for t<0 minimize. Both favor
            # largest squared differences within any fixed size.
            order=unknown[np.argsort(-self.d[unknown]**2,kind="stable")]
            self.missing.append(order)
            for k,ss in enumerate(np.r_[0.,np.cumsum(self.d[order]**2)]):
                n=max(1,len(known)+k)
                self.options.append((loss.sum()/n,best.sum()/n,ss/n))
        self.loss,self.gain,self.delta=np.array(self.options).T
        self.ids=np.array(self.ids)
        self.starts=np.array(self.starts)
        assert self.loss.sum()>0 and np.isfinite(self.loss).all()

    def values(self,t):
        return self.gain-t*self.loss+(1/t-1)*self.delta

    def per_file(self,t):
        op=np.maximum if t>0 else np.minimum
        return op.reduceat(self.values(t),self.starts)

    def limit(self,positive=True):
        if positive:
            l,h=0.,1.
        else:
            l,h=-1.,0.
            while self.per_file(l).sum()<0:
                l*=2
        for _ in range(70):
            t=(l+h)/2
            if self.per_file(t).sum()>0:
                l=t
            else:
                h=t
        t=(l+h)/2
        assert abs(self.per_file(t).sum())<1e-6
        return t

    def witness(self,t):
        select=self.known.copy()
        vals=self.values(t)
        pick=np.argmax if t>0 else np.argmin
        for start,end,order in zip(self.starts,np.r_[self.starts[1:],len(vals)],self.missing,strict=True):
            count=int(pick(vals[start:end]))
            select[order[:count]]=True
        new=select & ~self.known
        y=self.actual.copy()
        y[new]=self.o[new]+self.d[new]/t
        gain,own=[],[]
        for j in self.ids:
            q=select & (self.file==j)
            if q.any():
                a=np.mean((y[q]-self.o[q])**2)
                own.append(a)
                gain.append(a-np.mean((y[q]-self.f[q])**2))
        score=sum(gain)/sum(own)
        assert abs(score-t)<1e-8
        return score,int(new.sum()),len(own),new,y


def clipped_at_target(p,o,f):
    known=np.isfinite(p.y)
    y=np.where(known,p.y,np.maximum(-p.x[:,0],o+(f-o)/T))
    val=(1-T)*(y-o)**2-(y-f)**2
    chosen=known.copy()
    for j in sorted(set(p.file)):
        q=p.file==j
        optional=np.flatnonzero(q & ~known)
        ranked=optional[np.argsort(-val[optional],kind="stable")]
        total=val[q & known].sum()+np.r_[0.,np.cumsum(val[ranked])]
        n=np.count_nonzero(q & known)+np.arange(len(total))
        chosen[ranked[:int(np.argmax(total/np.maximum(n,1)))]]=True
    files=set(p.file[chosen])
    masks=[chosen & (p.file==j) for j in sorted(files)]
    a,b=([np.mean((y[m]-pred[m])**2) for m in masks] for pred in (o,f))
    return chosen.sum()-known.sum(),len(files),1-sum(b)/sum(a)


def synthetic():
    y=np.array([1.,-2.,np.nan,np.nan,2.,np.nan,np.nan,np.nan])
    o=np.zeros(8)
    f=np.array([-.5,0.,2.,.2,1.,1.5,.1,2.])
    ids=np.array([0,0,0,0,1,1,2,2])
    c=Choices(y,o,f,ids)
    limits=[]
    for mask in product((False,True),repeat=5):
        take=c.known.copy()
        take[~c.known]=mask
        w=np.array([1./sum(ids[take]==v) for v in ids[take]])
        if not any(mask):
            r=1-w @ (y[take]-f[take])**2/(w @ y[take]**2)
            limits.append((r,r))
        else:
            limits.append(Problem(o[take],y[take],o[take],f[take],w,ids[take]).endpoints())
    lo,hi=c.limit(False),c.limit(True)
    assert abs(lo-min(t[0] for t in limits))<1e-10
    assert abs(hi-max(t[1] for t in limits))<1e-10
    c.witness(lo)
    c.witness(hi)
    print("32 synthetic subsets and both endpoints checked")


def main():
    synthetic()
    _,p,o,f,k=forecasts()
    assert "predictions "+signature(p,o,f) in (HERE/"completion_inputs.txt").read_text().splitlines()
    c=Choices(p.y,o,f,p.file)
    print("all measured rows retained",k.sum(),"optional rows",(~k).sum())
    print("fraction limit recovered files negative implied depths")
    for side in (False,True):
        t=c.limit(side)
        score,n,size,m,y=c.witness(t)
        print("high" if side else "low",fixed([score]),n,size,np.sum(p.x[m,0]+y[m]<0))
    val=c.per_file(T).sum()
    print("maximum summed file margin at 5 percent",fixed([val]))
    assert (val>=0)==(t>=T)
    if t>=T:
        found,size,rate=clipped_at_target(p,o,f)
        print("nonnegative at target",found,size,fixed([rate]),rate>=T)
    best=[]
    for block in sorted(set(p.block)):
        z=p.block!=block
        q=Choices(p.y[z],o[z],f[z],p.file[z])
        hit=q.limit()
        score,n,size,_,_=q.witness(hit)
        print("omit",block,fixed([score]),n,size,int(hit>=T))
        best.append(hit)
    print("deletion range",fixed([min(best),max(best)]),"reach",sum(x>=T for x in best),"of",len(best))


if __name__=="__main__":
    main()
