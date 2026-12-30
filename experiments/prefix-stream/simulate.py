"""FL70 synthetic check of conditional sensitivity on the fixed wait design."""
from math import sqrt
import sys

import numpy as np

from build import collect, read_tracks
from score import design, predict, summarize


def standard(v):
    return (v-np.mean(v))/(np.std(v) if np.std(v) >= 1e-12 else 1)


def wilson(k,n):
    z = 1.959963984540054
    q = k/n
    a = 1 + z*z/n
    middle = (q+z*z/(2*n))/a
    half = z*sqrt(q*(1-q)/n + z*z/(4*n*n))/a
    return f"{k}/{n} [{middle-half:.4f},{middle+half:.4f}]"


def main(paths):
    rows,day,group,x,_ = design(collect(read_tracks(paths)),2)
    keys = [(r["tag"],r["rec"],r["key"][0]) for r in rows]
    assert keys == sorted(keys)
    rosters = sorted(set(k[:2] for k in keys))
    index = {r:i for i,r in enumerate(rosters)}
    rec = np.array([index[k[:2]] for k in keys])
    days,di = np.unique(day,return_inverse=True)
    rng = np.random.default_rng(7001)
    base = 1.25 + .25*standard(x[:,12])
    gap = standard(x[:,-1])
    simulations = []
    for _ in range(200):
        noise = (.20*rng.standard_normal(len(days))[di]
                 + .15*rng.standard_normal(len(rosters))[rec]
                 + .70*rng.standard_normal(len(rows)))
        simulations.extend(np.clip(base+noise+k*gap,0,2) for k in (0,.25))
    y = np.stack(simulations,axis=1)
    pred = predict(day,group,x,y,check=False)
    for j in (0,1,398,399):
        assert np.max(abs(predict(day,group,x,y[:,j])-pred[:,:,j])) < 1e-8
    _,_,gain,low,_ = summarize(day,group,(pred-y[:,None,:])**2)
    print("fixed n dates REC",len(rows),len(days),len(rosters))
    print("Wilson 95% for gain >= .02 and positive linked omissions")
    for j,name in enumerate(("null","positive")):
        success = (gain[j::2] >= .02) & (low[j::2] > 0)
        print(name,wilson(sum(success),len(success)),"median gain",f"{np.median(gain[j::2]):+.8f}")


if __name__ == "__main__":
    main(sys.argv[1:])
