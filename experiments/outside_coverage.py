"""WY-12. Same arguments as WY-09."""
from collections import Counter,defaultdict
from dataclasses import replace
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from outside_minute import (load,catalogue,dataset,role,start,keep,table,evaluate,
                            infer,eligible,score)


def refit(changes):
    return score([replace(x,target=1) if x in changes else x for x in data])[1][1]


file,repo,csv,*paths = map(Path,sys.argv[1:])
rows,tracks = load(repo,csv,*paths)
data,groups = [],defaultdict(list)
for x in dataset(rows,tracks,catalogue(file)):
    marks = [(start(r),role(r)) for r in rows[x.tag] if keep(x.tag,r) and role(r)!='unknown']
    y = any(w=='own' and x.a+60<=s<x.a+300 for s,w in marks)
    u = replace(x,target=int(y))
    data.append(u)
    left = any(s<x.a for s,_ in marks)
    right = any(s>=x.a+300 for s,_ in marks)
    groups[left,right].append(u)
assert table(data)==[99,16,3,8]
for pair in ((False,False),(False,True),(True,False),(True,True)):
    print('brackets left right',pair,table(groups[pair]))
inside = set(groups[True,True])
evaluate(groups[True,True])
counts = Counter(x.day for x in data)
base = score(data)[0]
neg = [x for x in data if not x.target]
pred = {x:infer(x,[y for y in data if eligible(x,y)])[0][1:] for x in neg}
one = [refit({x}) for x in neg]
print('single refit count, min and max gain pct',len(one),round(100*min(one),5),round(100*max(one),5))
for label,allowed in [('all',neg),('edge',[x for x in neg if x not in inside])]:
    for gate in (.05,0.):
        # Margin = (1-gate)*history Brier minus augmented Brier.
        def change(x):
            h,c = pred[x]
            return ((1-gate)*(1-2*h)-(1-2*c))/(counts[x.day]*len(counts))
        margin = (1-gate)*base[1]-base[2]
        chosen = []
        for x in sorted(allowed,key=change):
            if change(x)>=0:
                break
            margin += change(x)
            chosen.append(x)
            if margin<0 or (gate==0 and margin==0):
                print('tip',label,gate,len(chosen),'exposed',sum(r.cue for r in chosen),
                      'dates',len({r.day for r in chosen}),'refit gain pct',round(100*refit(set(chosen)),5))
                break
        else:
            print('tip',label,gate,'unreachable',len(allowed),'remaining margin',round(margin,8))
