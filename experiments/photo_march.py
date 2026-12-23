"""PF-03. Same arguments as photo_step.py, point arithmetic in ms."""
from photo_step import inputs, opportunities, solve
import sys
from pathlib import Path
from statistics import median
import numpy as np

tags = a,b,c = ['sw078a','sw078b','sw078c']
on,events,raw = inputs(list(map(Path,sys.argv[1:])),tags)
true = {a:on[a],b:on[a]+1224.22,c:on[a]+2466.84}
pts = opportunities(raw,events,true)
h,o,sel,r = solve(pts)
def number(d):
    return [sum(k==t for k,j in d) for t in tags]
res = [round(v+on[k]-true[k]) for (k,j),(i,v) in sel.items()]
print('original',h,o,number(pts),number(sel),r,res)
assert (number(pts),number(sel),r,res)==([3,6,3],[0,2,1],1,[251,252,195])
links = {(k,j,i) for (k,j),(i,v) in sel.items()}
print('links',[(k,j,i,float(raw[k][i])) for k,j,i in sorted(links)])
grid = np.arange(-600,601)
def check(anchor):
    direction = (raw[c]>16346).astype(int)-int(anchor=='late')
    # Check opportunity membership including the padded boundary.
    for gap in (9,17):
        assert opportunities({**raw,c:raw[c]+gap*direction},events,true).keys()==pts.keys()
    # All dive times are at tenths of a second. For moving residuals
    # integer camera settings +/- 5 change only at these fractions.
    breaks = {9000,17000}
    for (k,j),v in pts.items():
        if k!=c: continue
        for x,d in zip(v,direction):
            if d:
                frac = (-d*round(x*1000))%1000
                breaks.update(range(9000+frac,17001,1000))
    stops = sorted(breaks)
    assert all((x+y)%2==0 for x,y in zip(stops,stops[1:]))
    probes = sorted(breaks|{(x+y)//2 for x,y in zip(stops,stops[1:])})
    profiles = []
    for gap in probes:
        vs = {key:np.rint(v*1000).astype(int)+(gap*direction if key[0]==c else 0)
              for key,v in pts.items()}
        count = np.zeros((2,len(grid)),int)
        for v in vs.values():
            for t in (0,1):
                dist = abs(v[:,None]+3600000*t-1000*grid)
                count[t] += dist.min(axis=0)<=5000
        best = int(count.max())
        offsets = grid[count.max(axis=0)==best]
        center = min(offsets,key=abs)
        z = round(median(list(map(int,offsets[abs(offsets-center)<=10]))))
        hour = int(count[:,z+600].argmax())*3600
        def selected(hr,offset):
            found = set()
            for (k,j),v in vs.items():
                err = abs(v+1000*(hr-offset))
                if min(err)<=5000: found.add((k,j,int(err.argmin())))
            return found
        fit = selected(hour,z)
        fixed = selected(h,o)
        assert len(fit)==best
        outcome = (best,hour,len(fit&links),len(fixed&links))
        if not profiles or profiles[-1][2]!=outcome:
            profiles.append([gap,gap,outcome])
        profiles[-1][1]=gap
    print(anchor,'probes',len(probes),'probe ranges ms (best, hour, retained refit, retained fixed)',profiles)
for side in ('early','late'):
    check(side)
