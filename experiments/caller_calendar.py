"""DR-02. python -I caller_calendar.py RETAGGED_CSV DOMINICA_CODAS_CSV."""
from collections import Counter, defaultdict
import csv
from datetime import datetime
from hashlib import sha256
from math import log2
from pathlib import Path
from random import Random
import sys

import numpy as np
import pandas as pd
from scipy.cluster.vq import kmeans2

sys.path.insert(0,str(Path(__file__).resolve().parent))
import caller_direction as dr

S01 = '53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45'


def calendar(s19,s01):
    assert sha256(s19.read_bytes()).hexdigest()==dr.DIGEST
    assert sha256(s01.read_bytes()).hexdigest()==S01
    dates = defaultdict(set)
    with s01.open(encoding='utf-8-sig',newline='') as source:
        for r in csv.DictReader(source):
            if r['codaNUM2018']:
                dates[r['codaNUM2018']].add(r['Date'].replace('/','-'))
    tags, variants = defaultdict(set),defaultdict(set)
    matched,total = Counter(),Counter()
    with s19.open(encoding='utf-8-sig',newline='') as source:
        for r in csv.DictReader(source):
            tag = r['Tag']
            if tag=='sw133b':
                continue
            total[tag] += 1
            variants[tag].add(r['Date'])
            key = r['codaNUM2018']
            if key in dates:
                assert len(dates[key])==1
                matched[tag] += 1
                tags[tag].update(dates[key])
    print('S01 ID matched / total after dropping sw133b',sum(matched.values()),sum(total.values()))
    def numeric(v):
        return datetime.strptime(v.replace('מרץ','03'),'%d-%m-%Y').strftime('%d-%m-%Y')
    mapping = {}
    for tag in sorted(total):
        assert len(tags[tag])==1, (tag,tags[tag])
        d = numeric(next(iter(tags[tag])))
        assert {numeric(v) for v in variants[tag]}=={d}, (tag,d,variants[tag])
        for v in variants[tag]:
            mapping[v] = d
    print('raw strings / calendar dates / tags',len(mapping),len(set(mapping.values())),len(total))
    assert len(mapping)==17 and len(set(mapping.values()))==14
    return mapping


def choose(data):
    winners = []
    for day,block in data.groupby('Date'):
        counts = block.Tag.value_counts()
        assert (counts==counts.max()).sum()==1
        winners.append((day,counts.idxmax()))
    selected = set(winners)
    return data.loc[[(a,b) in selected for a,b in zip(data.Date,data.Tag)]].copy()


