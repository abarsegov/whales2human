"""HP-04. Arguments clall.txt ListOfTagsUsed.txt cycles.rda"""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
import rdata

sys.path.insert(0,str(Path(__file__).resolve().parent))
from hunt_continuation import checked_panel, score, load, TAGS, STARTS, DAYS, fmt


def durations(tags,cycles):
    assert sha256(Path(cycles).read_bytes()).hexdigest()=='b2d30b92528158d09d1d3ebc215620e479d9506803721035983750f55cc448db'
    d = rdata.read_rda(cycles)['ddata1']
    assert d.shape==(1712,17)
    print('cycle columns',' '.join(map(str,d.columns)))
    summary = {}
    for line in Path(tags).read_text().splitlines()[1:]:
        fields = line.split()
        summary[fields[1].strip('"')] = float(fields[5])
    totals = d.loc[d['sonar']!='sonar'].groupby('tag',observed=True)['durations'].sum().to_dict()
    diff = {k:abs(summary[k]-totals[k]) for k in summary if k in totals}
    print('tags, shared, exact, maximum seconds difference',len(summary),len(diff),
          sum(v==0 for v in diff.values()),max(diff.values()))
    assert all(k in diff and diff[k]<1e-6 for k in TAGS)
    return summary


def refit(label,panels):
    results = []
    for panel in panels:
        gains,wins = score(panel)
        deletions = [score([x for x in panel if x.b[:-1]!=d])[0][-1] for d in DAYS]
        enough = all(sum(r.b[:-1]==d for r in panel)>=10 for d in DAYS) and sum(1-r.y for r in panel)>=30
        passed = enough and min(gains)>=2 and wins>=3 and min(deletions)>0
        results.append([gains[1],gains[2],min(deletions),int(passed)])
    print(label,'B, joint, min omission ranges',fmt(np.min(results,axis=0)[:3]),
          'to',fmt(np.max(results,axis=0)[:3]),'passes',sum(r[-1] for r in results),'of',len(results),
          'with nonpositive deletion',sum(r[2]<=0 for r in results))


if __name__=='__main__':
    clicks,tags,cycles = sys.argv[1:]
    streams = load(clicks,tags,subset=TAGS)
    total = durations(tags,cycles)
    rows,inside = checked_panel(streams)
    edge = [r for r in rows if id(r) not in set(map(id,inside))]
    assert len(edge)==7 and len(inside)==204
    def key(r):
        return r.b,r.tick
    keys = sorted(set(map(key,edge)))
    print('unique receiving windows',len(keys),'edge receiver, outcome',sorted(Counter((r.b,r.y) for r in edge).items()))
    over = [r for r in rows if 60*(r.tick+5)-STARTS[r.b]>total[r.b]]
    outside = {id(x) for x in edge}
    print('past duration proxy',len(over),'edge',sum(id(x) in outside for x in over),
          'others',sum(id(x) not in outside for x in over),'qualifying',sum(x.y for x in over))
    print('last retained time minus listed duration in seconds')
    for b,(t,_) in streams.items():
        print(b,round(float(t[-1])-total[b],3))
    refit('drop row',[[r for r in rows if r is not e] for e in edge])
    refit('drop group',[[r for r in rows if key(r)!=k] for k in keys])
    refit('restore group',[[r for r in rows if id(r) not in outside or key(r)==k] for k in keys])
    print('eligibility by duration unresolved without time origins and continuous coverage')
