"""Check score changes within #1000 dates and matched elapsed risk times."""
from collections import defaultdict
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
from itertools import combinations
from math import log
from pathlib import Path
import sys

import numpy as np
from scipy.special import expit, logsumexp

sys.path.insert(0,str(Path(__file__).resolve().parent))
import early_risk as risk


def conditional(z,y):
    # Return log Pr(observed subset | k) and log Pr(k).
    k = int(y.sum())
    dp = np.full(k+1,-np.inf)
    dp[0] = 0.
    for u in z:
        dp[1:] = np.logaddexp(dp[1:],dp[:-1]+u)
    mass = dp[k]
    if len(z)<=8:
        brute = logsumexp([sum(x) for x in combinations(z,k)])
        assert abs(brute-mass)<1e-9
    ll = float(z[y].sum()-mass)
    # Separately convolve Bernoulli probabilities, also for singleton groups.
    dist = np.array([1.])
    for p in expit(z):
        dist = np.convolve(dist,[1-p,p])
    assert abs(dist.sum()-1)<1e-10
    count = log(dist[k])
    assert abs(ll+count-(z[y].sum()-np.logaddexp(0,z).sum()))<1e-8
    return ll,count


def split(z,f,y,boost,age):
    groups = defaultdict(list)
    for i,t in enumerate(age):
        groups[t].append(i)
    value = np.zeros(2)
    support = np.zeros(4,dtype=int)
    for ix in groups.values():
        r,u,a = z[ix],y[ix],f[ix]
        change = np.subtract(conditional(r+a*boost,u),conditional(r,u))
        if u.all() or not u.any() or a.all() or not a.any():
            assert abs(change[0])<1e-8
        else:
            support += [1,len(ix),u.sum(),(u&a).sum()]
        value += change
    return value,support


def logits(fit,steps):
    mean,sd,beta,_ = fit
    x = np.array([s.history[:len(mean)] for s in steps])
    return beta[0]+((x-mean)/sd) @ beta[1:]


def logscore(z,y):
    return z[y].sum()-np.logaddexp(0,z).sum()


def compare(steps,a,b):
    f = np.array([s.cues for s in steps],bool)
    y = np.array([s.event for s in steps],bool)
    age = np.expm1([s.history[0] for s in steps])*5
    assert max(abs(age-np.rint(age)))<1e-8
    age = np.rint(age).astype(int)
    assert len({(s.pause,k) for s,k in zip(steps,age)})==len(steps)
    n = len({s.pause for s in steps})
    z0,z1 = [logits(m,steps) for m in (a,b)]
    g00,g01,g10,g11 = [(logscore(z+v*f,y)-logscore(z,y))/n
                       for z in [z0,z1] for v in [a[3],b[3]]]
    base = (logscore(z1,y)-logscore(z0,y))/n
    both = (logscore(z1+b[3]*f,y)-logscore(z0+a[3]*f,y))/n
    hist = ((g10-g00)+(g11-g01))/2
    inc = ((g01-g00)+(g11-g10))/2
    assert abs(hist+inc-(g11-g00))<1e-9 and abs(hist+inc-(both-base))<1e-9
    old,s = split(z0,f,y,a[3],age)
    new,t = split(z1,f,y,b[3],age)
    assert (s==t).all()
    assert abs(old.sum()/n-g00)<1e-8 and abs(new.sum()/n-g11)<1e-8
    return s,np.r_[g00,g01,g10,g11,base,both,hist,inc,old/n,new/n,(new-old)/n]


def run(folder,*paths):
    for name,h in risk.ew.PIN.items():
        if sha256((folder/name).read_bytes()).hexdigest()!=h:
            raise ValueError(name)
    sys.path.insert(0,str(folder.resolve()))
    import join_advance as m
    import join_may as may
    with redirect_stdout(StringIO()):
        data = risk.build(m,may,risk.ew.Inputs(*paths))
    for i,(panel,dates) in enumerate(risk.ew.ORIGINAL.items()):
        rows,counts = [],[]
        size = 10 if panel=="may" else 13
        print("day groups steps hits cued_hits g00 g01 g10 g11 base_change cued_change history increment old_alloc old_count new_alloc new_count delta_alloc delta_count")
        for d,_,_ in dates:
            old,new = [risk.fit(m,[s for j in m.DEV if j!=d for s in data[q][j]],size)
                       for q in ("old","all")]
            ct,row = compare(data["all"][d],old,new)
            counts.append(ct)
            rows.append(row)
            print(d,*ct,*(f"{x:+.8f}" for x in row))
        means = np.mean(rows,axis=0)
        np.testing.assert_allclose(means[[0,3]],[(.00268122,.00858364),(.01460724,.01809696),
                                                (.02894597,.03975964)][i],rtol=0,atol=1e-8)
        alloc = np.array(rows)[:,10]
        drop = (alloc.sum()-alloc)/(len(rows)-1)
        print("PANEL",panel,*np.sum(counts,axis=0),*(f"{x:+.8f}" for x in means),
              "refit_alloc_omit",f"{min(drop):+.8f}",f"{max(drop):+.8f}",flush=True)


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
