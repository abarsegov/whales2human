"""Sensitivity to affine, bounded annotation-to-grid drift on known pairs."""
from contextlib import redirect_stdout
import copy
from dataclasses import replace
from fractions import Fraction as Q
from hashlib import sha256
from io import StringIO
from itertools import product, combinations
from math import prod
from pathlib import Path
import runpy
import sys

import numpy as np

if not __debug__:
    raise ValueError('assertions required')
phase,parent,early,late,events = sys.argv[1:]
assert phase in ('replay','geometry','score','all')
parent = Path(parent)/'experiments'
for name,expected in {
    'buzz-side/clock.py':'b5521ff532d90894988673e1fc50a1ab060fb585ff444f2c5a5f9d534bc878d8',
    'buzz-side/check.py':'15146bbb516bb19322f9c5a5799ed8ad0a5c7213f668eeab04e14b2afd576dc7',
    'buzz-side/score.py':'0b16ddaedc655669e0148cfb17e2caac0752423da3a6479a235b32bab28fe30b',
    'buzz-within/score.py':'56712379106c6067cdf9b1f991883dc7903d9ac17e6327a3efd2e7665c22e821',
    'buzz-direction/score.py':'94be97fc5e54218378c7e66dc8e76514d505f4cfdeccd59acbb6ecde3c70d831',
}.items():
    src = (parent/name).read_bytes().replace(b'\r\n',b'\n').rstrip()+b'\n'
    assert sha256(src).hexdigest()==expected,name
poly = runpy.run_path(str(Path(__file__).with_name('clock_polygons.py')))['patterns']
p = runpy.run_path(str(parent/'buzz-side/clock.py'))
s,pairs = p['SCORE'],p['PAIRS']


class Files:
    def __truediv__(self,file):
        return Path({'Manuscript_mtab_etab.Rd':early,'Supplementary_data.Rdata':late}[file])


def quiet(fn,*args):
    with redirect_stdout(StringIO()):
        return fn(*args)


raw = s['parent']['source']['read'](Files(),False)
starts = p['read_starts'](Path(events))
tags = raw.copy()
for k,series in starts.items():
    tags[k] = p['rebin'](raw[k],[t for _,t in series])
    x,y = raw[k].mark,tags[k].mark
    assert np.array_equal(np.isnan(x),np.isnan(y))
    assert not np.any((x==1)&(y==0))
    assert int(((x==0)&(y==1)).sum())=={'244a':140,'255b':117}.get(k,0)
