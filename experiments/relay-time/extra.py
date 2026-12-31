"""FL154. Seek one set of emission times across four or five receivers."""
from bisect import bisect_left,bisect_right
from collections import Counter,defaultdict
from itertools import product
from math import dist
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from hits import capture,span,bracket
from previous import position,earlier,EPS
from relay import limits

ABS = .00705
DIFF = .00310
PAD = 1e-9
C = 1495


class Pair:
    def __init__(self,mod,phones,tracks,c,w):
        self.loc = mod.location
        self.phones = phones
        self.extra = sorted(set(phones)-set(c.triple))
        assert len(self.extra)==2
        self.paths = (tracks[c.a],tracks[c.b])
        self.w = w
        marks = (c.cue,c.target)
        self.picks = {m:tuple(next(v/1e4 for v,r,_ in mark.peaks if r==m)
                              for mark in marks) for m in c.triple}
        self.box = tuple(span(h,m,phones,t) for h,m,t in zip(self.paths,marks,w,strict=True))
        self.box = tuple((max(h[0][0],lo-PAD),min(h[-1][0],hi+PAD))
                         for (lo,hi),h in zip(self.box,self.paths))
        self.windows = {m:tuple((self.f(j,m,lo)-ABS-PAD,self.f(j,m,hi)+ABS+PAD)
                        for j,(lo,hi) in enumerate(self.box)) for m in self.extra}
        self.valid = all(1<=lo<=hi<=1199 for limits_ in self.windows.values() for lo,hi in limits_)

    def f(self,j,m,t):
        return t+dist(self.loc(self.paths[j],t),self.phones[m])/C

    def slack(self,x,y):
        return y-x-dist(self.loc(self.paths[0],x),self.loc(self.paths[1],y))/C

    def candidates(self,m,peaks,shift,audit):
        # Work in ticks throughout list selection. No rounding to a new bin.
        columns = []
        for lo,hi in self.windows[m]:
            begin = bisect_left(peaks,(lo-PAD)*1e4-shift)
            end = bisect_right(peaks,(hi+PAD)*1e4-shift)
            values = [(z+shift)/1e4 for z in peaks[begin:end] if lo<=(z+shift)/1e4<=hi]
            if audit:
                assert values==[(z+shift)/1e4 for z in peaks if lo<=(z+shift)/1e4<=hi]
            columns.append(values)
        return [(u,v) for u,v in product(*columns) if u!=v]

    def valid_point(self,picks,x,y):
        if self.slack(x,y)<0:
            return False
        for m,(a,b) in picks.items():
            e,f = self.f(0,m,x)-a,self.f(1,m,y)-b
            if abs(e)>ABS or abs(f)>ABS or abs(e-f)>DIFF:
                return False
        # Independent linear interpolation and forward projection at each pick.
        pos = [position(h,t) for h,t in zip(self.paths,(x,y))]
        assert dist(*pos)<=C*(y-x+1e-11)
        for m,pair in picks.items():
            u,v = [a-t-dist(p,self.phones[m])/C for a,t,p in zip(pair,(x,y),pos)]
            assert max(abs(u),abs(v))<=ABS+1e-11 and abs(u-v)<=DIFF+1e-11
        return True

    def solve(self,extra):
        picks = self.picks|extra
        if self.valid_point(picks,*self.w):
            return 'witness'
        ((a,b),(c,d)) = self.box
        for m,(x,y) in extra.items():
            a = max(a,bracket(self.paths[0],self.phones[m],x-ABS-PAD)[0])
            b = min(b,bracket(self.paths[0],self.phones[m],x+ABS+PAD)[1])
            c = max(c,bracket(self.paths[1],self.phones[m],y-ABS-PAD)[0])
            d = min(d,bracket(self.paths[1],self.phones[m],y+ABS+PAD)[1])
        pending = [(a,b,c,d)]
        unresolved = False
        for _ in range(10000):
            if not pending:
                return 'unresolved' if unresolved else 'incompatible'
            a,b,c,d = pending.pop()
            if a>b+PAD or c>d+PAD or self.slack(a,d)<-PAD:
                continue
            if a>b or c>d:
                unresolved = True
                continue
            if any(self.f(1,m,c)-self.f(0,m,b)>y-x+DIFF+PAD or
                   self.f(1,m,d)-self.f(0,m,a)<y-x-DIFF-PAD for m,(x,y) in picks.items()):
                continue
            u,v = (a+b)/2,(c+d)/2
            if self.valid_point(picks,u,v):
                return 'witness'
            if max(b-a,d-c)<=1e-7:
                unresolved = True
            elif b-a>d-c:
                pending.extend([(a,u,c,d),(u,b,c,d)])
            else:
                pending.extend([(a,b,c,v),(a,b,v,d)])
        return 'unresolved'

    def search(self,lists):
        if any(not v for v in lists.values()):
            return 'no pair'
        result = 'incompatible'
        for choice in product(*lists.values()):
            state = self.solve(dict(zip(lists,choice)))
            if state=='witness':
                return state
            if state=='unresolved':
                result = state
        return result


