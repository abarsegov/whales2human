"""Post-score count comparison. No fitted quantities in the offset reference."""
from fractions import Fraction as F
from itertools import product
from math import exp, log, log1p, prod
from pathlib import Path
import sys
import numpy as np

from inputs import load_data, roster, PAIRS
from controls import prepare
from analysis import values

BETA = log(1.5)


def direct(cases, eta, q):
    def loss(y,z):
        return log1p(exp(z))-y*z
    def gain(r,x):
        return loss(r.y,eta)-loss(r.y,eta+BETA*(x-q))
    return sum(gain(r,r.x)-sum(gain(r,w[-1]) for w in opts)/len(opts)
               for r,_,opts in cases)/len(cases)


def tally(cases):
    n = len(cases)
    seen = sum(r.x*r.y for r,_,_ in cases)
    free = sum(f for r,f,_ in cases if r.y)
    choices = []
    for i,(r,_,opts) in enumerate(cases):
        if not r.y:
            continue
        if i+1<n:
            nxt = cases[i+1][0]
            assert nxt.a != r.a or nxt.t-r.t > 3*600
        choices.append(F(sum(int(w[-1]) for w in opts),len(opts)))
    # The last bit depends only on the rotation of this run. Other runs
    # entering the same five-bin history cancel in the marginal fraction.
    poly = [1]
    for p in choices:
        miss,hit = p.denominator-p.numerator,p.numerator
        poly = [a*miss+b*hit for a,b in zip(poly+[0],[0]+poly)]
    total = sum(poly)
    assert total == prod(p.denominator for p in choices)
    expected = F(sum(i*v for i,v in enumerate(poly)),total)
    assert expected == sum(choices)
    d0 = BETA*float((seen-expected)/n)
    for a,q in [(0.,.5),(-3.,.2)]:
        assert abs(direct(cases,a,q)-d0)<1e-12
    print("  n",n,"returns",len(choices),"movable",sum(0<p<1 for p in choices),
          "fixed ones",choices.count(F(1)),"fixed zeros",choices.count(F(0)))
    print("  observed",seen,"all E %.8f"%free,"eligible E",str(expected),
          "eligible E %.8f"%float(expected),"D0 %.9f"%d0)
    dist = [(F(i,n),v) for i,v in enumerate(poly) if v]
    assert any(i==F(seen,n) for i,_ in dist)
    return F(seen,n),dist,d0,BETA*(seen-free)/n


def compare(table,keys):
    observed = sum(table[g][0] for g in keys)
    up = eq = count = 0
    for outcome in product(*(table[g][1] for g in keys)):
        weight = prod(w for _,w in outcome)
        k = sum(i for i,_ in outcome)
        count += weight
        up += (k>observed)*weight
        eq += (k==observed)*weight
    assert count == prod(sum(v for _,v in table[g][1]) for g in keys)
    assert eq > 0
    means = np.mean([table[g][2:] for g in keys],axis=0)
    d0,unrestricted,early,late = means
    print(" ".join(keys),"D0 %.9f unrestricted %.9f D early %.9f D 2019 %.9f"%tuple(means))
    print("  early residual %.9f late residual %.9f"%(early-d0,late-d0),
          "reference at or above %.8f with ties %.8f"%((up+eq)/count,eq/count))
    return d0,early,late


def main(folder):
    early,_,tags = load_data(folder)
    test = roster(tags,True)
    sets = prepare(tags,test,True)
    table = {}
    for g in PAIRS:
        print("pair",g)
        observed,dist,d0,all_d = tally(sets[g])
        other = [r for h in PAIRS if h!=g for r in test[h]]
        de,dl = [values(training,sets[g])[:,7].mean() for training in (early,other)]
        print("  D early %.9f late %.9f residuals %.9f %.9f"%(de,dl,de-d0,dl-d0))
        table[g] = observed,dist,d0,all_d,de,dl
    d0,de,dl = compare(table,list(PAIRS))
    print("relative error to observed D %.6f%% %.6f%%"%(100*abs(de-d0)/de,100*abs(dl-d0)/dl),
          "within both",all(d>0 and abs(d0-d)<=.1*d for d in (de,dl)))
    for omitted in PAIRS:
        compare(table,[g for g in PAIRS if g!=omitted])
    print("Reference masses only. No statistical exchangeability assumed.")


if __name__=="__main__":
    main(Path(sys.argv[1]))
