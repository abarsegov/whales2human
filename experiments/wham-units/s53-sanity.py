import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import s53_fit as f, s53_score as s, s53_metrics as q
import numpy as np
from threadpoolctl import threadpool_limits
with threadpool_limits(limits=1):
    rng=np.random.default_rng(32)
    base=rng.standard_normal((24,2,11,2,459))
    y=rng.normal(size=(24,2,11,2,435))
    for i in range(3):
        for d,p in np.ndindex(24,2):
            mat=f.design(base[d,p,6+i])[i]
            y[d,p,6+i]=mat@rng.normal(size=mat.shape[-1])
    zz,ratio,err=f.solve(base,y)
    tail=np.tile(np.arange(75),(24,1))
    rows=s.measure(y,zz['residual'],zz['cross'],tail)
    per,summary,g=s.aggregate(rows)
    assert (len(per),len(summary))==(1248,104)
    metrics=q.calculate(y,zz['residual'],zz['cross'],tail)
    for row in rows:
        key=tuple(map(str,list(row.values())[:5]))
        other=metrics[key]
        for k,v in other.items():
            assert abs(row[k]-v)<1e-8
    print('PASS 4224 fabricated rows and transfer paths',ratio,err)
