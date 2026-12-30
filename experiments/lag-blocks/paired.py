"""Within-block diagnostics. earlier_found includes ambiguous matches."""
from collections import defaultdict
from fractions import Fraction as F
from math import comb, isclose

import numpy as np
from inputs import Trial, verified
from fl73_exact import exact


def mean(xs):
    xs = list(xs)
    return sum(xs, F(0)) / len(xs)


def pp(x):
    return f"{float(100*x):+.4f}"


def features(t):
    a, b, p = t.first, t.second, t.pair
    return a, b, p, (1-a)*(1-b), (1-a)*b, a*(1-b), a*b-p


def contrast(block, ref=False, full=False):
    # Include a rounded 3.0000 with the last bin as in recovery.
    left, right = [], []
    for row in block:
        lag = row.full if full else row.lag
        if ref and lag < 1:
            continue
        (left if lag < (2 if ref else 1) else right).append(row)
    if not left or not right:
        return None
    ab = [tuple(map(mean, zip(*(features(t) for t in side), strict=True))) for side in (left,right)]
    diff = tuple((v-u)*(1 if j < 3 else -1) for j,(u,v) in enumerate(zip(*ab, strict=True)))
    assert diff[2] == sum(diff[3:])
    assert diff[0] == diff[3]+diff[4] and diff[1] == diff[3]+diff[5]
    h = sum(t.first for t in left)
    k = sum(t.first for t in right)
    triple = (len(left), h+k, h)
    wins = (len(left)-h)*k
    losses = h*(len(right)-k)
    assert diff[0] == F(wins-losses, len(left)*len(right))
    return block[0].group, ab, diff, triple, wins, losses


def summarize(blocks, ref=False, full=False):
    kept = [d for block in blocks if (d := contrast(block, ref, full)) is not None]
    groups = defaultdict(list)
    for e, _, d, *_ in kept:
        groups[e].append(d[0])
    delta = tuple(map(mean, zip(*(r[2] for r in kept), strict=True)))
    assert delta[2] == sum(delta[3:])
    equal = mean(mean(g) for g in groups.values())
    leave = [(mean(r[2][0] for r in kept if r[0] != e), e) for e in groups]
    return kept, groups, delta, equal, leave


def describe(stats, total, detail=False):
    kept, groups, delta, equal, leave = stats
    print("mixed/total groups", len(kept), total, len(groups))
    print("rates first second pair, percent")
    for k, label in enumerate(("earlier placement","later placement")):
        print(label, *(pp(mean(r[1][k][j] for r in kept)) for j in range(3)))
    print("later minus earlier first second pair, pp", *map(pp,delta[:3]))
    print("earlier minus later neither first-only-missing second-only-missing unresolved, pp", *map(pp,delta[3:]))
    print("first contrast positive zero negative", *(sum((r[2][0]>0)-(r[2][0]<0)==s for r in kept) for s in (1,0,-1)))
    print("blocks with any gain, any loss, both", *(sum(bool(f(r)) for r in kept)
          for f in (lambda r:r[4], lambda r:r[5], lambda r:r[4] and r[5])))
    print("first equal encounter, min without ID, max without ID", pp(equal),pp(min(leave)[0]),min(leave)[1],
          pp(max(leave)[0]),max(leave)[1])
    if detail:
        print("encounter mixed first-difference-pp without-this-encounter-pp")
        for e in sorted(groups):
            print(e, len(groups[e]), pp(mean(groups[e])), pp(next(v for v,k in leave if k==e)))


def dist(n,m,t):
    # Integer twelfths under the sharp null with fixed early count.
    def step(h):
        d = 12*(F(m-h,5-n)-F(h,n))
        assert d.denominator == 1
        return int(d)
    weights = {step(h):F(comb(m,h)*comb(5-m,n-h),comb(5,n))
               for h in range(max(0,m+n-5),min(m,n)+1)}
    assert sum(weights.values()) == 1 and sum(s*p for s,p in weights.items()) == 0
    return step(t), weights


def convolve(triples):
    observed = lo = 0
    pmf = np.ones(1)
    for n,m,t in triples:
        d, law = dist(n,m,t)
        observed += d
        floor = min(law)
        lo += floor
        if len(law) == 1:
            continue
        a = np.zeros(1+max(law)-floor)
        for v,p in law.items():
            a[v-floor] = float(p)
        pmf = np.convolve(pmf,a)
    assert abs(pmf.sum()-1) < 1e-11 and lo <= observed < lo+len(pmf)
    return observed, float(pmf[observed-lo:].sum())


def selftest():
    cases = 0
    for n in range(1,5):
        for m in range(6):
            for t in range(max(0,m+n-5), min(m,n)+1):
                score, prob = convolve([(n,m,t)])
                s,num,den = exact([(n,m,t)])
                assert s == score and isclose(prob,num/den,abs_tol=1e-14)
                cases += 1
    assert convolve([(2,5,2)]*3) == (0,1)
    assert isclose(convolve([(1,4,0)]*3)[1],1/125)
    make = lambda t, a, b, p: Trial(7,t,t,a,b,p)
    block = (make(.1,0,0,0),make(.2,1,1,0),make(.3,0,1,0),make(.4,1,0,0),make(2,1,1,1))
    assert contrast(block)[2] == (F(1,2),F(1,2),1,*([F(1,4)]*4))
    assert contrast(block,True) is None and contrast(block[:1]*5) is None
    print("tests matched all",cases,"feasible triplets and synthetic cases")


def panel(name, blocks, primary):
    print(name)
    stats = summarize(blocks)
    kept, groups, delta, equal, leave = stats
    assert len(groups) == len({b[0].group for b in blocks})
    describe(stats, len(blocks), True)
    raw = summarize(blocks, full=True)
    print("first at full precision pp", pp(raw[2][0]))
    all_t = [t for block in blocks for t in block]
    hits = mean((F(3,2) if t.lag>=1 else -3)*t.first for t in all_t)
    failures = mean((-F(3,2) if t.lag>=1 else 3)*(1-t.first) for t in all_t)
    print("all-block estimates pp from hits and failures",pp(hits),pp(failures))
    if primary:
        triples = [r[3] for r in kept]
        obs, p = convolve(triples)
        s,num,den = exact(triples)
        assert s == obs == 12*len(triples)*delta[0] and 0 < num <= den
        assert isclose(p,num/den,rel_tol=1e-10,abs_tol=0)
        print("twelfths, independent inclusive tails",obs,f"{p:.12g}",f"{num/den:.12g}")
        print("margin, every deletion, encounter mean, diagnostic",
              delta[0]>=F(3,100),min(leave)[0]>0,equal>0,100*num<=den)
    print("reference seconds only")
    describe(summarize(blocks, ref=True), len(blocks))


if __name__ == "__main__":
    selftest()
    data = verified()
    for name, blocks in data.items():
        panel(name, blocks, name=="plants-near.csv.gz")
