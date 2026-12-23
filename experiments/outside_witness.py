"""WY-14. Same arguments as WY-09."""
from collections import Counter
from decimal import Decimal as D
from functools import lru_cache
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from outside_minute import load,catalogue,dataset,keep,start,role
from outside_offsets import candidates,center,T


@lru_cache(None)
def shapes(tag,other,ms):
    pool = candidates(ids[tag],ids[other],data,D(ms)/1000)
    return pool,unique(pool)


def unique(pool):
    a,b = (Counter(pair[i] for pair in pool) for i in (0,1))
    return {k:v for k,v in pool.items() if a[k[0]]==b[k[1]]==1}


def test(x,other,ms,first,later,tied):
    pool,links = shapes(x.tag,other,ms)
    anchors = [z for (i,j),z in links.items() if not x.a<=start(data[i])<x.a+300]
    offset = center(anchors)
    result = [len(anchors),'no_clock','-','-',0]
    if offset is None:
        return result
    t = tracks[other]
    if not t.start<=x.a+offset or x.a+300+offset>=t.end:
        result[1] = 'no_coverage'
        return result
    if tied:
        result[1] = 'tie'
        return result

    def check(shift):
        hits = unique({k:v for k,v in pool.items() if abs(v-offset-shift)<=T})
        found = dict(hits.keys())
        f,g = found.get(first),found.get(later)
        both = bool(f and g and start(data[f])<start(data[g]))
        return both,role(data[f]) if f else '-',role(data[g]) if g else '-'

    pair,result[2],result[3] = check(0)
    result[4] = sum(check(s)[0] for s in [-5,-1,1,5])
    result[1] = ('shifted' if result[4] else 'both') if pair else 'partial_or_none'
    return result


file,repo,csv,*paths = map(Path,sys.argv[1:])
rows,tracks = load(repo,csv,*paths)
exposed = [x for x in dataset(rows,tracks,catalogue(file)) if x.cue]
ids = {t:[id(r) for r in seq if keep(t,r)] for t,seq in rows.items()}
data = {id(r):r for seq in rows.values() for r in seq}
counts = Counter()
checks = []
for k,x in enumerate(exposed,1):
    def marks(who,lo,hi):
        return sorted([i for i in ids[x.tag] if role(data[i])==who and lo<=start(data[i])-x.a<hi],
                      key=lambda i:start(data[i]))
    first,later = marks('outside',0,60),marks('own',60,300)
    tied = any(len(a)>1 and start(data[a[0]])==start(data[a[1]]) for a in (first,later))
    counts['later'] += bool(later)
    others = sorted(t for t,v in tracks.items() if t!=x.tag and x.day==v.day)
    counts['partner'] += bool(others)
    print('decision',k,x.day,x.tag,int(bool(later)),len(others))
    for t in others:
        trials = [test(x,t,ms,first[0],later[0] if later else None,tied) for ms in (2,1,3)]
        print('receiver',t,'2/1/3 ms',*trials)
        checks.append((k,x.day,t,trials))
assert len(exposed)==11 and counts['later']==8
print('support',dict(counts))
for i,ms in enumerate((2,1,3)):
    for name,fn in [('clock',lambda v:v[1]!='no_clock'),
                    ('covered',lambda v:v[1] not in ('no_clock','no_coverage')),
                    ('cue',lambda v:v[2]!='-'),('later',lambda v:v[3]!='-'),
                    ('both',lambda v:v[1]=='both')]:
        selected = {(k,d) for k,d,t,v in checks if fn(v[i])}
        print('summary',ms,name,len(selected),len({d for k,d in selected}))
for reciprocal in (False,True):
    ok = {(k,d) for k,d,t,vs in checks if all(v[1]=='both' and
          (not reciprocal or v[2:4]==['own','outside']) for v in vs)}
    dates = len({d for k,d in ok})
    print('decision reciprocal required',reciprocal,'windows',len(ok),'dates',dates,'repeated',dates>=2)
