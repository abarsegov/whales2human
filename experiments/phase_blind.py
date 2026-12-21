"""Can a training-only delay replace the observed separation? See phase-blind-plan.md."""
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace
import runpy
import sys

import numpy as np
from scipy.special import logsumexp

path = Path(__file__).with_name("paired_phase.py")
if sha256(path.read_bytes()).hexdigest()!="6036ad25726544e162448e33aa437860c660820672edd578484de1b3436bb84a":
    raise ValueError(path)
api = SimpleNamespace(**runpy.run_path(str(path)))


def blind(w):
    x = list(w["x"])
    x[4] = 0.
    return dict(w,x=x)


def scores(w,V,g,rates,hist,mean):
    shifts = [0,abs(w["dt"]),mean,*hist]
    # Integrated intensity is linear within each quarter, including
    # the flat-rate extensions at either end. Keep exact bin lookup.
    rate = np.exp(rates)
    cum = np.r_[0.,np.cumsum(rate[:-1])/4]
    def integral(t):
        ticks = [t+g-h for h in shifts]
        j = np.array([api.index(q,V) for q in ticks])
        rem = np.array([(q-int(k)*(V//4))/V for q,k in zip(ticks,j)])
        return j,cum[j]+rem*rate[j]
    _,left = integral(w["l"])
    event,right = integral(w["r"])
    lograte = rates[event]*float(w["hit"])
    cost = right-left
    assert min(cost)>0
    val = lograte-cost
    for j in [0,1,2,3,-1]:
        ref = api.independent(w,V,shifts[j]-g,rates)
        assert abs(ref-val[j])<1e-10
    mix = logsumexp(val[3:])-np.log(len(hist))
    assert mix>=np.mean(val[3:])-1e-10
    return np.array([val[1]-val[0],val[2]-val[0],mix-val[0],
                     lograte[1]-lograte[0],cost[0]-cost[1],
                     lograte[2]-lograte[0],cost[0]-cost[2]])


def run(*paths):
    data,V,jack = api.sample(*paths)
    train = [blind(w) for w in data if w["day"]<=api.DATE]
    test = [blind(w) for w in data if w["day"]>api.DATE and w["m"]==1]
    assert len(train)==808 and len(test)==137 and sum(w["hit"] for w in test)==119
    day = np.array([w["day"] for w in test])
    src = np.array([w["src"] for w in test])
    dates = np.unique(day)
    def avg(arr,mask=None):
        if mask is None:
            mask = np.ones(len(day),bool)
        return np.mean([arr[mask&(day==d)].mean(0) for d in np.unique(day[mask])],axis=0)
    print("gains vs zero: actual, mean, mixture, actual rate/area, mean rate/area")
    for drop in [False,True]:
        tr = [w for w in train if not drop or w["day"]!="2015-03-02"]
        hist = [abs(w["dt"]) for w in tr if w["m"]==1]
        mean = round(Fraction(sum(hist),len(hist)))
        print("omit March 2",drop,"training pairs",len(hist),"mean delay s",mean/V)
        allscores = []
        for j in range(4):
            g = j*V//16
            f = api.fit([dict(w,l=w["l"]+g,r=w["r"]+g) for w in tr],V)
            x = np.array([scores(w,V,g,f(w),hist,mean) for w in test])
            np.testing.assert_allclose(x[:,0],x[:,3]+x[:,4],atol=1e-10)
            np.testing.assert_allclose(x[:,1],x[:,5]+x[:,6],atol=1e-10)
            allscores.append(x)
            print("grid",j,avg(x).round(7))
        v = np.mean(allscores,axis=0)
        centre = avg(v)
        gains = v[:,0,None]-v[:,1:3]
        print("overall",centre.round(7),"actual advantages",avg(gains).round(7))
        if drop:
            checks.append(avg(gains)[1]>0)
            continue
        groups = [avg(v,src==s) for s in ["S19A","S04"]]
        print("S19A and S04",np.array(groups)[:,:3].round(7))
        bydate = np.array([avg(gains,day==d) for d in dates])
        omit = np.array([avg(gains,day!=d) for d in dates])
        print("actual beats mean/mixture on dates",sum(bydate>0),"of",len(dates))
        print("omission min",omit.min(0).round(7),"max",omit.max(0).round(7),
              "mixture interval",np.round(jack(omit[:,1],avg(gains)[1]),7))
        checks = [centre[0]>0,min(avg(gains))>=.005,
                  all(t[0]>max(t[1:3]) for t in groups),omit.min()>0]
    print("criteria",np.array(checks),"timing survives",all(checks))


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
