"""FL106. Pair contrasts from early kinematics with nested group exclusions."""
from dataclasses import dataclass
from math import floor,fsum,log,sqrt
from pathlib import Path
import re
from statistics import mean
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from offsets import ROOT,TAGS,find,sources,weight

GROUPS = (('sw061b',),('sw078a','sw085a','sw090a'),('sw119a','sw119b'))
BLOCKS = frozenset(range(3))
GROUP = {tag:i for i,tags in enumerate(GROUPS) for tag in tags}
assert sorted(GROUP)==list(TAGS)


def load_accel(s,folders,tag,tr):
    # sources() already authenticated the plan, the tag and the pressure file.
    plan = (ROOT/'experiments/still-listener-coda/plan.md').read_text(encoding='utf8')
    name,digest = re.findall(r'`(?:S06/)?('+tr.tag+r'[^`/\s]+\.mat)` \| `([a-f0-9]{64})`',plan)[0]
    data = s.s06.loadmat(find(folders,name,digest),variable_names=['A','fs'],repair=('faults','end'))
    arr = np.asarray(data['A'],dtype=float)
    assert arr.shape==(len(tr.z),3) and data['fs'].item()==tr.fs
    return arr


def features(z,a,f,u,span):
    j = floor(u*f)
    h = [z[j]]+[z[j]-z[floor((u-d)*f)] for d in (2,10,30,span)]
    chunks = [a[floor((u-b)*f)+1:floor((u-e)*f)+1] for b,e in [(5,0),(30,5)]]
    assert all(len(v)>=2 for v in chunks)
    for v in chunks:
        d = np.diff(v,axis=0)
        h.append(log(sqrt(np.sum(d*d,axis=1).mean())+1e-8))
    h.append(np.linalg.norm(chunks[0].mean(axis=0)-chunks[1].mean(axis=0)))
    assert np.isfinite(h).all()
    return np.array(h)


def check_prefix(tr,a,u,h,span):
    # Construct the prefix before recomputing with an independent slice loop.
    f = tr.fs
    j = floor(u*f)
    z = tr.z[:j+1]
    v = a[:j+1]
    assert np.array_equal(features(z,v,f,u,span),h)
    assert np.array_equal(features(z,v*[1.,-1.,1.],f,u,span),h)
    ref = [tr.at(u)]+[tr.at(u)-tr.at(u-d) for d in (2,10,30,span)]
    av = []
    for start,end in [(5,0),(30,5)]:
        rows = range(floor((u-start)*f)+1,floor((u-end)*f)+1)
        av.append([mean(float(v[i,l]) for i in rows) for l in range(3)])
        total = fsum((v[i,l]-v[i-1,l])**2 for i in rows[1:] for l in range(3))
        ref.append(log(sqrt(total/(len(rows)-1))+1e-8))
    ref.append(sqrt(fsum((x-y)**2 for x,y in zip(*av))))
    assert np.allclose(h,ref,atol=1e-10,rtol=0)


@dataclass
class Pair:
    tag: str
    lines: tuple
    x: np.ndarray
    d: float
    r: float


def prepare(args,span=120):
    assert span in (60,120)
    s,tracks,raw,schedules,_ = sources(*args)
    training = {}
    cases = []
    for tag in TAGS:
        tr = tracks[tag]
        a = load_accel(s,args[2:],tag,tr)
        xy = []
        for u in range(span,floor(len(tr.z)/tr.fs)+60,60):
            if not tr.covered(u-span,u+35) or tr.history(u)!='still':
                continue
            x = features(tr.z,a,tr.fs,u,span)
            xy.append((x,tr.at(u+35)-tr.at(u+5)))
        training[tag] = xy
        print(tag,'clock training rows',len(xy))
        rows = {}
        for i,r in raw.items():
            if r['Tag']==tag and r['Focal']:
                key = float(r['TsTo'])+float(r['Duration']),int(float(r['Focal']))
                rows.setdefault(key,[]).append((i,float(r['TsTo'])))
        ts = schedules['parent'][tag]
        for t0,t1 in zip(ts[::2],ts[1::2]):
            lines,h,d,b = [],[],[],[]
            for k,t in enumerate((t0,t1)):
                assert len(rows[t,k])==1
                i,onset = rows[t,k][0]
                u = t-5.
                assert u<onset
                assert tr.covered(u-span,t+30), ("history",tag,i,span)
                feat = features(tr.z,a,tr.fs,u,span)
                check_prefix(tr,a,u,feat,span)
                lines.append(i)
                h.append(feat)
                d.append(tr.at(t+30)-tr.at(t))
                b.append(tr.at(t)-tr.at(t-30))
            cases.append(Pair(tag,tuple(lines),h[0]-h[1],d[0]-d[1],(d[0]-b[0])-(d[1]-b[1])))
    assert len(cases)==15
    return training,cases


