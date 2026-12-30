"""Equal-weight ordered-pair contrasts and finite roster checks for FL74."""
from collections import defaultdict
from fractions import Fraction as F

from design import TOTAL, jobs
from fl74_audit import bounds
from inputs import PANELS, load_panel
from schedule import reconstruct


def fraction(s):
    return F(sum(s),len(s))


def pp(z):
    return f"{float(100*z):+.5f}"


def crossings(job_ids, blocks):
    # One list index is one ordered input pair within THIS planting encounter.
    bins = defaultdict(lambda: [[],[]])
    for job,key in job_ids.items():
        for r in blocks[job]:
            bins[key][int(r.lag >= 1)].append(r.first)
    both = [(l,r) for l,r in bins.values() if l and r]
    xs = tuple(fraction(r)-fraction(l) for l,r in both)
    assert xs
    # Independently compare each early with every late placement at this position.
    for x, (l,r) in zip(xs,both,strict=True):
        assert x == F(sum(b-a for a in l for b in r),len(l)*len(r))
    return len(bins),xs


def ratio_bounds(groups, total):
    # Keyed by ordered positions and count of positions having both lag bins.
    table = {(0,0):(F(),F())}
    for group in groups:
        nxt = {}
        for (used,n),(lo,hi) in table.items():
            for k,vals in group:
                key = (used+k,n+len(vals))
                if key[0] > total:
                    continue
                z = sum(vals,F())
                low,high = lo+z,hi+z
                if key in nxt:
                    a,b = nxt[key]
                    low,high = min(a,low),max(b,high)
                nxt[key] = low,high
        table = nxt
    final = [(a/n,b/n) for (k,n),(a,b) in table.items() if k == total and n]
    return min(a for a,b in final),max(b for a,b in final)


def summarize(labels, sizes, lookup, display):
    chosen = [lookup[e,k] for e,k in zip(labels,sizes,strict=True)]
    xs = tuple(x for visited,group in chosen for x in group)
    n = len(xs)
    assert 1 < n <= TOTAL
    tally = sum(xs,F())
    seen = sum(v for v,_ in chosen)
    pos,neg = sum(x>0 for x in xs),sum(x<0 for x in xs)
    assert n <= seen <= TOTAL
    without = [(tally-sum(g))/(n-len(g)) for _,g in chosen]
    one = [(tally-x)/(n-1) for x in xs]
    if display:
        print("group total seen both positive zero negative mean-pp without-group-pp")
        for e,k,(v,g),d in zip(labels,sizes,chosen,without,strict=True):
            print(e,k,v,len(g),sum(x>0 for x in g),sum(x==0 for x in g),sum(x<0 for x in g),
                  pp(fraction(g)),pp(d))
    return dict(visited=seen, supported=n, one_side=seen-n, unseen=TOTAL-seen,
                positive=pos, tied=n-pos-neg, negative=neg, mean=tally/n,
                delete_slot_low=min(one),delete_slot_high=max(one),
                delete_group_low=min(without),delete_group_high=max(without),
                roster_low=(tally-(TOTAL-n))/TOTAL,roster_high=(tally+(TOTAL-n))/TOTAL)


def run():
    labels, ways, keep, conf = reconstruct()
    assert ways == 1, "change in the published design or trajectory"
    data = load_panel(*PANELS[0])
    design = jobs()
    assert len(data) == len(design)
    for trials, (e,marks,_) in zip(data,design,strict=True):
        assert all(t.group == e for t in trials)
        assert tuple(t.lag for t in trials) == tuple(map(float,marks))
    lookup = {(e,k):crossings(ids,data) for e in labels for k,ids in keep[e].items()}
    choices = [[(k,lookup[e,k][1]) for k in keep[e]] for e in labels]
    assert sorted(j for e in labels for j in next(iter(keep[e].values()))) == list(range(1000))
    expected = ratio_bounds(choices,TOTAL)
    assert expected == bounds(choices,TOTAL)
    tables = [summarize(labels,s,lookup,ways==1) for s in conf()]
    assert len(tables) == ways
    intervals = {key:(min(t[key] for t in tables),max(t[key] for t in tables)) for key in tables[0]}
    assert intervals["mean"] == expected
    print("summary of feasible rosters")
    for key,(lo,hi) in intervals.items():
        if isinstance(lo,F):
            print(key,"pp",pp(lo),pp(hi))
        else:
            print(key,lo,hi)
    print("two-dimensional DP, fractional optimizer and enumeration agree", expected[0] == expected[1])
    print("margin, delete-slot, delete-encounter, full roster",
          expected[0]>=F(3,100),intervals["delete_slot_low"][0]>0,
          intervals["delete_group_low"][0]>0,intervals["roster_low"][0]>0)


if __name__ == "__main__":
    test = [[(1,(F(1),)),(2,(F(0),F(-1)))],[(2,(F(0),)),(1,(F(1),))]]
    assert ratio_bounds(test,3) == bounds(test,3) == (F(0),F(1,2))
    run()