train = s['design']([(names,quiet(s['windows'],raw,names)) for names in s['EARLY'].values()])
assert len(train)==1458
print('AC-01 fit',len(train)//2,'repairs 140 117 drops 0')
for label,sample,decision in [('original',raw,'RETIRE'),('UTC',tags,'CANDIDATE')]:
    out = StringIO()
    with redirect_stdout(out):
        p['direct'](label,sample,train,decision)
    text = out.getvalue()
    print(text,end='')
    if label=='UTC':
        assert text.startswith('UTC 1121 singles 556 H-F, C-F +0.019960698 +0.009462888')
if phase=='replay':
    sys.exit(0)

def sample(values):
    cuts = sorted({Q(-1000),Q(1000)}|{v for v in values if abs(v)<=1000})
    return cuts+[(x+y)/2 for x,y in zip(cuts,cuts[1:])]


def sweep(lines):
    # Within each open vertical strip the order of all thresholds is fixed.
    # Check point slices too, including corners and coinciding thresholds.
    cuts = []
    for a,b,c in lines:
        if a:
            cuts.extend([Q(c-1000*b,a),Q(c+1000*b,a)])
    for (a,b,c),(d,e,f) in combinations(lines,2):
        if a*e!=b*d:
            cuts.append(Q(c*e-b*f,a*e-b*d))
    witnesses = {}
    for u in sample(cuts):
        for v in sample((c-a*u)/b for a,b,c in lines if b):
            sides = tuple(a*u+b*v>=c for a,b,c in lines)
            witnesses.setdefault(sides,(u,v))
    assert set(witnesses)==poly(lines)
    return witnesses


for example in [[],[(2,0,2000),(0,3,3000),(1,1,2000)],
                [(0,1,0),(0,2,0),(1,0,0),(1,1,0),(2,1,0),(1,1,-2000)]]:
    sweep(example)


def mask(k,used):
    orig = tags[k]
    start = int(orig.t[0])*100
    stop = start+60000*len(orig.t)
    times = [int(t) for _,t in starts[k]]
    left,right = min(start,min(times)),max(stop,max(times))
    span = right-left
    assert span>2000
    relevant = set(used)
    ids = [(t-start)//60000 for t in times]
    edges,lines = [],[]
    for i,t in enumerate(times):
        edge = (t-start+30000)//60000
        offset = start+60000*edge-t
        if abs(offset)<=1000 and (edge in relevant or edge-1 in relevant):
            edges.append((i,edge))
            lines.append((right-t,t-left,span*offset))
    choices = {}
    witnesses = sweep(lines)
    for pattern,(u,v) in witnesses.items():
        bins = ids.copy()
        for (i,j),above in zip(edges,pattern):
            bins[i] = j-int(not above)
        # Independent, unrounded projection for every start at this witness.
        direct = [(t-start+((right-t)*u+(t-left)*v)/span)//60000 for t in times]
        assert relevant.intersection(bins)==relevant.intersection(direct)
        mark = np.zeros(len(orig.t))
        valid = [x for x in direct if 0<=x<len(mark)]
        mark[valid] = 1
        mark[~np.isfinite(orig.mark)] = np.nan
        key = mark[used].tobytes()
        choices.setdefault(key,(mark,u,v))
    fixed = {t.mark[used].tobytes() for t in p['offsets'](orig,starts[k],used)}
    assert fixed.issubset(choices)
    assert orig.mark[used].tobytes() in fixed
    print(k,'used, edges, patterns, fixed, affine',len(used),len(lines),
          len(witnesses),len(fixed),len(choices))
    return list(choices.values()),len(fixed)


grids = {}
choices = {}
sizes = []
print('AC-02 sweep and independent clipping')
for (group,names),expected in zip(pairs.items(),[120,15,36,12]):
    windows = {shift:quiet(s['windows'],tags,names,shift) for shift in (0,-15,15)}
    grids[group] = windows
    used = np.array([w[1] for records in windows.values() for w in records])
    nfix,nlin = 1,1
    for side,k in enumerate(names):
        target = np.flatnonzero(np.isin(tags[k].row,used[:,side]))
        touched = np.unique(target[:,None]-[0,2,3,4,5,6])
        assert touched.min()>=0
        choices[k],count = mask(k,touched)
        nfix *= count
        nlin *= len(choices[k])
    assert nfix==expected
    print(group,'fixed, affine',nfix,nlin)
    sizes.append(nlin)
print('fixed subset PASS. Affine mask combinations',prod(sizes))
if phase=='geometry':
    sys.exit(0)

def weights(n,target):
    # Evaluate the frozen linear predictor on zero and unit input vectors.
    x = np.vstack((np.zeros(n),np.eye(n)))
    probes = {i:(row,0,0) for i,row in enumerate(x)}
    beta = s['parent']['fit'](train,probes,n,target)
    return beta[0],beta[1:]-beta[0]


own,context,expected = weights(8,2),weights(17,2),weights(17,1)


def linear(fit,x):
    intercept,coef = fit
    return intercept+x[...,:len(coef)]@coef


def design(group,names,shift):
    records = grids[group][shift]
    idx,keys,x,cues,y,_,_ = map(np.asarray,zip(*records))
    targets = []
    for k,col in zip(names,keys.T):
        lookup = {int(r):i for i,r in enumerate(tags[k].row)}
        targets.append(np.array([lookup[r] for r in col]))
    return idx,x,targets


def forecast(template,marks):
    idx,x,targets = template
    n = len(marks[0])
    features = np.broadcast_to(x,(n,*x.shape)).copy()
    y = np.empty((n,len(x),2),int)
    for role,(rows,at) in enumerate(zip(marks,targets)):
        y[:,:,role] = rows[:,at]
        history = rows[:,at[:,None]-[6,5,4,3,2]]
        features[:,:,role,5] = history[:,:,-1]
        features[:,:,role,6] = history[:,:,-2]
        features[:,:,role,7] = history.sum(axis=2)
        features[:,:,1-role,13] = history[:,:,:-1].sum(axis=2)
        features[:,:,1-role,14] = history[:,:,-2]
    h,c = linear(own,features),linear(context,features)
    prob = s['logistic'](linear(expected,features))
    f = c+s['BETA']*(features[:,:,::-1,5]-prob)
    single = y.sum(axis=2)==1
    count = single.sum(axis=1)
    assert np.all(count>=20) and np.all((y*single[:,:,None]).sum(axis=1)>0)
    def diff(z):
        return z[:,:,0]-z[:,:,1]
    def side(z):
        values = np.logaddexp(0,diff(z)*(1-2*y[:,:,0]))
        return (single*values).sum(axis=1)/count
    def loss(z):
        return np.logaddexp(0,z*(1-2*y)).sum(axis=2).mean(axis=1)
    hf,cf,joint = side(h)-side(f),side(c)-side(f),loss(c)-loss(f)
    return hf,cf,joint,count,idx,diff(c),diff(f),y,side(f)


def variants(names,indices):
    return {**tags,**{k:replace(tags[k],mark=choices[k][i][0])
                      for k,i in zip(names,indices)}}


def numerics(group,names,rng):
    templates = [design(group,names,z) for z in (0,-15,15)]
    ids = list(product(*(range(len(choices[k])) for k in names)))
    trials = []
    after = None
    support = []
    for pos in range(0,len(ids),32):
        batch = ids[pos:pos+32]
        marks = [np.array([choices[k][i][0] for i in use]) for k,use in zip(names,zip(*batch))]
        hf,cf,joint,count,idx,c,f,y,side = forecast(templates[0],marks)
        alt = np.minimum.reduce([cf]+[forecast(t,marks)[1] for t in templates[1:]])
        support.extend(count)
        for j in range(len(batch)):
            rr = copy.deepcopy(rng)
            rot = s['rotations'](idx,c[j],f[j]-c[j],y[j],rr)
            if after is not None:
                assert after.bit_generator.state==rr.bit_generator.state
            after = rr
            trials.append(np.r_[hf[j],cf[j],joint[j],alt[j],rot-side[j]])
    values = np.asarray(trials)
    for i in sorted({0,*values[:,:4].argmin(0),*values[:,:4].argmax(0)}):
        ref = p['evaluate'](variants(names,ids[i]),group,train,copy.deepcopy(rng))
        np.testing.assert_allclose(values[i],ref,rtol=0,atol=1e-8)
    print(group,'singles',min(support),max(support),'H-F C-F joint worst-clock ranges',
          *['%+.9f..%+.9f'%(v.min(),v.max()) for v in values[:,:4].T],flush=True)
    return values,ids,after

print('AC-03 all affine masks')
results,levels = [],[]
rng = np.random.default_rng(241)
for group,names in pairs.items():
    scores,ids,rng = numerics(group,names,rng)
    results.append(scores)
    levels.append(ids)
lo = np.stack([v.min(0) for v in results])
hi = np.stack([v.max(0) for v in results])
omit = (lo[:,1].sum()-lo[:,1].max())/3
threat = np.nonzero(lo.mean(0)[4:]<=1e-12)[0]
npositive = int(np.sum(lo[:,1]>0))
print('mean minima H-F C-F joint clock, mean max C-F, omission min',
      *['%+.9f'%x for x in [*lo.mean(0)[:4],hi.mean(0)[1],omit]])
print('minimum wins',npositive,'rotation upper bound',len(threat),'of 999')


def witness(selection,title):
    scenario = tags.copy()
    rr = np.random.default_rng(241)
    actual = []
    for (group,names),options,ix in zip(pairs.items(),levels,selection):
        ids = options[ix]
        for name,j in zip(names,ids):
            mark,u,v = choices[name][j]
            scenario[name] = replace(tags[name],mark=mark)
            print(name,'endpoints ms',str(u),str(v))
        actual.append(p['evaluate'](scenario,group,train,rr))
    values = np.array(actual)
    h,c,joint,clock = values.mean(0)[:4]
    saved = values[:,1]
    tail = int((values.mean(0)[4:]<=1e-12).sum())
    verdict = 'CANDIDATE'
    if min(h,c)<.002 or (saved>0).sum()<3:
        verdict = 'RETIRE'
    elif min(joint,clock,saved.sum()-saved.max())<=0 or tail>49:
        verdict = 'INCONCLUSIVE'
    p['direct'](title,scenario,train,verdict)
    return verdict


for col,name in [(1,'min C-F'),(0,'min H-F'),(2,'min joint'),(3,'min clock')]:
    verdict = witness([int(a[:,col].argmin()) for a in results],name)
    if verdict!='CANDIDATE':
        print('counterexample checked')
        break
else:
    if len(threat)<=49:
        print('every mask passes the published rule')
    else:
        print('rotation bound unresolved')
print('parent comparisons PASS')
