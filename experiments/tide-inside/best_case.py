"""How often would half of the tide be seen 85 km inside if known dates were heard as thinly as the lot of @lemonleks hears new ones? No real answer is used

    python3 best_case.py distances.csv    # best-case.txt

The known dates are those on which our own search of every hour had found whales. New dates are poorer, so this is the best case."""
import collections,sys
import numpy as np
from multiprocessing import Pool


import tide_inside as T
table = sys.argv[1]
rows=[r for r in T.rows(table) if T.PLACE.get(r['recorder'])=='second']
def one(a):
    seed,times=a
    rng=np.random.default_rng(seed); blocks=collections.defaultdict(set)
    for r in rows: blocks[r['recorder'],r['recording'][:8],int(r['recording'][9:11])//6].add(r['recording'])
    keep=set()
    for (ear,*_),v in blocks.items():
        v=sorted(v)
        for slot in rng.choice(18,times,replace=False):
            if slot<len(v): keep.add((ear,v[slot]))
    W=T.Whales(table,'second',keep=lambda r:(r['recorder'],r['recording']) in keep)
    return len(W.v),T.power(W,0.5,60,seed)[1]
if __name__=='__main__':
    with Pool(4) as p:
        for times in (1,3,6):
            g=np.array(p.map(one,[(s,times) for s in range(24)])); print(f"{times} recordings in six hours, dates as many and as rich as the known: {np.median(g[:,0]):.0f} whales 85 km inside, half of the tide seen in {g[:,1].mean():.0%} ({np.percentile(g[:,1],10):.0%} to {np.percentile(g[:,1],90):.0%}), scored if 50% or more: {np.mean(g[:,1]>=0.5):.0%} of lots",flush=True)
