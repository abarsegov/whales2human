"""PS-07. python path_depth.py tools/s06.py S19A.csv MAT_directory [...]"""
from collections import defaultdict,Counter
from hashlib import sha1,sha256
from math import ceil
from pathlib import Path
from statistics import median,mean
import runpy,sys
import numpy as np
from path_strength import PINS
from path_cutoff import D,DAYS,HALF,parse,graph,links,issue

LIMITS = {'078a':(0,35538),'078c':(0,36143),'090a':(0,36851),
          '090b':(0,32423),'091a':(0,31504),'091b':(5373,29500)}

def inputs(helper,src,dirs):
    data = helper.read_bytes().replace(b'\r\n',b'\n')
    assert sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()=='38e501dc144dc17870d261506bb619ed9f178783'
    loader = runpy.run_path(str(helper))['loadmat']
    assert sha256(src.read_bytes()).hexdigest()=='17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
    tracks = {}
    for k,(lo,hi) in LIMITS.items():
        name = 'sw15_'+k+'prh10.mat'
        path = next(d/name for d in dirs if (d/name).is_file())
        assert sha256(path.read_bytes()).hexdigest()==PINS[k]
        raw = loader(path,repair=('faults','end'),squeeze_me=True,variable_names=['p','fs'])
        assert raw['fs']==10
        z = raw['p'].astype(float)
        z[:lo*10] = np.nan
        z[hi*10:] = np.nan
        if k in ('078c','091a'): z[163460 if k=='078c' else 64320] = np.nan
        tracks[k] = z
    return parse(src),tracks

def number(edges):
    prev = None
    pos = 1
    out = {}
    for x,y in sorted(edges,key=lambda p:(p[1].start,p[1].line)):
        short = None
        prevlines = None
        if prev:
            u,v = prev
            prevlines = (u.line,v.line)
            gaps = x.start-u.start,y.start-v.start
            if min(gaps)>0 and max(gaps)<=10 and u.end<=x.start and v.end<=y.start:
                short = max(gaps)<=5
        pos = 1 if short is None else pos+1
        out[y.line] = (x.line,y.line,prevlines,pos,short)
        prev = x,y
    return out

def replay(seq):
    full,prefix = {},{}
    opportunities = 0
    for first,second,lag in DAYS:
        for a,b,off in ((first,second,D(str(lag))),(second,first,-D(str(lag)))):
            A,B = ([m for m in seq[k] if len(m.gaps)==4] for k in (a,b))
            ga,gb = (min(m.end for m in seq[k] if m.role==1) for k in (a,b))
            edges,veto = graph(A,B,off)
            full.update(number(links(edges,veto,D('Infinity'),D('Infinity'))))
            change = {m.end for m,n in edges+veto}|{ga}
            for y in B:
                if y.role!=-1: continue
                opportunities += 1
                t = D(issue(y))/10
                end = t+off
                shifts = {-HALF,D(0),HALF}|{s-end for s in change if -HALF<=s-end<=HALF}
                variants = {number(links(edges,veto,end+e,t)).get(y.line)
                            if ga<=end+e and gb<=t else None for e in shifts}
                assert len(variants)==1
                v = variants.pop()
                if v is not None: prefix[y.line] = v
    diff = {i for i in full.keys()|prefix.keys() if full.get(i)!=prefix.get(i)}
    print('opportunities full prefix differences',opportunities,len(full),len(prefix),len(diff))
    assert opportunities==600 and len(full)==123
    return full,prefix,diff

def displacement(z,end,means):
    if end<49 or end>=len(z): return None
    samples = z[end-49:end+1]
    if not np.isfinite(samples).all(): return None
    f,g = (np.mean,mean) if means else (np.median,median)
    delta = float(f(samples[-10:])-f(samples[:10]))
    assert abs(delta-(g(samples[-10:].tolist())-g(samples[:10].tolist())))<1e-9
    return delta

