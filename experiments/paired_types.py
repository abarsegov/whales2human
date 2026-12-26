"""PC-04. Audit original label pairs. Never copy one tag's values into the other."""
from collections import Counter
import csv
from dataclasses import replace
from functools import partial
from pathlib import Path
import sys

import identity_turn_audit as it
from native_links import edges,listing,rule


def binary(label):
    if label.strip().lower() in ('','na','nan','none','unknown','unclassified'):
        return 'missing'
    return 'identity' if label=='1+1+3' else 'other'


def table(name,sub):
    print(name,len(sub),dict(Counter((binary(x),binary(y)) for r,x,y in sub)),
          'equal known types',sum(x==y and binary(x)!='missing' for r,x,y in sub))
    if name=='episode9':
        print('Type pairs',dict(Counter((x,y) for r,x,y in sub)))


def summarize(name,rows):
    print(name,len(rows))
    for ep,tag,group in it.groups(rows):
        if tag=='pooled':
            print('mixed episode',ep)
            continue
        sizes,diff = it.contrast(group)
        if min(sizes)==0:
            continue
        n,count,lo,hi = it.extrema((it.tick(r.end),it.tick(r.end+30),r.identity,r.turn) for r in group)
        print(' mixed listener',ep,tag,*sizes,'gap',round(diff[0],4),'n, choices, limits',n,count,
              f'{lo:+.3f} {hi:+.3f}' if n else 'unsupported')


def main(paths):
    lookup = edges(listing(paths.pop()))
    args = it.pins(paths)
    windows = it.cohort(*args,'acc',link_rule=partial(rule,lookup,'native'))
    with paths[0].open(encoding='utf-8-sig',newline='') as f:
        labels = [r['guy_coda_type'] for r in csv.DictReader(f)]
    data = []
    counts = Counter()
    for w in windows:
        options = [r.id for r in args[0][w.listener] if not r.own and lookup.get((w.id,r.id)) is False]
        counts[len(options)] += 1
        if len(options)==1:
            assert (labels[w.id]=='1+1+3') == w.identity
            data.append((w,labels[w.id],labels[options[0]]))
    print('whole edges per retained cue',dict(counts))
    table('all',data)
    table('episode9',[row for row in data if row[0].episode==9])
    summarize('caller type',[w for w,x,y in data if binary(x)!='missing'])
    summarize('binary agreement',[w for w,x,y in data if binary(x)==binary(y)!='missing'])
    summarize('full agreement',[w for w,x,y in data if x==y and binary(x)!='missing'])
    summarize('listener type',[replace(w,identity=(binary(y)=='identity')) for w,x,y in data
                               if binary(y)!='missing'])


if __name__ == '__main__':
    main(list(map(Path,sys.argv[1:])))
