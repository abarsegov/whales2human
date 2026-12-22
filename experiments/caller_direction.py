"""DR-01. python -I caller_direction.py dswp-2014-2016-retagged-maor-2025.csv"""
from collections import Counter
from hashlib import sha256
from itertools import product
from math import lcm
from pathlib import Path
import sys

import numpy as np
import pandas as pd
from scipy.cluster.vq import kmeans2

DIGEST = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
if not __debug__:
    raise RuntimeError('Enable assertions')


def roster(path):
    assert sha256(path.read_bytes()).hexdigest()==DIGEST
    raw = pd.read_csv(path,low_memory=False)
    raw['line'] = np.arange(len(raw))+2
    raw = raw.loc[raw.Tag!='sw133b'].copy()
    assert raw[['Tag','Date']].notna().all().all()
    n = raw.groupby(['Date','Tag']).Tag.transform('size')
    take = raw.loc[n==n.groupby(raw.Date).transform('max')].copy()
    print('selected tags per date',Counter(take.groupby('Date').Tag.nunique()))
    names = [s for s in raw if s.startswith('ICI') and s[3:].isdigit()]
    values = np.nan_to_num(take[names].to_numpy(float))
    lengths = np.sum(values>0,axis=1)
    labels = {}
    for k in sorted(set(lengths)):
        if k<2:
            continue
        subset = values[lengths==k]
        X = np.log(subset[subset>0].reshape(-1,k))
        groups = min(6,max(1,len(X)//40))
        assigned = kmeans2(X,groups,minit='++',seed=1)[1] if groups>1 else np.zeros(len(X),int)
        labels.update((i,(int(k),int(a))) for i,a in zip(take.index[lengths==k],assigned,strict=True))
    use = take.loc[lengths>=2].copy()
    use['code'] = [labels[i] for i in use.index]
    return use.sort_values('TsTo')


def sequence(frame):
    out = []
    for letter in frame.code:
        if not out or out[-1]!=letter:
            out.append(letter)
    return tuple(out)


def select(data, wearer=False):
    if wearer:
        data = data.loc[(data.Whale==1)&(data.Focal==1)]
    blocks = [(day,d) for (day,role),d in data.groupby(['Date','Whale']) if len(d)>=20]
    result = [(day,sequence(d)) for day,d in blocks]
    print('sequences / dates / calls / collapsed',len(blocks),len(set(day for day,d in blocks)),
          sum(len(d) for day,d in blocks),sum(len(s) for _,s in result))
    print('  roles per date distribution',sorted(Counter(Counter(day for day,d in blocks).values()).items()))
    print('  onset ties / gaps >60s / sequences across REC',
          sum(int(d.TsTo.duplicated().sum()) for _,d in blocks),
          sum(int((d.TsTo.diff()>60).sum()) for _,d in blocks),
          sum(d.REC.nunique(dropna=False)>1 for _,d in blocks))
    print('  role 1 and focal / role 1 outside focal / focal outside role 1',
          *(sum(int(z.sum()) for _,d in blocks for z in [test(d)]) for test in (
              lambda d:(d.Whale==1)&(d.Focal==1),lambda d:(d.Whale==1)&(d.Focal!=1),
              lambda d:(d.Whale!=1)&(d.Focal==1))))
    return result


def counts(seqs,by_day):
    units = sorted(set(d for d,s in seqs)) if by_day else list(range(len(seqs)))
    totals, signed = Counter(),{}
    for k,(date,s) in enumerate(seqs):
        j = units.index(date) if by_day else k
        for a,b in zip(s,s[1:]):
            assert a!=b
            pair = (a,b) if a<b else (b,a)
            totals[pair] += 1
            column = signed.setdefault(pair,[0]*len(units))
            column[j] += 1 if a<b else -1
    return units,totals,signed


def reproduce(seqs):
    units,totals,signed = counts(seqs,False)
    M = np.asarray(list(signed.values()),float)
    N = np.asarray([totals[x] for x in signed])
    obs = np.sum(M.sum(1)**2/N)
    flips = np.random.default_rng(5).choice([-1,1],size=(len(units),5000))
    ref = ((M@flips)**2/N[:,None]).sum(0)
    p = (1+int((ref>=obs).sum()))/5001
    print('sequence flips statistic / mean / plus one tail %.8f %.8f %.8f' % (obs,ref.mean(),p))
    assert len(units)==41 and round(obs)==171 and round(ref.mean())==156 and round(p,4)==.0346


def exact(seqs,label,verify=False):
    days,n,m = counts(seqs,True)
    assert 0<len(days)<=18 and n
    # Expand the quadratic form once. Global time reversal leaves it unchanged.
    denom = lcm(*n.values())
    const = sum(sum(v*v for v in a)*(denom//n[key]) for key,a in m.items())
    terms = []
    for i in range(len(days)):
        for j in range(i):
            z = 2*sum(a[i]*a[j]*(denom//n[key]) for key,a in m.items())
            if z:
                terms.append((i,j,z))

    def score(sign):
        return const+sum(sign[i]*sign[j]*z for i,j,z in terms)

    obs = score([1]*len(days))
    if verify:
        for s in [[1]*len(days),[(-1)**i for i in range(len(days))]]:
            swapped = [(d,seq[::s[days.index(d)]]) for d,seq in seqs]
            _,n2,m2 = counts(swapped,True)
            assert n==n2
            for key,v in m.items():
                assert m2[key]==[x*y for x,y in zip(v,s)]
            assert sum(sum(v)**2*(denom//n[key]) for key,v in m2.items())==score(s)
    total = 2**(len(days)-1)
    ge = sum(score((1,)+s)>=obs for s in product((-1,1),repeat=len(days)-1))
    print(label,'dates / statistic / mean / upper',len(days),'%.7f %.7f' % (obs/denom,const/denom),
          f'{ge}/{total}',f'{ge/total:.7f}'+(' insufficient' if len(days)<7 else ''))
    return ge/total


def main(path):
    data = roster(path)
    seqs = select(data)
    reproduce(seqs)
    p = exact(seqs,'same day',True)
    print('below .025',p<.025)
    for day in sorted(set(d for d,_ in seqs)):
        exact([(d,s) for d,s in seqs if day!=d],'omit '+str(day))
    print('wearer check')
    exact(select(data,True),'role 1 focal',True)
    print('literal reversals and integer counts passed')


if __name__=='__main__':
    main(Path(sys.argv[1]))