def run(items,peaks,hits):
    scores = Counter()
    stats = defaultdict(Counter)
    controls = Counter()
    covered = 0
    for pair in items:
        if hits:
            inject = {m:sorted(pair.f(j,m,t)*10000 for j,t in enumerate(pair.w))
                      for m in pair.extra}
            assert pair.search({m:pair.candidates(m,inject[m],0,True)
                                for m in pair.extra})=='witness'
        real = {m:pair.candidates(m,peaks[m],0,hits) for m in pair.extra}
        answer = pair.search(real)
        scores[answer] += 1
        each = [pair.search({m:real[m]}) for m in pair.extra]
        for m,status in zip(pair.extra,each):
            stats[m][status] += 1
        if answer=='witness':
            assert each==['witness','witness']
        if not pair.valid:
            continue
        covered += 1
        for step in range(-10,11):
            if not step:
                controls[step] += int(answer=='witness')
            else:
                fake = {m:pair.candidates(m,peaks[m],step*1000,False) for m in pair.extra}
                status = pair.search(fake)
                controls[step] += int(status in ('witness','unresolved'))
    print('newest A hits' if hits else 'all nominal representatives',len(items))
    print('both',sorted(scores.items()))
    for m in sorted(stats):
        print('individual',m,sum(stats[m].values()),sorted(stats[m].items()))
    print('control eligible',covered,'observed',controls[0])
    shifted = [controls[x] for x in range(-10,11) if x]
    print('displaced counts including unresolved',*shifted,'max',max(shifted))
    if hits:
        print('all insertion checks pass, primary',scores['witness']==4 and
              covered==4 and controls[0]>max(shifted))


def main(path):
    mod,phones,tracks,raw,keep,fits,saved,_,resolved = capture(path)
    _,peak_table,_,end = mod.parent_module()['inputs'](25)
    assert end==12000000
    peaks = {m:sorted(peak_table[m]) for m in phones}
    rows = [(c,Pair(mod,phones,tracks,c,w)) for c,w,m in raw if c.key in keep
            and not earlier(m['nominal']) and min(limits(mod,phones,tracks,c,'nominal'))>=-EPS]
    hits = [p for c,p in rows if c.hit]
    assert len(rows)==100 and len(hits)==4
    assert {c.key for c,p in rows if c.hit}=={
        c.key for c,w,m in raw if c.hit and not earlier(m['nominal'])
        and min(limits(mod,phones,tracks,c,'nominal'))>=-EPS}
    run(hits,peaks,True)
    run([p for c,p in rows],peaks,False)
    print('forward witnesses checked and four candidate lists independently scanned')


if __name__=='__main__':
    main(Path(sys.argv[1]))
