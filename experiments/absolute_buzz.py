"""Counterfactual updates with the same conditional side odds."""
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
assert phase in ('identity','absolute','stress','all')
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
print('BO-01 fit',len(train)//2,'repairs 140 117 drops 0')
for label,sample,decision in [('original',raw,'RETIRE'),('UTC',tags,'CANDIDATE')]:
    out = StringIO()
    with redirect_stdout(out):
        p['direct'](label,sample,train,decision)
    text = out.getvalue()
    print(text,end='')
    if label=='UTC':
        assert text.startswith('UTC 1121 singles 556 H-F, C-F +0.019960698 +0.009462888')

beta = np.log(1.5)
expit = s['logistic']
alternative = p['CHECK']
training = alternative['samples'](tags,alternative['TRAIN'])
groups = list(pairs)


def omit_latest(x):
    a = np.array(x,copy=True)
    a[...,7] -= a[...,5]
    return np.delete(a,5,axis=-1)


def fit(matrix,features,target):
    probes = {i:(x,0,0) for i,x in enumerate(features.reshape(-1,features.shape[-1]))}
    return s['parent']['fit'](matrix,probes,features.shape[-1],target).reshape(-1,2)


reduced = {key:(omit_latest(f),f[5],None) for key,(f,x,y) in train.items()}


def forecasts(x,verify=False):
    a = x[:,:,5]
    h = fit(train,x[:,:,:8],2)
    c = fit(train,x,2)
    q = expit(fit(train,x,1))
    stripped = omit_latest(x)
    z = fit(reduced,stripped,1)
    if verify:
        original = alternative['logits'](omit_latest(training[-1]),training[1],stripped.reshape(-1,16))
        np.testing.assert_allclose(z,original,atol=1e-9,rtol=0)
    k = expit(z).sum(axis=1,keepdims=True)
    f = c+beta*(a[:,::-1]-q)
    u = c+beta*(k-a-q)
    fixed = c+beta*(1-a-q)
    for pred in (fixed,u):
        np.testing.assert_allclose(pred[:,0]-pred[:,1],f[:,0]-f[:,1],rtol=0,atol=1e-10)
    return np.stack([h,c,f,u,fixed],axis=-1)


def confirm(sample,names,records,x,pred):
    source,_ = s['forecast'](train,names,records)
    np.testing.assert_allclose(source[:3].transpose(1,2,0),pred[:,:,:3],rtol=0,atol=1e-9)
    for j in (0,1):
        other = 1-j
        changed = x.copy()
        diff = 1-2*x[:,j,5]
        changed[:,j,5] += diff
        changed[:,j,7] += diff
        # Other-tag prefix uses the four preceding marks, unchanged here.
        effect = forecasts(changed)[:,other]-pred[:,other]
        expected = np.zeros_like(effect)
        expected[:,2] = beta*diff
        np.testing.assert_allclose(effect,expected,rtol=0,atol=1e-9)
    ix = [{int(r):i for i,r in enumerate(sample[k].row)} for k in names]
    for i,r in enumerate(records):
        early = []
        for k,lookup,key in zip(names,ix,r[1]):
            tag = sample[k]
            cut = lookup[key]-1
            h = s['history'](replace(tag,z=tag.z[:cut+1],stroke=tag.stroke[:cut],
                                mark=tag.mark[:cut],base=tag.base[:cut]),cut)
            early.append(h)
        lag = x[i,0,-1]
        assert 60-abs(lag)>=30
        for j,(a,b) in enumerate((early,early[::-1])):
            rebuilt = [*a,*b[:5],b[7]-b[5],b[6],abs(a[0]-b[0]),lag*(1-2*j)]
            assert list(x[i,j])==rebuilt


def issue(sample,shift=0,verify=False):
    for g,names in pairs.items():
        fn = s['windows']
        records = fn(sample,names,shift) if verify else quiet(fn,sample,names,shift)
        indices,keys,x,cues,y,*_ = map(np.asarray,zip(*records))
        z = forecasts(x,verify)
        if verify:
            confirm(sample,names,records,x,z)
        assert len(set(indices))==len(indices)
        yield indices,x[:,:,5],y,z


base = list(issue(tags,verify=True))
assert [len(t[0]) for t in base]==[503,181,259,178]
print('truncated histories, alternate fits, side identity and 2242 cue flips PASS')
if phase=='identity':
    sys.exit(0)

def fmt(array):
    return ' '.join('%+.8f'%v for v in np.asarray(array).ravel())


def audit(idx,cues,y,z):
    # Best per-pair hindsight intercept, included only as a loss bound.
    center = z[:,:,4]-beta
    lo,hi = -100.,100.
    assert 0<y.mean()<1
    for _ in range(70):
        middle = (lo+hi)/2
        if expit(center+middle).mean()<y.mean():
            lo = middle
        else:
            hi = middle
    oracle = center+(lo+hi)/2
    assert abs(expit(oracle).mean()-y.mean())<1e-12
    z = np.concatenate((z,oracle[:,:,None]),axis=2)
    loss = np.logaddexp(0,z*(1-2*y[:,:,None]))
    # Independent count calculation through the three Poisson-binomial masses.
    u,v = expit(z).transpose(1,0,2)
    dist = np.stack([(1-u)*(1-v),u*(1-v)+(1-u)*v,u*v],axis=1)
    count = -np.log(dist[np.arange(len(y)),y.sum(axis=1).astype(int)])
    delta = z[:,0]-z[:,1]
    side = np.logaddexp(0,delta*(1-2*y[:,:1]))*(y.sum(axis=1)==1)[:,None]
    np.testing.assert_allclose(count+side,loss.sum(axis=1),atol=1e-10,rtol=0)
    for col in (3,4,5):
        np.testing.assert_allclose((loss[:,:,col]-loss[:,:,2]).sum(1),
                                   count[:,col]-count[:,2],atol=1e-10,rtol=0)
    one = cues.sum(axis=1)==1
    np.testing.assert_allclose(z[one,:,4],z[one,:,2],atol=1e-10,rtol=0)
    assert loss[:,:,5].mean()<=loss[:,:,4].mean()+1.e-10
    return loss


def metrics(records):
    costs = [audit(*r) for r in records]
    marginal = np.stack([x.mean(axis=0) for x in costs])
    dif = marginal[:,:,[0,1,3,4,5]]-marginal[:,:,2:3]
    return marginal,dif,costs


def breakdown(records,costs):
    for title,j in [('latest',1),('target',2)]:
        bucket = np.zeros((3,3))
        for r,ell in zip(records,costs):
            n = len(ell)
            gain = (ell[:,:,3:]-ell[:,:,2:3]).mean(axis=1)
            for k in range(3):
                bucket[k] += gain[r[j].sum(axis=1)==k].sum(axis=0)/(4*n)
        np.testing.assert_allclose(bucket.sum(0),point[2:],atol=1e-10,rtol=0)
        for k,row in enumerate(bucket):
            print(title,k,'U-K, U-1, U-best gains contributed',fmt(row))


def sensitivity():
    print('BO-02 losses H C F U-K U-1 U-best')
    for k,pair in zip(pairs.values(),marginal):
        for name,v in zip(k,pair):
            print(name,fmt(v))
    print('equal',fmt(marginal.mean(axis=(0,1))))
    print('gains versus H C U-K U-1 U-best in nats per tag-window')
    for group,d in zip(groups,per_pair):
        print(group,fmt(d))
    print('equal',fmt(point),'row',fmt(np.vstack(costs).mean(axis=(0,1))[[0,1,3,4,5]]
                                       -np.vstack(costs)[:,:,2].mean()))
    print('positive pairs',*(per_pair>0).sum(axis=0))
    print('positive tags',*(dif>0).sum(axis=(0,1)))
    for i,g in enumerate(groups):
        print('omit',g,fmt(np.delete(per_pair,i,axis=0).mean(axis=0)))
    boot = np.mean(list(product(per_pair,repeat=4)),axis=1)
    for q in (.025,.975):
        print('resample',q,fmt(np.quantile(boot,q,axis=0)))
    pair_ok = np.all(per_pair[:,:3]>0,axis=1)
    tag_ok = np.all(dif[:,:,:3]>0,axis=2)
    passed = ((point[:3]>=.002).all() and pair_ok.sum()>=3 and pair_ok[0]
              and (4*point[:3]-per_pair[:,:3]>0).all() and tag_ok.sum()>=6)
    print('same positive pairs, tags, rule',pair_ok.sum(),tag_ok.sum(),bool(passed))
    breakdown(base,costs)
    print('all paired differences equal count differences for side ties PASS')


marginal,dif,costs = metrics(base)
per_pair = dif.mean(axis=1)
point = per_pair.mean(axis=0)
if phase in ('absolute','all'):
    sensitivity()
if phase=='absolute':
    sys.exit(0)

def separate(r):
    # Matches have a fixed index offset. Seven left ticks apart are also
    # seven right ticks apart, with no history/gap/target minute reuse.
    indices = r[0]
    selected = []
    for i,k in enumerate(indices):
        if not selected or k-indices[selected[-1]]>=7:
            selected.append(i)
    return tuple(v[selected] for v in r)


def stress():
    cases = [('old',list(issue(raw))),('earlier',list(issue(tags,-15))),
             ('later',list(issue(tags,15))),('disjoint',[separate(r) for r in base])]
    print('BO-03 roster and mean gains over H C U-K')
    ok = True
    for title,recs in cases:
        count = [len(r[0]) for r in recs]
        if title=='disjoint' and min(count)<10:
            print('unresolved',title,count)
            return
        _,v,_ = metrics(recs)
        gain = v[:,:,:3].mean(axis=(0,1))
        ok = ok and bool((gain>0).all())
        print(title,*count,fmt(gain))
    print('strictly positive in all sensitivity comparisons',ok)


if phase in ('stress','all'):
    stress()
