"""Run the two known comparisons before interpreting the missing transfer result."""
from dataclasses import replace
from pathlib import Path
import sys

import numpy as np

from inputs import P, PAIRS, load_data, roster
from controls import prepare

EXPECTED = np.array([
    [.3852324978,.3728787267,.3775978015,-.0047190747,.0008373167,-.0028217382,-.0034261558,-.0012929190],
    [.3719166619,.3708469562,.3675909877,.0032559685,.0015733139,-.0023364645,-.0022754924,.0055314608],
    [.2428493978,.2117156328,.2113772777, .0003383551,-.0020995636,-.0028996039,-.0033806582,.0037190133],
    [.5497532050,.5639566373,.5422013712,.0217552661,.0153754547,.0155430978,.0167830344,.0049722316],
])
OLD = np.array([[-.000282,.004645],[.005058,.002688],[.004197,.001913],[.044367,.039556]])
EPS = 1e-10


def fmt(nums):
    return " ".join(f"{x:.9f}" for x in nums)


def values(train,case_set,original_only=False):
    rows,all_rate,variations = zip(*case_set)
    fitted = P["forecast"]
    own = fitted(train,rows,"own","y")
    y = np.array([r.y for r in rows])
    logloss = P["loss"]
    def compute(targets):
        c = fitted(train,targets,"both","y")
        q = P["logistic"](fitted(train,targets,"both","x"))
        return c,q
    c,q = compute(rows)
    def gain(flag):
        return logloss(y,c) - logloss(y,c + P["BETA"]*(np.array(flag)-q))
    def frozen(rate):
        return gain(0) + np.array(rate)*(gain(1)-gain(0))
    g = gain([r.x for r in rows])
    if original_only:
        return np.array([g.mean(), frozen(all_rate).mean()])
    rate = [sum(v[-1] for v in vs)/len(vs) for vs in variations]
    test = [replace(r,x=w[-1],both=(*r.both[:-6],*w[:-1],*r.both[-2:]))
            for r,vs in zip(rows,variations) for w in vs]
    moving,prop = compute(test)
    truth = np.array([r.y for r in test])
    update = moving + P["BETA"]*(np.array([r.x for r in test])-prop)
    contrast = logloss(truth,moving)-logloss(truth,update)
    n = list(map(len,variations))
    starts = np.cumsum([0]+n[:-1])
    moved = np.add.reduceat(contrast,starts)/n
    assert np.allclose(g,contrast[starts],atol=1e-11,rtol=0)
    return np.column_stack([logloss(y,own),logloss(y,c),logloss(y,c)-g,
                            g,frozen(all_rate),frozen(rate),moved,g-moved])


def reproduce(training,tags):
    test = roster(tags,True)
    sets = prepare(tags,test,True)
    scores = []
    old = []
    for g in PAIRS:
        train = [r for key in PAIRS if key!=g for r in test[key]]
        scores.append(values(train,sets[g]).mean(axis=0))
        old.append(values(training,sets[g],True))
    assert np.max(abs(np.array(scores)-EXPECTED)) < 1e-6
    assert np.max(abs(np.array(old)-OLD)) < 1e-6
    print("2019 fit, three other pairs",fmt(np.mean(scores,axis=0)))
    print("historical fit G and all offsets, fixed",fmt(np.mean(old,axis=0)))
    print("Eight columns by pair in #5063 and both gains by pair in #3383 match.")
    return sets


def results(training, sets, name):
    by_pair = [values(training,sets[g]) for g in PAIRS]
    m = np.array([v.mean(axis=0) for v in by_pair])
    h,c,f,g,all_rate,kept,rebuilt,d = m.mean(axis=0)
    print(name, "H C F G all-fixed kept-fixed rebuilt D")
    for key,v in zip(PAIRS,m):
        print(key,fmt(v))
    print("pair mean",fmt(m.mean(axis=0)))
    print("minute mean",fmt(np.vstack(by_pair).mean(axis=0)))
    omit = (m[:,7].sum()-m[:,7])/3
    print("D omitting each in order",fmt(omit))
    wins = (f < h-EPS, g > .01*c+EPS, sum(m[:,7]>EPS)>=3,
            min(omit)>EPS, rebuilt < .5*g-EPS and g>EPS)
    print("G/C %.6f%%"%(100*g/c), "D/G %.6f%%"%(100*d/g) if g>EPS else "D/G undefined",
          "tests",*(bool(x) for x in wins),"joint",bool(all(wins)))
    return by_pair


if __name__ == "__main__":
    early,raw,tags = load_data(Path(sys.argv[1]))
    fixed = reproduce(early,tags)
    if "--reference" not in sys.argv:
        results(early,fixed,"repaired")
        for name,base,seconds in [("unchanged",raw,0),("right -15",tags,-15),
                                  ("right +15",tags,15),("259b +6",tags,6)]:
            changed = base.copy()
            for left,right in PAIRS.values():
                if seconds and (seconds!=6 or right=="259b"):
                    changed[right] = replace(base[right],t=base[right].t+10*seconds)
            grouping = prepare(changed,roster(changed),False)
            results(early,grouping,name)
