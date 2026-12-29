"""One rounded recorder grid. Exact rational phase widths, no future audio."""
import sys
from fractions import Fraction as F
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from reference import Q, H, D, rounded, data, rebuild, separate


def shared(b,a):
    # Unknown true A1 is x in [-25,25). Other cells are absolute.
    possible = max(-H,b-H-D) < min(H,a+H-D)
    certain = b+Q <= D and a-Q >= D
    return True if certain else None if possible else False


def brute(b,a):
    # A second calculation by partitioning the latent first-mark cell.
    cuts = {-H,H}
    for v in (a,b):
        for edge in (v-H-D, v+H-D):
            if -H < edge < H:
                cuts.add(edge)
    outcomes = set()
    cuts = sorted(cuts)
    for left, right in zip(cuts, cuts[1:]):
        for x in (left, F(left+right,2)):
            # Include each lower endpoint and the two sides of x+D where attainable.
            def candidates(c):
                breaks = sorted({c-H,c+H,min(c+H,max(c-H,D+x))})
                return [z for l,u in zip(breaks,breaks[1:]) for z in (l,F(l+u,2))]
            outcomes.update(t-x <= D < u-x for t in candidates(b) for u in candidates(a))
    return outcomes.pop() if len(outcomes) == 1 else None


def intervals(b,a):
    # With ties upwards the export is constant on each left-closed subinterval.
    changes = {F(-H),F(H)}
    for t in (b,a):
        k = t//Q
        x = k*Q+H-t
        if -H < x < H:
            changes.add(x)
    edges = sorted(changes)
    for l,r in zip(edges,edges[1:]):
        centres = rounded(l+b), rounded(l+a)
        assert centres == (rounded((l+r)/2+b),rounded((l+r)/2+a))
        yield l,r,*centres


def summarize(row):
    date,key,b,a,y = row
    widths, hit, wrong = F(0), F(0), F(0)
    exports, mistakes = [], {}
    for left,right,u,v in intervals(b,a):
        w = (right-left)/Q
        widths += w
        lag, margin = u, u-v
        decoded = lag,lag-margin
        assert decoded == (u,v)
        label = shared(u,v)
        assert label == brute(*decoded)
        assert label is None or label == y
        point = u <= D < v
        assert point == (lag <= D < lag-margin)
        hit += w*(label is not None)
        wrong += w*(point != y)
        for method, result in (("event",separate(u,v,True)),
                               ("lag-margin",separate(lag,margin,False))):
            if result is not None and result != y and method not in mistakes:
                mistakes[method] = (left,right,u,v,int(result))
        exports.append((u,v))
    assert widths == 1
    if hit != 1 or wrong or mistakes:
        print("pair",date,key,"truth",y,"definite fraction",hit,"point error fraction",wrong)
    for method, (l,r,u,v,given) in mistakes.items():
        print("false definite",method,key,"phase",l,r,"rounded event offsets",u,v,"gave",given)
    return date,key,y,hit,wrong,len(exports),mistakes


def main():
    rows = data()
    rebuild(rows)
    result = list(map(summarize, rows))
    print("matched point and interval outcomes on",sum(r[5] for r in result),"pair-phase cells")
    print("omit n definite_every definite_some joint_every joint_some mean_definite mean_errors")
    for omit in ["all"] + sorted({r[0] for r in result}):
        sub = [r for r in result if r[0] != omit]
        joint = [r for r in sub if r[2]]
        print(omit,len(sub),*(sum(r[3] == 1 if all_phases else r[3] > 0 for r in group)
                             for group in (sub,joint) for all_phases in (True,False)),
              *(sum(r[j] for r in sub) for j in (3,4)))
    for method in ("event","lag-margin"):
        print("wrong definite on some phase",method,sum(method in r[6] for r in result))


if __name__ == "__main__":
    main()
