"""Check attainment separately by bounded mixed integer programming."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from two_tag_calibration import cohort
from collections import defaultdict
import numpy as np
from scipy.optimize import milp, Bounds, LinearConstraint
from scipy.sparse import lil_matrix

trials=cohort(*sys.argv[1:])
groups=defaultdict(list)
for t in trials: groups[t.tag[:5]].append(t)

print('Independent bounded MILP check; order and choice margin 0.0001, bounds [0,1], M=3.')
for protect in (False,True):
    total=0
    for day,rs in sorted(groups.items()):
        vals=defaultdict(set)
        for r in rs:
            vals[r.tag].update((r.low,r.high,r.local)); vals[r.other].add(r.alt)
        keys=[(tag,v) for tag in sorted(vals) for v in sorted(vals[tag])]; ix={k:i for i,k in enumerate(keys)}
        n=len(keys); m=len(rs); rows=[]; lower=[]
        for tag in sorted(vals):
            ordered=sorted(vals[tag])
            for a,b in zip(ordered,ordered[1:]): rows.append({ix[tag,b]:1,ix[tag,a]:-1}); lower.append(0.0001)
        def choice(r,querytag,query):
            d=defaultdict(float)
            d[ix[querytag,query]]+=2*r.sign; d[ix[r.tag,r.low]]-=r.sign; d[ix[r.tag,r.high]]-=r.sign
            return d
        for i,r in enumerate(rs):
            d=choice(r,r.other,r.alt); d[n+i]=3; rows.append(d); lower.append(.0001)
            if protect: rows.append(choice(r,r.tag,r.local)); lower.append(.0001)
        A=lil_matrix((len(rows),n+m))
        for j,d in enumerate(rows):
            for k,v in d.items(): A[j,k]=v
        c=np.r_[np.zeros(n),np.ones(m)]
        res=milp(c,integrality=np.r_[np.zeros(n),np.ones(m)],bounds=Bounds(np.zeros(n+m),np.ones(n+m)),constraints=LinearConstraint(A.tocsr(),np.array(lower),np.inf),options={'time_limit':20,'mip_rel_gap':0})
        assert res.success, res.message
        x=np.rint(res.x[:n]*100000000).astype(np.int64)
        order_ok=all(x[ix[tag,b]]>x[ix[tag,a]] for tag in vals for a,b in zip(sorted(vals[tag]),sorted(vals[tag])[1:]))
        def score(r,tag,value): return r.sign*(2*int(x[ix[tag,value]])-int(x[ix[r.tag,r.low]])-int(x[ix[r.tag,r.high]]))
        failures=sum(score(r,r.other,r.alt)<=0 for r in rs)
        local_fail=sum(score(r,r.tag,r.local)<=0 for r in rs)
        binaries=sum(res.x[n:]>.5)
        total+=failures
        assert order_ok and failures == binaries and (not protect or not local_fail)
        print(f'{day} protect={protect} n={m} failures={failures} binary={binaries} original_failures={local_fail} order_ok={order_ok} status={res.status} dual_bound={getattr(res,"mip_dual_bound",None)}')
    assert total == 14
    print(f'protect={protect} feasible_total={total}')