def fit(training,include,p):
    assert include and include<BLOCKS
    xx,yy,ww = [],[],[]
    for k in sorted(include):
        tags = [tag for tag in GROUPS[k] if training[tag]]
        assert tags
        for tag,w in weight(tags).items():
            assert GROUP[tag] in include
            for x,y in training[tag]:
                xx.append(x[:p])
                yy.append(y)
                ww.append(w/len(training[tag])/len(include))
    x,y,w = map(np.asarray,(xx,yy,ww))
    assert abs(fsum(w)-1)<1e-12 and np.isfinite(y).all()
    centered = x-w@x
    sd = np.sqrt(w@(centered**2))
    assert np.all(sd>0)
    z = centered/sd
    beta = np.linalg.solve(z.T@(w[:,None]*z)+.1*np.eye(p),z.T@(w*(y-w@y)))
    design = np.column_stack((np.ones(len(x)),z))
    aug = np.vstack((np.sqrt(w[:,None])*design,sqrt(.1)*np.eye(p+1)[1:]))
    ref = np.linalg.lstsq(aug,np.r_[np.sqrt(w)*y,np.zeros(p)],rcond=None)[0]
    assert np.allclose(ref,np.r_[w@y,beta],atol=1e-9,rtol=1e-10)
    return beta/sd


def avg(rows,fn):
    tags = sorted(set(r.tag for r in rows))
    return fsum(v*mean(float(fn(r)) for r in rows if r.tag==t) for t,v in weight(tags).items())


def forecasts(training,rows):
    preds = {}
    delta = []
    for k in sorted(BLOCKS):
        train = BLOCKS-{k}
        bp,bm = [fit(training,train,p) for p in (5,8)]
        raw,extras = [],[]
        for j in sorted(train):
            inner = train-{j}
            assert not {k,j}&inner and len(inner)==1
            bi = fit(training,inner,8)
            cal = [r for r in rows if GROUP[r.tag]==j]
            raw.append(avg(cal,lambda r:r.d))
            extras.append(avg(cal,lambda r:r.d-r.x@bi))
        c,l = mean(extras),mean(raw)
        delta.append(c)
        print('held',k,'inner residuals %+.6f %+.6f'%tuple(extras),
              'correction %+.6f label %+.6f'%(c,l))
        for r in rows:
            if GROUP[r.tag]!=k:
                continue
            m = float(r.x@bm)
            assert r.lines not in preds
            preds[r.lines] = dict(Z=0.,P=float(r.x[:5]@bp),M=m,L=l,C=m+c)
    return preds,delta


def run(args,span=120):
    training,rows = prepare(args,span)
    pred,delta = forecasts(training,rows)
    methods = ('Z','P','M','L','C')
    blocks = [[r for r in rows if GROUP[r.tag]==k] for k in sorted(BLOCKS)]
    days = {d:[r for r in rows if r.tag[2:5]==d] for d in sorted(set(t[2:5] for t in TAGS))}
    assert len(pred)==15 and len(days)==5
    assert abs(avg(rows,lambda r:r.r)-2.677)<.0006
    print('original R %+.8f'%avg(rows,lambda r:r.r),'D %+.8f'%avg(rows,lambda r:r.d))
    for r in rows:
        print(r.tag,'%d/%d'%r.lines,'D %+.6f'%r.d,
              *('%s %+.6f'%(m,pred[r.lines][m]) for m in methods[1:]))
    def score(sub):
        return np.asarray([avg(sub,lambda r:abs(r.d-pred[r.lines][m])) for m in methods])
    def show(key,val):
        print('MAE',key,*('%.7f'%x for x in val))
    print('order',*methods)
    for d,v in days.items():
        show('day '+d,score(v))
    by = np.vstack([score(b) for b in blocks])
    for k,x in enumerate(by):
        show('held '+str(k),x)
    overall = by.mean(axis=0)
    show('equal block',overall)
    show('equal date',score(rows))
    show('equal date omit March 2',score(blocks[1]+blocks[2]))
    show('equal block omit March 2',by[1:].mean(axis=0))
    for m in methods:
        print(m,'strict direction',sum(pred[r.lines][m]*r.d>0 for r in rows),'of 15',
              'remaining R equal date %+.7f'%avg(rows,lambda r:r.r-pred[r.lines][m]))
    z,p,m,l,c = overall
    print('prior movement passes',m<=.95*min(z,p) and np.all(by[:,2]<np.minimum(by[:,0],by[:,1])))
    print('label correction passes',c<=.95*min(m,l) and np.all(by[:,4]<by[:,2]) and min(delta)>0)
    print('prefix, reflection, augmented least squares and component checks passed')


if __name__=='__main__':
    run(sys.argv[1:])
