"""Response-free ceilings for a fixed set of forecasts, conditional on fitted weights."""
from collections import defaultdict,Counter
from itertools import product
from statistics import mean

from bound import add, combine, distance, diff, angle_limits, choose_group
from fl78_outer import envelope
from forecast import forecast


def hierarchy(items):
    # Explicit three-stage aggregation without reusing the loss averaging code.
    issues=defaultdict(list)
    for row,val in items:
        issues[row["run"],row["key"][:5]].append(val)
    g=defaultdict(list)
    for (group,_),vals in issues.items():
        g[group].append(mean(vals))
    return mean(mean(v) for v in g.values())


def fixed(rows,j):
    def preds(r):
        return r["pred"][1],r["pred"][j]
    naive=hierarchy((r,distance(*preds(r))) for r in rows)
    directly=hierarchy((r,diff(*preds(r),preds(r)[0])) for r in rows)
    assert abs(naive-directly)<1e-9
    n=Counter((r["run"],r["key"][:5]) for r in rows)
    m=Counter(g for g,_ in n)
    targets=defaultdict(list)
    for r in rows:
        g=r["run"]
        w=1/(len(m)*m[g]*n[g,r["key"][:5]])
        targets[r["outcome"]].append((*preds(r),w))
    strict=sum(angle_limits(v)[1] for v in targets.values())
    assert -1e-9<=strict<=naive+1e-9
    count=sum(distance(*preds(r))>=.025 for r in rows)
    print("views, groups, distinct targets, at least .025",len(rows),len(m),len(targets),count)
    print("independent, shared target ceilings",f"{naive:.9f}",f"{strict:.9f}")
    return naive


def optional(rows,j):
    # Every observed view remains present but its gain can be the full separation.
    relaxed=[]
    blocks=defaultdict(lambda:defaultdict(list))
    for r in rows:
        radius=distance(r["pred"][1],r["pred"][j])
        g,i=r["run"],r["key"][:5]
        optional=r["y"] is None
        relaxed.append((g,i,None if optional else radius,radius))
        blocks[g][i].append((optional,radius))
    tables={}
    for g,issues in blocks.items():
        state={0:(0.,0.)}
        for records in issues.values():
            assert 1<=len(records)<=2
            variants=product(*[(None,radius) if opt else (radius,) for opt,radius in records])
            opts={}
            for subset in variants:
                present=[v for v in subset if v is not None]
                k=int(bool(present))
                score=mean(present) if k else 0.
                best=max(score,opts.get(k,(0.,0.))[1])
                opts[k]=(best,best)
            state=add(state,opts)
        tables[g]=choose_group(state)
    results=combine(tables)
    check=envelope(relaxed)
    assert results.keys()==check.keys()
    assert all(abs(results[g][1]-check[g][1])<1e-9 for g in results)
    return results,tables


def panel(rows,j,floor):
    known=[r for r in rows if r["y"] is not None]
    print("observed roster")
    a=fixed(known,j)
    print("issued roster")
    b=fixed(rows,j)
    result,groups=optional(rows,j)
    cap=max(t[1] for t in result.values())
    assert cap>=max(a,b)-1e-9
    print("any upper by group count",*(f"{g}g={t[1]:.9f}" for g,t in sorted(result.items())))
    omissions=[max(s[1] for s in combine(groups,g).values()) for g in sorted({r["run"] for r in known})]
    print("largest after one group omitted",f"{max(omissions):.9f}")
    print("coverage reached, outer cap below .025",max(result)>=floor,cap<.025-1e-7)


def run():
    assert distance(1,1)==0 and distance(0,180)==180 and distance(179,-179)==2
    assert angle_limits([(0,2,.25),(0,4,.75)])==(-3.5,3.5)
    print("ties, opposition, seam and aligned prediction checks passed")
    rows=forecast()
    print("baseline overall")
    panel(rows,0,12)
    print("common rotation on opposite side")
    panel([r for r in rows if r["panel"]=="opposite"],2,6)


if __name__=="__main__":
    run()
