"""WY-08 | python -IB outside_grids.py FAULTS_CSV CHECKOUT S19A_CSV S06_DIR [...]"""
from collections import Counter,defaultdict
from dataclasses import replace
from math import ceil
from pathlib import Path
from statistics import median
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from outside_descent import dives,load,role
from outside_native import keep,native
from outside_faults import catalogue,faults,fix

REF = {"5R1":[[0,0],[241,24],[0,0],[0,0],[1,1]],"1+1+3":[[295,38],[51,8],[0,0],[105,12],[361,26]],"5R2":[[17,4],[28,6],[0,0],[0,0],[1,1]],"5R3":[[1,1],[24,2],[0,0],[10,3],[0,0]],"6i":[[13,8],[24,12],[0,0],[8,5],[9,6]],"8R":[[5,5],[20,12],[0,0],[3,2],[0,0]],"9i":[[6,3],[19,10],[0,0],[0,0],[0,0]],"10i":[[46,10],[6,4],[0,0],[1,1],[0,0]]}


def runs(z):
    edges = np.flatnonzero(np.diff(np.r_[False,z>10,False].astype(int)))
    return [(i,j,float(z[i:j].max())) for i,j in zip(edges[::2],edges[1::2])]


def one(rows,z):
    phase = np.zeros(len(z),dtype=int)
    episode = np.zeros(len(z),dtype=int)
    calls = [(float(r['TsTo']),r['guy_coda_type'],id(r)) for r in rows if role(r)=='own']
    intervals = runs(z)
    times = []
    count = 0
    for h,(a,b,maximum) in enumerate(intervals):
        episode[a:b] = 2*h+1
        episode[b:intervals[h+1][0] if h+1<len(intervals) else len(z)] = 2*h+2
        if maximum<300:
            phase[a:b] = 4
            continue
        count += 1
        indices = a+np.flatnonzero(z[a:b]>.7*maximum)
        low,high = indices[0],indices[-1]+1
        phase[a:low],phase[low:high],phase[high:b] = 1,2,3
        starts = [s-a for s,k,_ in calls if k=='5R1' and a<=s<low]
        if starts:
            times.append((starts,low-a))
    marks = {i:(k,int(phase[int(s)]),int(episode[int(s)])) for s,k,i in calls if 0<=s<len(z)}
    return count,marks,times


def evaluate(rows,traces,mode):
    total = 0
    tally = Counter()
    segments = defaultdict(set)
    labels = {}
    times = []
    tags = 0
    for t,seq in rows.items():
        if not any(role(r)=='own' for r in seq):
            continue
        n,marks,starts = one(seq,traces[t])
        total += n
        times.extend(starts)
        tags += bool(marks)
        print('tag',mode,t,n,len(marks),len(starts))
        for i,(k,phase,unit) in marks.items():
            labels[i] = (t,k,phase)
            tally[k,phase] += 1
            segments[k,phase].add((t,unit))
    table = {}
    for k in REF:
        table[k] = [[tally[k,i],len(segments[k,i])] for i in range(5)]
        print('type',mode,k,table[k])
    info = [len(labels),tags,total,len(times)]
    stats = [median(len(t) for t,w in times),median(min(t) for t,w in times),
             median(max(t) for t,w in times),100*median(v/w for t,w in times for v in t)]
    rounded = [int(f'{v:.0f}') for v in stats]
    print('summary',mode,'calls tags dives 5R1-dives',info,'median calls first last percent',rounded)
    print('summary',mode,'5R1 cells',table['5R1'])
    if mode=='published':
        assert info==[1398,22,149,24] and rounded==[8,65,151,19] and table==REF
        print('check published reference passes')
    return labels


def compare(left,right,note):
    assert left.keys()==right.keys()
    delta = Counter((left[i][0],left[i][1],left[i][2],right[i][2]) for i in left if left[i]!=right[i])
    print('summary',note,'changed phase labels',sum(delta.values()))
    for key,n in sorted(delta.items()):
        print('delta',note,*key,n)


def reconcile(rows,tracks,grids,label,expected):
    selected = [t for t,v in rows.items() if any(role(r)=='own' for r in v)]
    out = Counter()
    current = {}
    for t,q in grids.items():
        short = q[:len(tracks[t].z)]
        long_runs,complete = runs(q),runs(short)
        a = sum(v>=300 for i,j,v in long_runs)
        b = sum(v>=300 for i,j,v in complete)
        c = sum(v>300 for i,j,v in complete)
        d = sum(v>300 and i>10 for i,j,v in complete)
        steps = [a,b,c,d,d] if t in selected else [0,0,0,0,d]
        out.update(dict(enumerate(steps)))
        print('bridge',label,t,steps)
        current[t] = replace(tracks[t],z=short,filled=short)
    counts = [out[j] for j in range(5)]
    print('summary',label,'true-clock own tags, complete, >300, late, all tags',counts)
    assert counts[-1]==expected
    dives(rows,current,True)


def run(file,repo,table,*folders):
    inventory = catalogue(file)
    rows,tracks = load(repo,table,*folders)
    revised = {t:[r for r in v if keep(t,r)] for t,v in rows.items()}
    pub,grid,repaired = {},{},{}
    for t,track in tracks.items():
        p,fs = native(t,track,folders)
        found = faults(p,fs)
        name = 'sw'+track.day[2:4]+'_'+t[2:]
        assert [(round(a/fs,1),round(b/fs,1),n) for a,b,n in found]==inventory[name]
        q,_ = fix(p,fs,found)
        ix = np.floor(np.arange(ceil(len(p)/fs))*fs).astype(int)
        pub[t] = np.nan_to_num(p[::int(fs)])
        grid[t] = np.nan_to_num(p[ix])
        repaired[t] = np.nan_to_num(q[ix])
        if fs!=int(fs):
            print('check fractional',t,fs,'grid sizes',len(pub[t]),len(grid[t]))
    old = evaluate(revised,pub,'published')
    basic = evaluate(revised,grid,'true-rate')
    corrected = evaluate(revised,repaired,'mended')
    compare(old,basic,'sampling')
    compare(basic,corrected,'repair')
    reconcile(revised,tracks,grid,'raw',146)
    reconcile(revised,tracks,repaired,'mended',144)


if __name__=='__main__':
    run(*map(Path,sys.argv[1:]))
