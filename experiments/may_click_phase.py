"""CM-03. python -IB may_click_phase.py MAY_DATA"""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from may_click_pause import LO,HI,US,G
from two_click_transfer import recordings,STEP,HZ,LIMIT,DATES


def load(root):
    clips = []
    thresholds = {LO,HI+1}
    for name,frames,rows in recordings(root):
        own = [r for r in rows if r.wearer]
        pulse = sorted(int(t) for r in rows if not r.wearer for t in r.marks)
        q = [(int(r.marks[0]),int(r.marks[1])) for r in rows
             if not r.wearer and len(r.marks)>=2]
        anchors = []
        for j,r in enumerate(own):
            end = r.end
            nxt = own[j+1].start if j+1<len(own) else frames+LIMIT
            if end+LIMIT<=frames and nxt>end:
                anchors.append((end,nxt))
        for a,b in zip(pulse,pulse[1:]):
            threshold = 1+(b-a)*US//HZ
            if LO<threshold<=HI:
                thresholds.add(threshold)
        clips.append((0 if DATES[name[:6]]=='2018-05-20' else 1,name,pulse,q,anchors))
    assert sum(len(c[-1]) for c in clips)==174
    return clips,sorted(thresholds)


def segments(q,r,start,stop,hit_start):
    # All intervals are half-open here. Union event counts may exceed one.
    edges = defaultdict(lambda:[0,0])
    edges[start]
    edges[stop]
    if start<hit_start<stop:
        edges[hit_start]
    for j,pairs in enumerate((q,r)):
        for first,second in pairs:
            a,b = max(start,second+1),min(stop,first+HZ+1)
            if a<b:
                edges[a][j] += 1
                edges[b][j] -= 1
    points = sorted(edges)
    n = m = 0
    for a,b in zip(points,points[1:]):
        n += edges[a][0]
        m += edges[a][1]
        assert n>=0 and m>=0
        yield a-start,b-start,a>=hit_start,n>0,m>0


def add(total,a,b):
    # Count each allowed sample once in its residue class modulo STEP.
    cycles,r = divmod(b-a,STEP)
    total[0] += cycles
    i = a%STEP
    j = i+r
    total[i] += 1
    if j<=STEP:
        total[j] -= 1
    else:
        total[STEP] -= 1
        total[0] += 1
        total[j-STEP] -= 1


def audit(clips,g):
    table = np.zeros((2,8,STEP+1),dtype=np.int64)
    affected = set()
    for d,name,t,q,anchors in clips:
        r = [(a,b) for j,(a,b) in enumerate(zip(t,t[1:]))
             if (j==0 or (a-t[j-1])*US>=g*HZ) and (b-a)*US<g*HZ]
        for end,nxt in anchors:
            start = end+STEP
            stop = min(end+98*STEP+1,nxt)
            if stop<=start:
                continue
            for a,b,hit,Q,R in segments(q,r,start,stop,nxt-STEP):
                for j,yes in enumerate([True,hit,Q and not R,R and not Q,
                                       hit and Q and not R,hit and R and not Q,Q,hit and Q]):
                    if yes:
                        add(table[d,j],a,b)
                if hit and Q!=R:
                    affected.add((d,name,end))
    x = np.cumsum(table[:,:,:STEP],axis=2)
    assert (x>=0).all() and (x[:,4]+x[:,5]<=x[:,1]).all()
    return x,affected


def summarize(x,affected):
    totals = x.sum(0)
    print('check phase zero bins hits Qonly Ronly QonlyHits RonlyHits Q Qhits',*totals[:,0])
    assert tuple(totals[:,0])==(3466,166,8,0,0,0,220,28)
    for i,(d,y) in enumerate(zip(['20','23','pooled'],[x[0],x[1],totals])):
        disagree = y[4]+y[5]
        a = np.column_stack([y[1],disagree]).astype('<i4')
        print('day',d,'bins hits Q-only R-only Q-only-hits R-only-hits Q Qhits')
        print('range',d,*[f'{v.min()}..{v.max()}' for v in y])
        print('check',d,'disagreements min max, phases with any, affected anchors',
              disagree.min(),disagree.max(),np.count_nonzero(disagree),
              sum(i==2 or key[0]==i for key in affected),'sha256',sha256(a.tobytes()).hexdigest())


def enough(x):
    discord = x[:,4]+x[:,5]
    return (discord.sum(0)>=10)&(discord.min(0)>=2)


def main(root):
    clips,points = load(root)
    default,affected = audit(clips,G)
    summarize(default,affected)
    possible = set()
    pairs = 0
    best = np.zeros(3,int)
    for a,b in zip(points,points[1:]):
        y,keys = audit(clips,a)
        possible |= keys
        if a<=G<b:
            np.testing.assert_array_equal(y,default)
        change = y[:,4]+y[:,5]
        maxs = np.r_[change.max(1),change.sum(0).max()]
        best = np.maximum(best,maxs)
        pairs += int(enough(y).sum())*(b-a)
        print('threshold',a,b-1,'max by day and pooled',*maxs,'distinct affected',len(keys))
    print('range all g bands, combinations, support-passing combinations',len(points)-1,(HI-LO+1)*STEP,pairs)
    print('range max hits same g and phase May20 May23 pooled',*best)
    print('range affected with free g and phase per anchor May20 May23 pooled',
          *[sum(row[0]==i for row in possible) for i in (0,1)],len(possible))
    print('decision default threshold phases clearing support rule',int(enough(default).sum()))


if __name__=='__main__':
    main(Path(sys.argv[1]))
