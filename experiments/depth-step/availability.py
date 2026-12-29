"""Frozen logistic forecasts of whether the next-minute depth is measured."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from available_inputs import locked
from hidden_inputs import weights


def sigmoid(z):
    return np.exp(-np.logaddexp(0.,-z))


class Logistic:
    def __init__(self,x,files):
        self.w=weights(files)
        self.keep=np.ptp(x,axis=0)>0
        self.mean=self.w @ x[:,self.keep]
        self.sd=np.sqrt(self.w @ (x[:,self.keep]-self.mean)**2)
        self.z=self.matrix(x)
        self.penalty=np.r_[0.,np.repeat(.01,self.z.shape[1]-1)]

    def matrix(self,x):
        return np.column_stack([np.ones(len(x)),(x[:,self.keep]-self.mean)/self.sd])

    def fit(self,y):
        z,w=self.z,self.w
        def risk(c):
            v=z @ c
            return w @ (np.logaddexp(0.,v)-y*v)+.5*self.penalty @ (c*c)
        b=np.zeros(z.shape[1])
        for _ in range(60):
            p=sigmoid(z @ b)
            grad=z.T @ (w*(p-y))+self.penalty*b
            if max(abs(grad))<1e-11:
                return b
            h=z.T @ ((w*p*(1-p))[:,None]*z)+np.diag(self.penalty)
            direction=np.linalg.solve(h,grad)
            step=1.
            while risk(b-step*direction)>risk(b)+1e-15:
                step*=.5
                if step<1e-9:
                    raise ArithmeticError("line search")
            b-=step*direction
        raise ArithmeticError("iteration limit")


def forecast(train,test,hidden=False):
    x,u=train.x,test.x
    if hidden:
        x,u=[np.column_stack([z[:,:9],z[:,-1]]) for z in (x,u)]
    models=[Logistic(z,train.files) for z in (x[:,:-1],x)]
    beta=[m.fit(train.y) for m in models]
    own,aug=[m.matrix(q) @ b for m,q,b in zip(models,(u[:,:-1],u),beta)]
    assert models[1].keep[-1]
    slope=beta[1][-1]/models[1].sd[-1]
    return own,aug,slope


def compare(y,files,a,b):
    w=weights(files)
    values=[w @ (y-sigmoid(z))**2 for z in (a,b)]
    log=[w @ (np.logaddexp(0.,z)-y*z) for z in (a,b)]
    return *values,values[0]-values[1],*log


def fmt(values):
    return " ".join(f"{v:+.9f}" for v in values)


def checks(test,a,b):
    z=(test.y-sigmoid(a))**2-(test.y-sigmoid(b))**2
    blocks=[]
    for d in sorted(set(test.block)):
        m=test.block==d
        n=len(set(test.files[m]))
        blocks.append([n,n*(weights(test.files[m]) @ z[m])])
    counts=np.array(blocks)
    assert len(counts)==27 and counts[:,0].sum()==470
    rng=np.random.Generator(np.random.PCG64(3804784))
    draw=counts[rng.integers(len(counts),size=(20000,len(counts)))].sum(axis=1)
    low,high=np.quantile(draw[:,1]/draw[:,0],[.025,.975])
    left=counts.sum(axis=0)-counts
    values=left[:,1]/left[:,0]
    print("gain interval and deletion range",fmt([low,high,min(values),max(values)]))
    return low>0 and min(values)>0

def main():
    train,test=locked()
    y,g=test.y,test.files
    rate=weights(train.files) @ train.y
    print("earlier frequency and later Brier",fmt([rate,weights(g) @ (y-rate)**2]))
    a,b,s=forecast(train,test)
    print("group n files BrierO BrierA gain logO logA")
    def show(name,mask,m=a,n=b):
        rec=g[mask]
        vals=compare(y[mask],rec,m[mask],n[mask])
        print(name,int(mask.sum()),len(set(rec)),fmt(vals))
        return vals[2]
    mask=np.ones(len(y),bool)
    gain=show("all",mask)
    ok=checks(test,a,b)
    print("primary pass",bool(ok and gain>=.005))
    print("equal rows gain",fmt([np.mean((y-sigmoid(a))**2-(y-sigmoid(b))**2)]))
    for group in (test.rec,test.status):
        for z in sorted(set(group)):
            show(z,group==z)
    new=np.isfinite(test.lag)
    lag=b+s*(test.lag-test.x[:,-1])
    show("earlier-v-current",new,lag,b)
    c,d,t=forecast(train,test,True)
    show("hidden",mask,c,d)
    print("logit slopes per m, primary and hidden",fmt([s,t]))


if __name__=="__main__":
    main()
