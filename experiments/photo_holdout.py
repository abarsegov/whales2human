"""PF-02. Same arguments as photo_step.py."""
from photo_step import inputs, opportunities, solve, matches
from math import ceil, floor
from pathlib import Path
from statistics import median
import sys
import numpy as np

a,b = 'sw091a','sw091b'
on,events,raw = inputs(list(map(Path,sys.argv[1:])),[a,b])
def points(step,lag):
    t = {a:raw[a]+step*(raw[a]>6432),b:raw[b]}
    return opportunities(t,events,{a:on[a],b:on[a]+lag})

h,_,train,_ = solve(points(0,2011.47))
assert h==3600 and len(train)==5 and all(k==a and raw[a][i]>6432 for (k,j),(i,v) in train.items())
for step,lag in [(11.23,2011.47),(0,2011.47),(-11.23,2011.47),(11.23,2000.24)]:
    pts = points(step,lag)
    x = [float(pts[key][i]+h) for key,(i,_) in train.items()]
    o = median(x)
    free = sorted(set(pts)-set(train))
    assert [k for k,j in free]==[a,b]
    def errors(offset):
        return [round(float(min(pts[key]+h-offset,key=abs)),3) for key in free]
    err = errors(o)
    sel = matches(pts,h,o)
    print('step lag',step,lag,'median',round(o,3),'early A and B',err,
          'within 5,3',[sum(abs(e)<=tol for e in err) for tol in (5,3)],
          'distinct',len({(k,i) for (k,j),(i,v) in sel.items()}))
    print('training-optimal offsets and errors',[(z,errors(z)) for z in range(ceil(max(x)-5),floor(min(x)+5)+1)])
    if (step,lag)==(11.23,2011.47):
        _,joint,sel,_ = solve(pts)
        assert len(sel)==7
        print('joint links at',joint,'errors relative to training median')
        for key,(i,v) in sorted(sel.items()):
            print(key,'index',i,'raw second',round(float(raw[key[0]][i]),3),'error',round(float(v+h-o),3))
        if len(sel)==7:
            y = [float(sel[key][1]+h) for key in free]
            assert raw[a][sel[free[0]][0]]<=6432
            print('compatible steps',round(max(y)-10-min(x)+step,3),round(min(y)+10-max(x)+step,3))
