"""FL153. Matched history clocks and nominal sound-transit intervals."""
from bisect import bisect_left,bisect_right
from collections import Counter
from itertools import product
from math import dist
from pathlib import Path
import sys
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parent))
import previous
from previous import earlier,position,EPS
from relay import limits


def own_check(streams,tracks,end,triple):
    # Use twice the tick for exact arithmetic on the mean of two B intervals.
    for a,b in product(tracks,repeat=2):
        if a==b:
            continue
        first,second = streams[a],streams[b]
        for i in range(2,len(first)):
            t = first[i]
            if not 0<=t<end-20000:
                continue
            j = bisect_left(second,t)
            if j<3 or t-second[j-1]>20000:
                continue
            x,y,z = second[j-3:j]
            gaps = z-y,y-x,t-first[i-1],first[i-1]-first[i-2]
            if min(gaps)<2500 or max(gaps)>20000:
                continue
            pred = tuple(min(2*t+40000,max(2*t,2*z+g)) for g in
                         (2*gaps[0],z-x,2*gaps[2],2*gaps[3]))
            nxt = bisect_right(second,t)
            target = second[nxt] if nxt<len(second) and second[nxt]<=t+20000 else None
            hits = tuple(int(target is not None and abs(p-2*target)<=400) for p in pred)
            yield (triple,a,t,b),(pred,target,hits)


def capture(path):
    mod = previous.load(path)
    parent = mod.parent_module()
    decisions = parent['decisions']
    saved = {}

    def collect(streams,tracks,end,triple,counts):
        expected = dict(own_check(streams,tracks,end,triple))
        for row in decisions(streams,tracks,end,triple,counts):
            if row[3]>0:
                key = row[:4]
                assert expected.pop(key)==(tuple(2*p for p in row[5]),row[6],row[7])
                assert key not in saved
                saved[key] = row[6],row[7]
            yield row
        assert not expected

    parent['decisions'] = collect
    mod.parent_module = lambda:parent
    evaluate = mod.evaluate
    resolved = []

    def collect_cases(phones,tracks,cases,surface):
        resolved.extend(cases)
        return evaluate(phones,tracks,cases,surface)
    mod.evaluate = collect_cases
    with patch.object(previous,'load',return_value=mod):
        _,phones,tracks,raw,keep,fits = previous.dataset(path)
    assert len(saved)==937 and sum(t is not None for t,h in saved.values())==718
    allhits = [sum(h[j] for t,h in saved.values()) for j in range(4)]
    assert allhits[2]==35 and max(allhits[:2])==162
    for c,w,m in raw:
        t,h = saved[c.key]
        assert c.target.completion==t and c.hit==bool(h[2])
    return mod,phones,tracks,raw,keep,fits,saved,allhits,resolved


def components(cases):
    # BFS on all resolved cases. Use the full set before checking witnesses.
    todo = set(cases)
    tags = {}
    while todo:
        visit = [todo.pop()]
        for c in visit:
            neighbors = {d for d in todo if (c.a,c.b)==(d.a,d.b)
                         and c.cue.keys&d.cue.keys and c.target.keys&d.target.keys}
            todo.difference_update(neighbors)
            visit.extend(neighbors)
        group = min(visit,key=lambda k:k.order).key
        tags.update((c.key,group) for c in visit)
    return tags


def bracket(track,phone,t):
    def residual(u):
        return u+dist(position(track,u),phone)/1495-t
    low,high = track[0][0],track[-1][0]
    if residual(low)>=0:
        return low,low
    if residual(high)<=0:
        return high,high
    while high-low>1e-10:
        mid = (low+high)/2
        if residual(mid)>0:
            high = mid
        else:
            low = mid
    assert residual(low)<=0<=residual(high)
    return low,high


def span(track,mark,phones,t):
    lower,upper = track[0][0],track[-1][0]
    for tick,m,_ in mark.peaks:
        y = tick/10000
        start = bracket(track,phones[m],y-.00705)[0]
        stop = bracket(track,phones[m],y+.00705)[1]
        lower,upper = max(lower,start),min(upper,stop)
    assert lower-1e-10<=t<=upper+1e-10
    return lower,upper


def margins(c,w,tracks,phones):
    a,b = tracks[c.a],tracks[c.b]
    low,high = span(a,c.cue,phones,w[0])
    start,end = span(b,c.target,phones,w[1])
    def remain(x,y):
        return y-x-dist(position(a,x),position(b,y))/1495
    lo,hi = remain(high,start)-1e-9,remain(low,end)+1e-9
    middle = previous.checkfit(phones,tracks,c,w)
    assert lo<=middle<=hi
    return lo,middle,hi,c.cue.completion/10000-end-1e-9


def tally(name,rows,saved):
    h = [saved[c.key][1] for c in rows]
    totals = [sum(v[i] for v in h) for i in range(4)]
    both = [c for c,v in zip(rows,h) if v[2] and not (v[0] or v[1])]
    lone = [c for c in both if not saved[c.key][1][3]]
    print(name,len(rows),'lastB meanB latestA priorA',*totals,'latest only vs B, vs all',len(both),len(lone))
    for key,sub in [('latest',[c for c in rows if c.hit]),('vsB',both),('vsAll',lone)]:
        print(key,'blocks',[sum(c.block==d for c in sub) for d in range(4)],
              'triples',len({c.triple for c in sub}),
              'omit mic A B C E F',*(sum(m not in c.triple for c in sub) for m in 'ABCEF'))
    return both


def main(path):
    mod,phones,tracks,raw,keep,fits,saved,allhits,resolved = capture(path)
    assert len(resolved)==718
    tags = components(resolved)
    assert set(tags.values())==keep and len(tags)==718
    print('all 937 forecasts and component checks agree, hits',*allhits)
    tally('witnessed raw',[c for c,_,_ in raw],saved)
    tally('witnessed representatives',[c for c,_,_ in raw if c.key in keep],saved)
    seen = {}
    saved_fits = {c.key:w for c,w,_ in raw}
    for mode,expected in [('nominal',(110,100)),('stress',(156,142))]:
        rows = [c for c,_,m in raw if not earlier(m[mode])
                and min(limits(mod,phones,tracks,c,mode))>=-EPS]
        reps = [c for c in rows if c.key in keep]
        assert (len(rows),len(reps))==expected
        for name,items in [('raw',rows),('representatives',reps)]:
            only = tally(mode+' '+name,items,saved)
            print('latest-only vs B spans two blocks',len({c.block for c in only})>=2)
        picked = [c for c in rows if c.hit]
        assert len(picked)==4
        seen[mode] = {c.key for c in picked}
        print(mode,'raw A-hit components',len({tags[c.key] for c in picked}),
              'track pairs',len({(c.a,c.b) for c in picked}))
        bounds = []
        for c in picked:
            values = margins(c,saved_fits[c.key],tracks,phones)
            assert abs(values[1]-fits[c.key])<1e-10
            bounds.append(values)
        print('nominal lower, witness, upper, issue minus latest B emission, all ms')
        for v in sorted(bounds):
            print('interval',*('%.6f'%(x*1000) for x in v))
        print('strict lower, nonnegative witness, negative upper, in flight',
              sum(l>EPS for l,w,h,t in bounds),sum(w>=0 for l,w,h,t in bounds),
              sum(h<-EPS for l,w,h,t in bounds),sum(t>EPS for l,w,h,t in bounds))
    print('common hits',len(seen['nominal']&seen['stress']))


if __name__=='__main__':
    main(Path(sys.argv[1]))
