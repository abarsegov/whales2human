"""Second computation of historical forecasts using augmented least squares and pattern counts."""
from collections import Counter
from math import exp, log, log1p, sqrt
from pathlib import Path
import sys
import numpy as np
from inputs import PAIRS,P,load_data,roster


def fit(early, field):
    x = np.array([r.both for r in early],dtype=float)
    y = np.array([getattr(r,field) for r in early])
    means = np.average(x,0)
    spread = np.sqrt(np.mean((x-means)**2,0))
    spread[spread<1e-10] = 1
    z = np.column_stack((np.ones(len(y)),(x-means)/spread))
    p = z.shape[1]
    root = sqrt(10)*np.eye(p)[1:]
    w = np.zeros(p)
    for step in range(100):
        eta = z@w
        mu = 1/(1+np.exp(-eta))
        sd = np.sqrt(mu*(1-mu))
        lhs = np.vstack((z*sd[:,None],root))
        rhs = np.r_[sd*eta+(y-mu)/sd,np.zeros(p-1)]
        new = np.linalg.lstsq(lhs,rhs,rcond=None)[0]
        change = max(abs(new-w))
        w = new
        if change<1e-11:
            break
    else:
        raise ArithmeticError("fit")
    mu = 1/(1+np.exp(-z@w))
    assert max(abs(z.T@(mu-y)+root.T@root@w))<1e-7
    return lambda vec: float(w[0]+np.dot((np.asarray(vec)-means)/spread,w[1:]))


def alternatives(tags,rows):
    # Here cyclic shifts go right. Determine whether they can change any
    # two-mark screen by checking only potential targets after edited bins.
    a,b = tags[rows[0].a],tags[rows[0].b]
    ids = {v:i for i,v in enumerate(a.row)}
    actual = {ids[r.ra] for r in rows}
    allowed = {}
    for run in sorted(actual):
        if run-1 in actual:
            continue
        stop = run+1
        while stop in actual:
            stop += 1
        at_risk = []
        for k in range(run+1,min(stop+2,len(a.t)-1)):
            if P["history"](a,k+1) is None:
                continue
            i = int(np.searchsorted(b.t,a.t[k]+900))
            if i>=len(b.t) or b.t[i]>=a.t[k]+1500:
                continue
            past = P["history"](b,i)
            if (past is not None and b.base[i] and np.isfinite(b.mark[i])
                and b.z[i]>=20 and not past[1][-3:].any()):
                at_risk.append(k)
        choices = []
        bits = list(map(int,a.mark[run:stop]))
        for shift in range(len(bits)):
            new = bits[-shift:]+bits[:-shift]
            def bit(k):
                return new[k-run] if run<=k<stop else a.mark[k]
            if all(bool(bit(k-2) or bit(k-1))==(k in actual) for k in at_risk):
                choices.append(new)
        assert choices and choices[0] == bits
        allowed[run,stop] = choices
    for r in rows:
        edge = ids[r.ra]+1
        lo = edge-5
        freq = Counter({tuple(map(int,a.mark[lo:edge])):1})
        for (start,stop),choices in allowed.items():
            if stop<=lo or start>=edge:
                continue
            updated = Counter()
            for pattern,count in freq.items():
                for new in choices:
                    nxt = list(pattern)
                    for pos in range(max(lo,start),min(edge,stop)):
                        nxt[pos-lo] = new[pos-start]
                    updated[tuple(nxt)] += count
            freq = updated
        yield r,freq


def gains(early,tags,test):
    base, propensity = [fit(early,f) for f in ("y","x")]
    def one(features,x,y):
        c = base(features)
        q = 1/(1+exp(-propensity(features)))
        f = c + log(1.5)*(x-q)
        return (log1p(exp(c))-y*c)-(log1p(exp(f))-y*f)
    for g,batch in test.items():
        for tag in PAIRS[g]:
            rows = [r for r in batch if r.a==tag]
            if not rows:
                continue
            for r,freq in alternatives(tags,rows):
                real = one(r.both,r.x,r.y)
                alt = 0.
                for pattern,w in freq.items():
                    new = list(r.both)
                    new[18:22] = pattern[:4]
                    alt += w*one(new,pattern[4],r.y)
                yield (r.ra,r.rb), (real,alt/freq.total())


if __name__ == "__main__":
    from analysis import reproduce, values
    training,_,tags = load_data(Path(sys.argv[1]))
    batch = roster(tags,True)
    ref = dict(gains(training,tags,batch))
    sets = reproduce(training,tags)
    for g in PAIRS:
        x = np.array([ref.pop((r.ra,r.rb)) for r,_,_ in sets[g]])
        primary = values(training,sets[g])[:,[3,6]]
        assert np.max(abs(x-primary)) < 1e-9
        print(g,len(x),"G and rebuilt %.9f %.9f"%tuple(x.mean(axis=0)))
    assert not ref
    print("All primary row gains and rebuilt averages agree within 1e-9.")
