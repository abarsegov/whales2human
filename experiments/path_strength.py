"""PS-01. python path_strength.py S19A.csv S06_directory [...]"""
from collections import defaultdict,Counter
from dataclasses import dataclass
from pathlib import Path
from hashlib import sha256
from math import floor,fsum
import csv,sys
import numpy as np
from scipy.io import loadmat

PINS = {
    "078a": "d5ddb1935a153bfd8e9d95d2ba59e22f3a9465989e3c7f15a3b68f5ace7a011c",
    "078c": "88f7fb43f9a8c70a68f669f66cdd297755e5afd86631bfeb2da7005da54e9704",
    "090a": "3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371",
    "090b": "277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8",
    "091a": "f8a49612a76605918ee1876c7d5b16911c81ad5a3e2c3ced080f019aa879d82e",
    "091b": "b7baa5cc481c90b2492d3cb0ade81c56fd33735ef0a8d885e965e5388c059853"
}
DAYS = [('078a','078c',2466.838),('090a','090b',1449.715),('091a','091b',2000.202)]

@dataclass(frozen=True)
class Mark:
    line:int
    t:float
    gaps:tuple
    role:int
    @property
    def end(self): return self.t+sum(self.gaps)

def load(file,dirs):
    assert sha256(file.read_bytes()).hexdigest()=='17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
    calls = defaultdict(list)
    with file.open(encoding='utf-8-sig') as f:
        for line,row in enumerate(csv.DictReader(f),2):
            k = row['Tag'][2:]
            if k not in PINS or int(row['nClicks'])!=5: continue
            gaps = tuple(float(row['ICI'+str(i)]) for i in range(1,5))
            if min(gaps)<=0: continue
            role = 0
            if row['Focal']=='1.0' and row['Whale']=='1': role = 1
            if row['Focal']=='0.0' and row['Whale'] not in ('1',''): role = -1
            calls[k].append(Mark(line,float(row['TsTo']),gaps,role))
    axes = {}
    for k,pin in PINS.items():
        name = 'sw15_'+k+'prh10.mat'
        path = next(d/name for d in dirs if (d/name).exists())
        assert sha256(path.read_bytes()).hexdigest()==pin
        data = loadmat(path,variable_names=['fs','head','pitch'],squeeze_me=True)
        assert data['fs']==10
        end = {'078a':355700,'090b':324550}.get(k)
        p,h = (data[x][:end].astype(float) for x in ('pitch','head'))
        axes[k] = np.stack([np.sin(p),np.cos(p)*np.sin(h),np.cos(p)*np.cos(h)],axis=1)
    return calls,axes

def geometry(axis,stop):
    assert 59<=stop<len(axis)
    v = axis[stop-59:stop+1].reshape(6,10,3).mean(axis=1)
    norm = np.linalg.norm(v,axis=1)
    assert min(norm)>=.5 and np.isfinite(norm).all()
    v /= norm[:,None]
    # Direct spherical arc via cross and dot products.
    def arc(x,y):
        return np.rad2deg(np.arctan2(np.linalg.norm(np.cross(x,y),axis=-1),np.sum(x*y,axis=-1)))
    distance = arc(v[1:],v[:-1]).sum()
    return float((distance-arc(v[0],v[-1]))/(distance+5))

@dataclass(frozen=True)
class Case:
    day:str
    a:str
    b:str
    first:int
    second:int
    s:int
    t:int
    da:float
    db:float
    m:float
    y:float

