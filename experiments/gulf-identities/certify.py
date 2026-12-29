"""Tighten only the original three capped files. Supply the pinned audit.py and output."""
from pathlib import Path
from math import fsum
import json
import runpy
import sys

here = Path(__file__).resolve().parent
q = runpy.run_path(str(here / "joint.py"))
certify = runpy.run_path(str(here / "propagate.py"))["certify"]
p = q["parent"](sys.argv[1])
tracks, graph, rows, fit = q["inputs"](p)
data = json.loads((here / "witness.json").read_text())
capped = {f["file"]:f for f in data["all"] if f["states"] == 200_000}
assert set(capped) == {"2018_0711_023702", "2018_0917_190758", "2018_0918_024606"}
for (site,name), groups in sorted(q["data_by_file"](rows,tracks,False).items()):
    if name not in capped:
        continue
    result = capped[name]
    options = q["losses"](p,groups,rows,fit,graph)
    nodes = set(groups)
    for tab in options.values():
        nodes.update(*tab)
    edges = {(a,b) for a in nodes for b in graph[a] if a<b and b in nodes}
    original = [frozenset((site,k) for k in g) for g in result["classes"]]
    original.extend([frozenset([a]) for a in sorted(nodes.difference(*original))])
    best, classes, upper, count = certify(sorted(nodes), edges, options, start=original)
    assert best >= result["joint"]-1e-12 and best <= result["upper"]+1e-12
    result.update(joint=best, upper=min(upper, result["upper"]), extra_states=count,
                  classes=sorted(sorted(x[1] for x in s) for s in classes if len(s)>1))
    print(name, "second states", count, "remaining loss gap", f"{result['upper']-best:.10f}",
          flush=True)

# Parent control on the same held-out predictions, full precision.
days = sorted(set(r.group for r in rows))
by_day = [sorted((i for i,r in enumerate(rows) if r.group == day),
                 key=lambda i: (rows[i].t,rows[i].b)) for day in days]
base, resid, slope = fit
control = {}
for rec, donor in zip(by_day, by_day[1:] + by_day[:1]):
    for j,i in enumerate(rec):
        cue = rows[donor[j % len(donor)]].nearest()
        control.setdefault(rows[i].b,[]).append(float(resid[i] - slope[i]*cue)**2)
total = fsum(fsum(v) / len(v) for v in control.values())
base_total = fsum(f["base"] for f in data["all"])
assert f"{1-total/base_total:.2%}" == "10.50%"
print("cycled loss and gain", f"{total:.10f}", f"{1-total/base_total:.6%}")
print("cycled error minus upper and witnessed losses",
      *(f"{total-fsum(f[k] for f in data['all']):+.10f}" for k in ("upper","joint")))
Path(sys.argv[2]).write_text(json.dumps(data, indent=2, sort_keys=True)+"\n",
                             encoding="utf-8", newline="\n")
q["report"](data)
