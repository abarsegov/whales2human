"""HP-01. Python hunt_clock.py clall.txt ListOfTagsUsed.txt"""
from array import array
from collections import defaultdict
from fractions import Fraction as F
from hashlib import file_digest
from itertools import combinations, pairwise, product
from pathlib import Path
import sys

import numpy as np

HASHES = ['266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2',
          '4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6']
GROUPS = [('pm10_222',[0,960]),('pm10_228',[0,6600]),('sw03_253',[0,582.55,2363.91]),
          ('sw14_106',[0,12898]),('sw14_114',[0,4286]),('sw15_100',[0,2751])]
STARTS = {day+letter:sec for day,g in GROUPS for letter,sec in zip('abc',g)}
PAIRS = [(a,b) for a,b in combinations(STARTS,2) if a[:-1]==b[:-1]]


def load(clicks,tags,subset=None):
    for path,h in zip((clicks,tags),HASHES):
        with open(path,'rb') as f:
            assert file_digest(f,'sha256').hexdigest()==h
    names = {s.split()[1].strip('"') for s in Path(tags).read_text().splitlines()[1:]}
    assert len(names)==118
    if subset is not None:
        names &= set(subset)
    marks = {('"'+n+'"').encode():(array('d'),array('d')) for n in names}
    with open(clicks,'rb') as source:
        next(source)
        for line in source:
            _,s,k,z = line.split()
            if k in marks and z!=b'NA':
                ts,ds = marks[k]
                ts.append(float(s))
                ds.append(float(z))
    out = {}
    for key in sorted(marks):
        name = key.decode().strip('"')
        ts,ds = marks[key]
        t,i = np.unique(np.asarray(ts),return_index=True)
        z = np.asarray(ds)[i]
        lo = {'sw02_254a':15036,'sw02_254b':17469,'sw02_254c':17145}.get(name,-np.inf)
        use = (t>=lo)&(t<=(30625 if name=='sw14_106a' else np.inf))
        out[name] = t[use],z[use]
    return out


def summaries(t,z):
    # One pass within each gap-delimited run.
    for n,indices in enumerate(np.split(np.arange(len(t)),np.where(np.diff(t)>300)[0]+1)):
        if len(indices)<200:
            continue
        ts,depth = t[indices],z[indices]
        gap = np.diff(ts)
        minutes = ((ts[1:]-ts[0])//60).astype(int)
        ok = np.flatnonzero((gap>.3)&(gap<2)&(depth[1:]>150)&(minutes>=5))
        for part in np.split(ok,np.flatnonzero(np.diff(minutes[ok]))+1):
            if len(part)>=15:
                yield n,ts[0]+60*minutes[part[0]],np.log(np.median(gap[part])),np.log(np.median(depth[1:][part]))


def hunts(streams):
    blocks = []
    for k,(t,z) in streams.items():
        rows = list(summaries(t,z))
        if rows:
            blocks.append((k,np.array(rows)))
    xx = np.zeros((2,2))
    xy = np.zeros(2)
    def design(mat):
        v = mat[:,3]-6
        return np.column_stack((v,v*v))
    for k,mat in blocks:
        x = design(mat)
        x -= x.mean(axis=0)
        xx += x.T@x
        xy += x.T@(mat[:,2]-mat[:,2].mean())
    beta = np.linalg.solve(xx,xy)
    result = defaultdict(list)
    for k,mat in blocks:
        if k not in STARTS:
            continue
        y = mat[:,2]-design(mat)@beta
        for group in np.unique(mat[:,0]):
            m = mat[:,0]==group
            if m.sum()>=10:
                u = mat[m,1]
                result[k].append((F(float(u[0])),F(float(u[-1])),float(y[m].mean())))
    return result


def intervals(h,a,b):
    offset = F(str(STARTS[b]))-F(str(STARTS[a]))
    for i,(x,y,_) in enumerate(h[a]):
        for j,(u,v,_) in enumerate(h[b]):
            if min(y-x,v-u)>=300:
                yield i,j,x+300-v-offset,y-300-u-offset


def matched(edges,shift):
    return tuple((i,j) for i,j,lo,hi in edges if lo<=shift<=hi)


def score(h,sets):
    parts = []
    for (a,b),m in zip(PAIRS,sets):
        if len(m)>=4:
            r = np.corrcoef([h[a][i][2] for i,j in m],[h[b][j][2] for i,j in m])[0,1]
            parts.append((a,b,len(m),float(r)))
    return parts,sum((n-1)*r for a,b,n,r in parts)/sum(n-1 for a,b,n,r in parts)


if __name__=='__main__':
    H = hunts(load(*sys.argv[1:]))
    E = [list(intervals(H,*p)) for p in PAIRS]
    M = [matched(e,0) for e in E]
    parts,r = score(H,M)
    print('baseline',len(parts),sum(x[2] for x in parts),round(r,8))
    for a,b,n,c in parts:
        print(a,b,n,round(c,8))
    assert [n for a,b,n,c in parts]==[5,13,7,5,5,7]
    assert [round(c,2) for a,b,n,c in parts]==[.65,.35,.85,-.38,-.04,.55] and round(r,2)==.37
    for inclusive in (False,True):
        masks = []
        for edges in E[:2]:
            walls = {F(-60),F(60),F(0)}
            for _,_,a,b in edges:
                walls.update(x for x in (a,b) if abs(x)<=60)
            tests = walls|{(a+b)/2 for a,b in pairwise(sorted(walls))}
            masks.append({matched(edges,v) for v in tests if inclusive or abs(v)<60})
        stats = [score(H,[a,b]+M[2:]) for a,b in product(*masks)]
        values = [x[1] for x in stats]
        print('closed' if inclusive else 'interior','distinct per date',*[len(s) for s in masks],
              'sets',len(stats),'pair counts',sorted({len(p) for p,v in stats}),
              'hunt counts',sorted({sum(n for a,b,n,c in p) for p,v in stats}),
              'range',round(min(values),8),round(max(values),8))