def reconstruct(calls,axes):
    counts = Counter()
    rows = []
    for left,right,lag in DAYS:
        for k in (left,right): assert any(m.role==1 for m in calls[k])
        pool = [(x,y) for x in calls[left] for y in calls[right]
                if all(abs(i-j)<=.002000000001 for i,j in zip(x.gaps,y.gaps))]
        ambiguous = {v for x,y in pool if x.role==y.role==1 for v in (x,y)}
        timed = [(x,y) for x,y in pool if max(abs(x.t-y.t-lag),abs(x.end-y.end-lag))<=.5]
        degree = Counter(v for pair in timed for v in pair)
        valid = [(x,y) for x,y in timed if x.role*y.role==-1 and
                 all(degree[v]==1 and v not in ambiguous for v in (x,y))]
        counts['linked'] += len(valid)
        for a,b in ((left,right),(right,left)):
            pairs = [(x,y) if a==left else (y,x) for x,y in valid]
            pairs = [(x,y) for x,y in pairs if x.role==1]
            last = -1000
            for x,y in sorted(pairs,key=lambda r:(floor(10*(r[1].end+1)),r[1].line)):
                prev = [(u,v) for u,v in pairs if 0<=x.t-u.end<=60 and v.end<=y.t]
                if not prev:
                    counts['no prior'] += 1
                    continue
                u,v = max(prev,key=lambda p:(p[0].end,p[0].line,p[1].line))
                s,t = floor(x.end*10),floor((y.end+1)*10)
                if t-last<50:
                    counts['spacing'] += 1
                    continue
                last = t
                m = .25*geometry(axes[a],s)+.75*geometry(axes[b],t)
                rows.append(Case(a[:3],a,b,x.line,y.line,s,t,sum(x.gaps)-sum(u.gaps),
                                 sum(y.gaps)-sum(v.gaps),m,geometry(axes[b],t+50)))
    print('selection',dict(counts))
    assert (counts['linked'],counts['no prior'],counts['spacing'])==(123,21,34)
    return rows

def bounds(rows,pooled=False):
    n = Counter(r.day for r in rows)
    w = np.array([1/len(rows) if pooled else 1/(len(n)*n[r.day]) for r in rows])
    d = np.array([1-r.m if r.da>0 else 0 for r in rows])
    residual = np.array([r.y-r.m for r in rows])
    def gain(u): return float(w@(abs(residual)-abs(residual-u*d)))
    slope = float(w@(d*np.where(residual>0,1,-1)))
    k = d>0
    knots = residual[k]/d[k]
    vertices = np.unique(np.clip(np.r_[0,knots,1],0,1))
    gains = np.array([gain(u) for u in vertices])
    best = int(np.argmax(gains))
    med = 0
    if k.any():
        weights = (w*d)[k]
        order = np.argsort(knots)
        pos = np.searchsorted(weights[order].cumsum(),weights.sum()/2)
        med = float(np.clip(knots[order[pos]],0,1))
    direct = fsum(weight*(abs(r.m-r.y)-abs(r.m+med*(1-r.m)*(r.da>0)-r.y)) for weight,r in zip(w,rows))
    assert abs(direct-gains[best])<1e-10
    end = 0.
    if slope>0:
        end = 1.
        for j in range(1,len(vertices)):
            if gains[j]<=0:
                end = vertices[j-1]+(vertices[j]-vertices[j-1])*gains[j-1]/(gains[j-1]-gains[j])
                break
    return np.array([slope,vertices[best],gains[best],gain(.2),end],dtype=float)

def check(rows):
    n = Counter(r.day for r in rows)
    base = [abs(r.y-r.m) for r in rows]
    cue = [abs(r.y-(r.m+.2*(1-r.m)*(r.da>0))) for r in rows]
    state = [len(rows),sum(r.da>0 for r in rows)]+[sum(np.sign(np.subtract(base,cue))==v) for v in (1,0,-1)]
    errors = [fsum(x/n[r.day]/len(n) for r,x in zip(rows,v)) for v in (base,cue)]
    print('n longer W T L',*state,'errors',*errors)
    assert state==[68,37,21,31,16] and max(abs(np.array(errors)-[.189543836,.195463610]))<1e-8
    for i,r in enumerate(rows):
        if r.second==1482:
            print('1482 change ms A B',r.da*1000,r.db*1000,'gain and contribution',base[i]-cue[i],(base[i]-cue[i])/n[r.day]/len(n))

if __name__=='__main__':
    file,*dirs = map(Path,sys.argv[1:])
    rows = reconstruct(*load(file,dirs))
    check(rows)
    print('group n longer slope optimal_u max_gain gain_at_.2 positive_until')
    sets = [('all',rows),('pooled',rows),('without1482',[r for r in rows if r.second!=1482])]
    for day in sorted({r.day for r in rows}):
        sets.extend([(day,[r for r in rows if r.day==day]),('omit'+day,[r for r in rows if r.day!=day])])
    ends = []
    for label,group in sets:
        ans = bounds(group,label=='pooled')
        print(label,len(group),sum(r.da>0 for r in group),*['%.10f'%v for v in ans])
        if label=='all' or label.startswith('omit'): ends.append(ans[-1])
    print('common positive to',float(min(ends)))
