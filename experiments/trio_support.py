"""TH-06. Change of support on already scored choices."""
from collections import Counter
from functools import lru_cache
from itertools import combinations
from math import fsum
from pathlib import Path
import sys

from trio_read import panels
from trio_score import score,choose
from trio_eval import avg,fmt


def eligible_receivers(trio):
    for a,b in combinations(trio,2):
        if len((a.position.keys() & b.position.keys()) - {a.key[1]+'1'})<4:
            return False
    return True


def weights(keys):
    sizes = Counter(k[:3] for k in keys)
    dates = Counter(k[0] for k in sizes)
    w = {k:1/(len(dates)*dates[k[0]]*sizes[k[:3]]) for k in keys}
    if w:
        assert abs(fsum(w.values())-1)<1e-12
    return w


def estimate(keys,scores):
    w = weights(keys)
    if not w:
        return None
    return tuple(fsum(w[k]*scores[k][i] for k in w) for i in range(3))


def show(label,keys,scores):
    print(label,len({k[0] for k in keys}),len({k[:3] for k in keys}),len(keys),
          fmt(estimate(keys,scores)))


def compare(panel,sets):
    index = {t.key:t.times for trio in sets['before'] for t in trio}

    @lru_cache(maxsize=None)
    def gains(a,b):
        return score(index[a],index[b])

    def key(trio):
        return (*trio[0].key[:3],tuple(x.key[3] for x in trio))

    a,b = [{key(t) for t in sets[s]} for s in ('main','strict')]
    assert len(a)==len(sets['main']) and len(b)==len(sets['strict'])
    scores = {}
    for trio in sets['before']:
        k = key(trio)
        if k not in a|b:
            continue
        vals = []
        for i,t in enumerate(trio):
            others = [gains(t.key,x.key) for j,x in enumerate(trio) if j!=i]
            vals.append(choose(*others)[1:])
        scores[k] = avg(vals)
    print(panel,'lost common gained',len(a-b),len(a&b),len(b-a))
    print('subset dates minutes triples D G H')
    for size,part in [(0,'all'),(1,'dates'),(3,'minutes'),(4,'trios')]:
        common = {k[:size] for k in a} & {k[:size] for k in b}
        left,right = [{k for k in keys if k[:size] in common} for keys in (a,b)]
        show(part+' main',left,scores)
        show(part+' alt',right,scores)
        if size==4:
            assert left==right and estimate(left,scores)==estimate(right,scores)
    wa,wb = weights(a),weights(b)
    pieces = [fsum((wb.get(k,0)-wa.get(k,0))*scores[k][0] for k in keys)
              for keys in (a-b,b-a,a&b)]
    change = estimate(b,scores)[0]-estimate(a,scores)[0]
    assert abs(fsum(pieces)-change)<1e-10
    print('D lost gained reweighted total',fmt(pieces+[change]))
    stages = [a]
    if panel=='bottom':
        mid = {key(t) for t in sets['main'] if eligible_receivers(t)}
        assert mid<=a and mid<=b
        show('additional receivers, anchor kept',mid,scores)
        stages.append(mid)
    stages.append(b)
    print('date, for each stage in order: site-minutes triples D')
    for d in sorted({k[0] for k in a|b}):
        cells = []
        for keys in stages:
            day = {k for k in keys if k[0]==d}
            cells.extend([len({k[:3] for k in day}),len(day),
                          fmt(estimate(day,scores)[:1]) if day else 'NA'])
        print(d,*cells)


if __name__=='__main__':
    for panel,_,sets in panels(Path(sys.argv[1])):
        compare(panel,sets)
