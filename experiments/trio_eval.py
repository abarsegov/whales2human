"""TH-03 to TH-05. Keep the choice fixed before looking at the later error."""
from collections import defaultdict
from functools import lru_cache
from pathlib import Path
from statistics import mean
import sys

from trio_read import panels,inventory
from trio_score import score,choose


def fmt(v):
    return ' '.join(f'{x:+.8f}' for x in v) if v is not None else 'NA'


def avg(rows):
    return tuple(map(mean,zip(*rows))) if rows else None


def aggregate(rows,unique=False):
    blocks = defaultdict(list)
    for x,numbers in rows:
        blocks[x.key if unique else x.key[:3]].append(numbers)
    minutes = defaultdict(list)
    for key,scores in blocks.items():
        minutes[key[:3]].append(avg(scores))
    night = defaultdict(list)
    for minute,values in minutes.items():
        night[minute[0]].append(avg(values))
    return {d:avg(values) for d,values in sorted(night.items())}


def overall(rows,unique=False):
    grouped = aggregate(rows,unique)
    return avg(list(grouped.values()))


def study(panel,sets,mode):
    bykey = {x.key:x.times for trio in sets['before'] for x in trio}
    checked = set()

    @lru_cache(maxsize=None)
    def pair(a,b,lag=0):
        trace = lag not in checked
        out = score(bykey[a],bykey[b],lag=lag,check=trace)
        checked.add(lag)
        return out

    def cases(trios,last=False,delay=False):
        rows = []
        ties = 0
        for trio in trios:
            for i,x in enumerate(trio):
                y,z = [item for j,item in enumerate(trio) if j!=i]
                if last and (2 not in y.blocks or 2 not in z.blocks):
                    continue
                a = pair(x.key,y.key)
                b = pair(x.key,z.key)
                w,d,g,h = choose(a,b)
                ties += w==.5
                if delay:
                    # B is unchanged, so difference of gains is late loss delayed minus actual.
                    vals = tuple(g-(w*pair(x.key,y.key,l)[1]+(1-w)*pair(x.key,z.key,l)[1])
                                 for l in (4000,10000))
                else:
                    vals = (d,g,h)
                if not x.late:
                    assert all(v==0 for v in vals)
                rows.append((x,vals))
        return rows,ties

    main = sets['main']
    print('panel',panel,'D chosen minus rival, G over pooled, H over own, bits per choice')
    if mode=='transfer':
        rows,ties = cases(main)
        late = [(x,s) for x,s in rows if x.late]
        print('choices ties no-late',len(rows),ties,len(rows)-len(late))
        m = aggregate(rows)
        for day,v in m.items():
            omit = avg([s for k,s in m.items() if k!=day])
            print(day,fmt(v),'omit',fmt(omit))
        print('all',fmt(overall(rows)))
        print('scorable',fmt(overall(late)))
    elif mode=='challenge':
        current,_ = cases(main,delay=True)
        print('current vs 4s 10s',fmt(overall(current)))
        for label in ('before','main','strict'):
            rows,_ = cases(sets[label])
            counts = inventory(sets[label])
            print(label,'late-minutes dates',*counts[-2:],'gains',fmt(overall(rows)))
    elif mode=='weights':
        for last in (False,True):
            rows,_ = cases(main,last=last)
            print('last',last,'choices',len(rows),'targets',len({x.key for x,_ in rows}),
                  'dates',len({x.key[0] for x,_ in rows}))
            print('ordinary',fmt(overall(rows)),'one per target',fmt(overall(rows,True)))
    else:
        raise ValueError(mode)


if __name__=='__main__':
    for panel,n,sets in panels(Path(sys.argv[1])):
        study(panel,sets,sys.argv[2])
