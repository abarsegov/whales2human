"""Check the frozen estimator on paired independent Bernoulli simulations."""
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from availability import locked, Logistic, weights, sigmoid, fmt


def main():
    tr,te=locked()
    models=[Logistic(x,tr.files) for x in (tr.x[:,:-1],tr.x)]
    own,full=models
    zz=[m.matrix(x) for m,x in zip(models,(te.x[:,:-1],te.x))]
    logits=np.vstack([own.z,zz[0]]) @ own.fit(tr.y)
    added=np.r_[full.z[:,-1],zz[1][:,-1]]
    w=weights(te.files)
    rng=np.random.Generator(np.random.PCG64(3804785))
    n=len(tr.y)
    runs=[[],[]]
    for j in range(100):
        u=rng.random(len(logits))
        for k in range(2):
            y=(u<sigmoid(logits+k*added)).astype(float)
            loss=[w @ (y[n:]-sigmoid(z @ m.fit(y[:n])))**2 for m,z in zip(models,zz)]
            runs[k].append(loss[0]-loss[1])
    for k,x in enumerate(runs):
        print("injected",k,"median 2.5% 97.5%",fmt(np.quantile(x,[.5,.025,.975])),
              "at least .005",sum(v>=.005 for v in x),"of",len(x))


if __name__=="__main__":
    main()