def build(s19,dates):
    data = pd.read_csv(s19,low_memory=False)
    data['line'] = np.arange(len(data))+2
    data = data[data.Tag!='sw133b'].copy()
    first = choose(data)
    data['Date'] = data.Date.map(dates)
    assert data.Date.notna().all()
    rebuilt = choose(data)
    for name,rows in [('raw',first),('calendar',rebuilt)]:
        print(name,'tags / rows',rows.Tag.nunique(),len(rows))
        for d in sorted(k for k,v in Counter(dates.values()).items() if v>1):
            subset = rows[rows.Date.map(lambda x:dates.get(x,x))==d]
            print(' ',d,[(date,tag,len(a)) for (date,tag),a in subset.groupby(['Date','Tag'])])
    print('shared tags / rows',len(set(first.Tag)&set(rebuilt.Tag)),len(first.index.intersection(rebuilt.index)))
    print('removed / added',len(first.index.difference(rebuilt.index)),len(rebuilt.index.difference(first.index)))
    columns = [x for x in data if x.startswith('ICI') and x[3:].isdigit()]
    gaps = np.nan_to_num(rebuilt[columns].to_numpy(float))
    groups = defaultdict(list)
    for i,values in zip(rebuilt.index,gaps,strict=True):
        positive = values[values>0]
        if len(positive)>=2:
            groups[len(positive)].append((i,positive))
    letters = {}
    for k,points in groups.items():
        count = max(1,min(6,len(points)//40))
        X = np.log(np.stack([v for _,v in points]))
        codes = kmeans2(X,count,minit='++',seed=1)[1] if count>1 else [0]*len(points)
        for (i,_),a in zip(points,codes,strict=True):
            letters[i] = (k,int(a))
    out = rebuilt.loc[rebuilt.index.isin(letters)].copy()
    out['code'] = [letters[i] for i in out.index]
    return out.sort_values('TsTo')


def caller_null(seqs):
    _,n,v = dr.counts(seqs,False)
    M = np.array(list(v.values()),float)
    den = np.array([n[k] for k in v],float)
    observed = np.sum(M.sum(1)**2/den)
    signs = np.random.default_rng(5).choice([-1,1],(len(seqs),5000))
    null = ((M@signs)**2/den[:,None]).sum(0)
    print('independent statistic / mean / tail %.7f %.7f %.7f' %
          (observed,null.mean(),(1+sum(null>=observed))/5001))


def estimate(records):
    # Each call tests successively longer substrings. Starts may precede
    # the current position even when the matching substring overlaps it.
    s = ''.join(rec+chr(5000+i) for i,rec in enumerate(records))
    count,denom = 0,0.
    for i in range(1,len(s)):
        if ord(s[i])>=5000:
            continue
        width = 1
        while s.index(s[i:i+width])<i:
            width += 1
            assert i+width<=len(s)  # Each sequence ends in a unique separator.
        denom += width/log2(i+1)
        count += 1
    return count/denom


def swap(text,rng):
    letters = list(text)
    n = len(text)
    for _ in range(n*12):
        i = rng.randrange(n)
        lo = (i//10)*10
        j = rng.randrange(lo,min(n,lo+10))
        a,b = letters[i],letters[j]
        if a==b:
            continue
        letters[i],letters[j] = b,a
        if any(letters[t]==letters[u] for t in (i,j) for u in (t-1,t+1) if 0<=u<n):
            letters[i],letters[j] = a,b
    assert all(x!=y for x,y in zip(letters,letters[1:]))
    return ''.join(letters)


def order(data,seqs,reference):
    code = {z:chr(i+200) for i,z in enumerate(sorted(set(data.code)))}
    parts = [''.join(code[z] for z in block.code)
             for _,block in data.groupby(['Date','Whale']) if len(block)>=20]
    flat = [''.join(code[z] for z in s) for d,s in seqs if len(s)>=8]
    rng = Random(14)
    def shuffle(p,size):
        return ''.join(''.join(rng.sample(p[j:j+size],len(p[j:j+size]))) for j in range(0,len(p),size))
    block,complete = [np.mean([estimate([shuffle(p,w or len(p)) for p in parts]) for _ in range(20)])
                      for w in (10,None)]
    real,short = estimate(parts),estimate(flat)
    null = np.array([estimate([swap(p,rng) for p in flat]) for _ in range(200)])
    saving = null.mean()-short
    p = (1+sum(null<=short))/201
    n = sum(map(len,flat))
    print('whole shuffled / block shuffled / observed / gap %.7f %.7f %.7f %.7f' %
          (complete,block,real,complete-real))
    print('after repeats n / shuffled / observed / gap / tail',n,
          '%.7f %.7f %.7f %.7f' % (null.mean(),short,saving,p))
    if reference:
        assert [round(v,2) for v in (complete,block,real)]==[2.09,1.60,1.26]
        assert n==1000 and round(saving,3)==.167 and round(p,4)==.005


def main(s19,s01):
    dates = calendar(s19,s01)
    print('published roster')
    original = dr.roster(s19)
    parts = dr.select(original)
    dr.reproduce(parts)
    order(original,parts,True)
    dr.exact([(dates[d],s) for d,s in parts],'date signs only',True)

    print('rebuild')
    new = build(s19,dates)
    parts = dr.select(new)
    caller_null(parts)
    dr.exact(parts,'rebuilt',True)
    order(new,parts,False)
    for day in sorted(set(d for d,_ in parts)):
        dr.exact([(d,s) for d,s in parts if d!=day],'omit '+day)
    print('wearer restriction')
    dr.exact(dr.select(new,True),'wearer',True)
    if set(new.index)!=set(original.index):
        print('original labels on shared rows')
        reuse = new.loc[new.index.isin(original.index)].copy()
        reuse['code'] = original.loc[reuse.index,'code']
        fixed = dr.select(reuse)
        caller_null(fixed)
        dr.exact(fixed,'old labels',True)
    print('reference, date and literal reversal checks passed')


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
