"""KC5. Predict the two log-gap second differences on the next focal prefix."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from dataclasses import replace
from hashlib import sha256
import itertools
import math
from pathlib import Path
import re
import runpy
import sys

if not __debug__:
    raise RuntimeError("Enable assertions")
stage, input_a, input_b = sys.argv[1:]
assert stage in ('coverage', 'test', 'primary', 'stress', 'all')
root = Path(__file__).parent
reader = root / "recheck-third-click-partner-late-contour/score.py"
blob = reader.read_bytes().replace(b'\r\n', b'\n')
assert sha256(blob).hexdigest()=='b6bfed248a13fa944810af3cef77433ff44582048d89ccef949ad3dc7a323405'
src = runpy.run_path(str(reader))
import numpy as np

views, quiet, low = (src[k] for k in ('VIEWS','QUIET','MIN_GAP'))
streams, removed = src['load']([Path(input_a),Path(input_b)])


def group(date):
    return '2015-03-31' if date == '2015-04-01' else date


def transform(h):
    a,b,c,d = h
    return (sum(h)/4,(-3*a-b+c+3*d)/10,a-2*b+c,b-2*c+d)


def shape(row, section, cutoff, strict=False):
    if len(row.clicks) < 5 or row.clicks[4] > cutoff or (strict and row.clicks[4] == cutoff):
        return None
    gaps = [b-a for a,b in zip(row.clicks[:4],row.clicks[1:5])]
    if min(gaps)<low or section.conflict(row,range(5),cutoff,strict):
        return None
    return transform([math.log(float(x)) for x in gaps])


def context(s, a, t):
    end = a.start
    u,v = bisect_left(s.starts,end-60),bisect_left(s.starts,end)
    history = {}
    for row in reversed(s.marks[u:v]):
        if row.role not in (a.role,1) or row.role in history:
            continue
        seen = bisect_left(row.clicks,end)
        if end-row.clicks[seen-1] <= quiet:
            continue
        h = shape(row,s,end,True)
        if h is not None:
            history[row.role] = (1,)+h
    activity = bisect_left(s.starts,t)-bisect_left(s.starts,t-10)
    return (activity,)+history.get(a.role,(0,)*5)+history.get(1,(0,)*5)


def issue(s):
    taken = set()
    marks = sorted((m.clicks[4],m.line,m) for m in s.marks
                   if m.role and m.role>1 and len(m.clicks)>=5)
    for t, block in itertools.groupby(marks,lambda item:item[0]):
        i = bisect_right(s.boundary_times,t)-1
        if i<0:
            continue
        b = s.boundaries[i]
        if (b.role!=1 or b.line in taken or b.start==t or t-b.start>30
                or (i and b.start==s.boundary_times[i-1])):
            continue
        valid = []
        for _,_,a in block:
            if b.start>=a.start:
                continue
            n = bisect_left(b.clicks,a.start)
            if (n<2 or b.clicks[1]-b.start<low or a.start-b.clicks[n-1]<=quiet
                    or s.conflict(b,range(2),a.start,strict=True)):
                continue
            h = shape(a,s,t)
            if h is not None:
                valid.append((a,h))
        if len(valid)!=1:
            continue
        a,h = valid[0]
        taken.add(b.line)
        baseline = h[:2]+(math.log1p(float(t-b.start)),)+context(s,a,t)
        yield t,a.line,b.line,baseline,h[2:]


def link(s,t):
    i = bisect_right(s.boundary_times,t)
    if i>=len(s.boundaries) or s.boundary_times[i]>t+20:
        return ('edge' if s.click_times[-1]<t+20 else 'absent'),None,None
    b = s.boundaries[i]
    if b.role!=1 or (i+1<len(s.boundaries) and s.boundary_times[i+1]==b.start):
        return 'ambiguous',None,None
    if len(b.clicks)<5:
        return 'short',None,None
    h = shape(b,s,b.clicks[4])
    if h is None:
        return 'conflict/gap',None,None
    return 'scored',b.line,h[2:]


def fingerprint(pairs):
    value = '\n'.join('%d:%d'%p for p in sorted(pairs))
    return sha256(value.encode()).hexdigest()


def collect(alternate=False, show=False):
    issued,scored,rows = [],[],[]
    counts = {d:Counter() for d in views}
    mapping = {d:v[int(alternate and len(v)>1)] for d,v in views.items()}
    for (date,tag,rec), marks in sorted(streams.items()):
        if tag!=mapping[date]:
            continue
        lookup = {m.line:m for m in marks}
        s = src['Section'](marks)
        for event in issue(s):
            t,line,anchor,x,q = event
            # Remove every post-landmark click and onset, and the type field.
            cut = [replace(m,clicks=m.clicks[:bisect_right(m.clicks,t)],kind='')
                   for m in marks if m.start<=t]
            assert event==list(issue(src['Section'](cut)))[-1]
            issued.append((line,anchor))
            reason,target,y = link(s,t)
            counts[date][reason] += 1
            if y is not None:
                scored.append((line,target))
                a = lookup[line]
                rows.append((group(date),x,q,y,(date,tag,rec,a.role),a.kind))
    assert len(set(i for i,j in issued))==len(set(j for i,j in issued))==len(issued)
    assert len(set(j for i,j in scored))==len(scored)
    if show:
        keys = 'scored short ambiguous conflict/gap absent edge'.split()
        print('KC5-01 date issued',*keys)
        for d,c in counts.items():
            print(d,sum(c.values()),*[c[k] for k in keys])
        c = sum(counts.values(),Counter())
        print('total',sum(c.values()),*[c[k] for k in keys])
        print('issued',fingerprint(issued))
        print('scored',fingerprint(scored))
        print('history A B',*[sum(r[1][k] for r in rows) for k in (4,9)])
    return rows, mapping


def support(rows):
    sizes = Counter(r[0] for r in rows)
    return len(rows)>=30 and sum(n>=3 for n in sizes.values())>=5


cases, mapping = collect(show=True)
print('support',len(cases),len(set(r[0] for r in cases)),support(cases))
if stage=='coverage' or not support(cases):
    sys.exit(0)

def arrays(rows,typed=False):
    g = np.array([r[0] for r in rows])
    x,q,y = [np.array([r[k] for r in rows],float) for k in (1,2,3)]
    if typed:
        z = np.array([r[5] for r in rows])
        x = np.column_stack((x,(z[:,None]==np.unique(z)).astype(float)))
    return g,x,q,y


def model(train,test,x,y,weights,check):
    z,v = x[train],y[train]
    w = weights[train]
    w = w/w.sum()
    mu = w@z
    scale = np.sqrt(w@((z-mu)**2))
    scale[np.ptp(z,axis=0)==0] = 1
    z = (z-mu)/scale
    u = (x[test]-mu)/scale
    center = w@v
    reg = .1*np.eye(z.shape[1])
    beta = np.linalg.solve(z.T@(w[:,None]*z)+reg,z.T@(w[:,None]*(v-center)))
    fit = center+u@beta
    if check:
        a = np.sqrt(w[:,None])
        design = np.vstack([np.column_stack([a,a*z]),np.column_stack([np.zeros(len(reg)),np.sqrt(reg)])])
        target = np.vstack([a*v,np.zeros((len(reg),2))])
        ref = np.linalg.lstsq(design,target,rcond=None)[0]
        np.testing.assert_allclose(fit,np.column_stack([np.ones(len(u)),u])@ref,atol=1e-10,rtol=0)
    return fit


def folds(data,exclude=None,check=False):
    g,x,q,y = data
    sizes = Counter(g)
    w = np.array([1/sizes[k] for k in g])
    full = np.column_stack([x,q])
    table = {}
    for k in sorted(sizes):
        train,test = g!=k,g==k
        if exclude is not None:
            train &= np.array([not (exclude[j]&exclude[k]) for j in g])
        if len(set(g[train]))<3:
            continue
        loss = [np.mean(np.sum((y[test]-model(train,test,m,y,w,check))**2,axis=1)) for m in (x,full)]
        table[str(k)] = (int(test.sum()),*loss,np.mean(np.sum(y[test]**2,axis=1)))
    return table


def means(table):
    return np.mean(list(table.values()),axis=0)[1:]


def delta(t):
    b,f,_ = means(t)
    return 100*(1-f/b)


def scaled(x):
    sd = np.std(x,axis=0)
    return (x-np.mean(x,axis=0))/np.where(sd==0,1,sd)


def control(data):
    g,x,q,_ = data
    rng = np.random.default_rng(26505)
    runs = []
    for _ in range(100):
        base = scaled(x[:,:2])+rng.standard_normal(q.shape)
        runs.append([delta(folds((g,x,q,base+signal*scaled(q)))) for signal in (0,1)])
    for label,col in zip(('shared-only','planted'),np.array(runs).T):
        print(label,'2.5%, median, 97.5%, >=5% out of 100',*['%.5f'%v for v in np.percentile(col,[2.5,50,97.5])],sum(col>=5))


def checks():
    rng = np.random.default_rng(26502)
    h = rng.normal(size=(100,4))
    shifted = h+rng.normal(size=(100,1))+np.arange(4)*rng.normal(size=(100,1))
    np.testing.assert_allclose([transform(r)[2:] for r in h],[transform(r)[2:] for r in shifted],rtol=0,atol=1e-12)
    g = np.repeat(np.arange(10),10)
    q = rng.normal(size=(100,2))
    x = np.column_stack((rng.normal(size=(100,14)),np.ones(100)))
    t = folds((g,x,q,q[:,::-1]),check=True)
    assert delta(t)>80
    print('KC5-02 affine, strong planted cue and augmented solve passed, gain %.5f'%delta(t))


def primary(data):
    g,x,q,y = data
    t = folds(data,check=True)
    assert len(t)==len(set(g))
    print('KC5-03 group n base plus zero gain_pct refit_without_group_pct')
    deletions = []
    for k,r in t.items():
        keep = g!=k
        deletions.append(delta(folds(tuple(a[keep] for a in data),check=True)))
        print(k,r[0],*['%.8f'%v for v in r[1:]],'%.5f'%delta({k:r}),'%.5f'%deletions[-1])
    print('group means',*['%.8f'%v for v in means(t)])
    print('gain %.5f wins %d/%d min_deletion %.5f'%(delta(t),sum(row[2]<row[1] for row in t.values()),len(t),min(deletions)))
    idx = np.random.default_rng(26503).integers(len(t),size=(10000,len(t)))
    b,f = np.array(list(t.values()))[idx].mean(axis=1)[:,1:3].T
    print('95%% paired group interval %.5f %.5f'%tuple(np.percentile(100*(1-f/b),[2.5,97.5])))


data = arrays(cases)
checks()
if stage=='test':
    sys.exit(0)
if stage in ('all','primary'):
    primary(data)

def rotate(rows,data):
    g,x,q,y = data
    blocks = defaultdict(list)
    for i,row in enumerate(rows):
        blocks[row[4]].append(i)
    rng = np.random.default_rng(26504)
    gain = delta(folds(data))
    scores = []
    for _ in range(499):
        perm = q.copy()
        for idx in blocks.values():
            perm[idx] = q[np.roll(idx,rng.integers(len(idx)))]
        scores.append(delta(folds((g,x,perm,y))))
    hits = sum(v>=gain-1e-10 for v in scores)
    print('KC5-04 movable',sum(len(i) for i in blocks.values() if len(i)>1),
          'of',len(rows),'exceed',hits,'of 499, plus-one %.5f'%((1+hits)/500))
    print('rotation 2.5%, median, 97.5%',*['%.5f'%v for v in np.percentile(scores,[2.5,50,97.5])])


def recorded_ids(mapping):
    tags = {t:group(d) for d,t in mapping.items()}
    out = {u:set() for u in tags.values()}
    with open(input_a,encoding='utf-8-sig',newline='') as f:
        for row in csv.DictReader(f):
            code = row['IDN'].strip()
            if (row['Tag'] in tags and src['number'](row['Focal'])==1
                    and re.fullmatch('[0-9]{4}',code) and code!='0000'):
                out[tags[row['Tag']]].add(code)
    return out


def contrast(label,rows,types=False,ids=None):
    if not rows:
        print(label,'empty')
        return
    t = folds(arrays(rows,types),exclude=ids,check=True)
    kept = [r for r in rows if r[0] in t]
    print(label,len(kept),'of',len(rows),'groups',len(t),'support',support(kept),
          'gain %.5f'%delta(t) if t else 'no score')


if stage in ('stress','all'):
    rotate(cases,data)
    alt,_ = collect(alternate=True)
    contrast('alternate',alt)
    contrast('retrospective type',cases,types=True)
    ids = recorded_ids(mapping)
    groups = sorted(set(r[0] for r in cases))
    links = sum(bool(ids[a]&ids[b]) for a,b in itertools.combinations(groups,2))
    print('groups with a focal code',sum(bool(ids[k]) for k in groups),'linked pairs',links)
    contrast('exclude shared codes',cases,ids=ids)
    control(data)
