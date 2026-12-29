"""One contradiction readers can trace without either optimizer."""
from itertools import combinations, product
from math import fsum
from pathlib import Path
import json
import runpy
import sys

here = Path(__file__).resolve().parent
q = runpy.run_path(str(here / "joint.py"))
p = q["parent"](sys.argv[1])
tr, graph, rows, fit = q["inputs"](p)
site, name = "rest2018", "2018_0626_073400"
target = q["data_by_file"](rows,tr,False)[site,name]
a,b = sorted(target)
assert (a[1], b[1]) == (26,30)
cost, scope = {}, {}
for x in (a,b):
    ii = target[x]
    scope[x] = set().union(*(rows[i].earlier for i in ii))
    valid = cost[x] = {}
    for size in range(len(scope[x])+1):
        for subset in combinations(sorted(scope[x]), size):
            group = frozenset(subset + (x,))
            if any(v in graph[u] for u,v in combinations(group,2)):
                continue
            errors = []
            for i in ii:
                remain = [v for k,v in rows[i].earlier.items() if k not in group]
                pred = fit[2][i] * fsum(remain)/len(remain)
                errors.append((fit[1][i]-pred)**2)
            valid[group] = fsum(errors)/len(ii)
    best = max(valid,key=valid.get)
    assert list(valid.values()).count(valid[best]) == 1
    print(x[1], "sets", len(valid), "separate worst removes", sorted(k[1] for k in best-{x}))

A,B = (max(cost[k],key=cost[k].get) for k in (a,b))
print("shared", sorted(x[1] for x in A & B), "forbidden in union",
      [(x[1], y[1]) for x,y in combinations(sorted(A|B),2) if y in graph[x]])
for u in p.read("pairs-rest2018.csv"):
    if {int(u["whale"]),int(u["other"])} in ({20,26}, {26,28}):
        print("pair", *(u[k] for k in ("whale","other","seconds","apart","repeats","twin")))
best, feasible = -1, 0
for left,right in product(cost[a],cost[b]):
    if left & right:
        same = left | right
        if (same & scope[a]) != left-{a} or (same & scope[b]) != right-{b}:
            continue
        if any(v in graph[u] for u,v in combinations(same,2)):
            continue
    feasible += 1
    best = max(best, cost[a][left] + cost[b][right])
records = json.loads((here / "certificate.json").read_text())["all"]
expected = next(r for r in records if r["file"] == name)
assert abs(best - expected["joint"]) < 1e-10
print(feasible, "of", len(cost[a])*len(cost[b]), "tuples feasible")
print(f"separate {cost[a][A]+cost[b][B]:.10f} joint {best:.10f}")