def freeze(state,marks,tracks,cap,means):
    predictions = {}
    excluded = Counter()
    for i,j,prev,pos,flag in state.values():
        if pos==1:
            excluded['restart']+=1
            continue
        a,x = marks[i]
        b,y = marks[j]
        t = issue(y)
        hist = []
        for k,v in [(a,x),(b,y)]:
            cutoff = ceil(10*(v.start-D('.8')))-1
            hist.extend(displacement(tracks[k][:cutoff+1],cutoff-lag,means) for lag in [0,50,100])
        if None in hist:
            excluded['history',flag]+=1
            continue
        if len(tracks[b])<=t+50 or not np.isfinite(tracks[b][t+1:t+51]).all():
            excluded['coverage',flag]+=1
            continue
        u,v = hist[0],hist[3]
        adjust = v+min(cap,max(-cap,u-v))
        predictions[i,j] = (b,pos,flag,t,np.array([v,adjust if flag else v,adjust,v if flag else adjust]))
    return predictions,dict(excluded)

def score(label,frozen,tracks,means):
    groups = defaultdict(lambda:defaultdict(list))
    for pair,(tag,pos,flag,t,pred) in frozen.items():
        target = displacement(tracks[tag],t+50,means)
        assert target is not None
        groups[tag,pos][flag].append((pair,abs(pred-target)))
    mixed = {key:v for key,v in groups.items() if len(v)==2}
    daily = defaultdict(list)
    weights = Counter(tag[:3] for tag,p in mixed)
    direct = np.zeros(4)
    kept = set()
    wtl = Counter()
    for (tag,pos),cells in mixed.items():
        d = tag[:3]
        per = []
        for cell in cells.values():
            per.append(np.mean([v for pair,v in cell],axis=0))
            for pair,e in cell:
                kept.add(pair)
                wtl[int(np.sign(e[0]-e[1]))]+=1
                direct += e/(len(cell)*2*weights[d]*len(weights))
        daily[d].append(np.mean(per,axis=0))
    byday = {d:np.mean(v,axis=0) for d,v in sorted(daily.items())}
    avg = np.mean(list(byday.values()),axis=0)
    assert np.allclose(avg,direct,atol=1e-10,rtol=0)
    support = len(kept)>=20 and sum(n>=2 for n in weights.values())>=2
    fmt = lambda x:' '.join('%.8f'%v for v in x)
    print(label,len(kept),'short',sum(frozen[k][2] for k in kept),'mixed',dict(weights),
          'WTL',*[wtl[i] for i in [1,0,-1]],'errors',fmt(avg),'support',support,
          'wins',bool(avg[1]<min(avg[0],avg[2],avg[3])))
    if label=='full' and not means:
        assert len(kept)==57 and len(mixed)==8 and [wtl[i] for i in [1,0,-1]]==[22,22,13]
        assert max(abs(avg-[.43976,.42522,.40176,.41631]))<1e-5
    for d,v in byday.items():
        print(d,fmt(v))
    return kept

if __name__=='__main__':
    helper,src,*dirs = map(Path,sys.argv[1:])
    seq,tracks = inputs(helper,src,dirs)
    marks = {m.line:(k,m) for k,v in seq.items() for m in v}
    full,prefix,diff = replay(seq)
    for cap,means in [(.1,False),(.1,True),(.05,False)]:
        print('cap',cap,'means',means)
        old,lo = freeze(full,marks,tracks,cap,means)
        new,ln = freeze(prefix,marks,tracks,cap,means)
        assert lo['restart']==33
        common = old.keys()&new.keys()
        print('excluded',lo,ln,'prior to mixed losses additions',len(old.keys()-common),len(new.keys()-common),
              'position changes',sum(old[k][1]!=new[k][1] for k in common),
              'flag changes',sum(old[k][2]!=new[k][2] for k in common))
        ref = score('full' if cap==.1 else 'cap reference',old,tracks,means)
        now = score('prefix',new,tracks,means)
        print('mixed lost added',len(ref-now),len(now-ref),'indirect',sum(j not in diff for i,j in ref^now))
        for label,data in [('common full',old),('common prefix',new)]:
            score(label,{k:v for k,v in data.items() if k in common},tracks,means)
