"""TH-02. The AS bit forecast evaluated on two fixed portions of each record."""
from bisect import bisect_right
from math import log2
from random import Random
from statistics import mean, median_high
from unittest.mock import patch

from anonymous_context import token
import anonymous_encode as original
from anonymous_decode import decode
from pulse_model import quantize, correct
from pulse_bits import Encoder

L = [0.0]+[12-log2(j) for j in range(1,4097)]


def features(x, y, j, lag):
    now = x[j]
    u = x[max(0,j-95):j+1]
    i = bisect_right(y,now)
    v = y[max(0,i-96):i]
    both = sorted(u+v)
    n = len(both)-bisect_right(both,now-8000)
    def pace(s,k,default):
        a = s[-k-1:]
        return median_high([b-c for c,b in zip(a,a[1:])]) if len(a)>1 else default
    p = pace(u,7,500)
    last = now-u[-2] if len(u)>1 else p
    i = bisect_right(y,now-lag)
    context = token(tuple(t-now for t in u),tuple(t+lag-now for t in y[max(0,i-96):i]))
    return p, ((p.bit_length(),(last>p)-(last<p)),(n.bit_length(),pace(both,8,0).bit_length()),context)


def score(x,y,lag=0,check=False,totals=None):
    # Learn all three nested predictions together. X and Y are integer ms.
    base = {}
    tables = [{} for _ in 'ABC']
    early,late = [0.0]*3,[0.0]*3
    trace = [[] for _ in 'ABC'] if check else None
    for j,t in enumerate(x[:-1]):
        expected,keys = features(x,y,j,lag)
        d = x[j+1]-t-expected
        width = abs(d).bit_length()
        word = f'{width:05b}'+(str(int(d<0)) if width else '')
        target = early if x[j+1]<30000 else late if t>=30000 else None
        pre = ''
        for digit in word:
            z = int(digit)
            counts = base.setdefault(pre,[0,0])
            p = quantize(2*counts[1]+1,2*sum(counts)+2)
            counts[z] += 1
            for level in range(3):
                stat = tables[level].setdefault((pre,keys[level]),[0,0,0])
                old,p = p,correct(p,stat)
                stat[0] += 1
                stat[1] += z
                stat[2] += old
                if target is not None:
                    target[level] += L[p if z else 4096-p]
                if check:
                    trace[level].append((p,z))
            pre += digit
        if target is not None:
            for i in range(3):
                target[i] += max(0,width-1)
        if check:
            for a in trace:
                a.extend((2048,int(c)) for c in bin(abs(d))[3:])
    if check:
        for level,mode in enumerate('ABC'):
            actual = []
            class Capture(Encoder):
                def bit(self,p1,value=None):
                    actual.append((p1,value))
                    return super().bit(p1,value)
            with patch.object(original,'Encoder',Capture):
                packet = original.encode(x,y,mode,lag)
            assert actual == trace[level] and decode(packet,y,mode,lag)==x
        trunc = score([v for v in x if v<30000],[v for v in y if v<30000],lag)
        assert trunc[0]==early[1]-early[2]
    if totals is not None:
        totals.extend(zip(early,late))
    return (early[1]-early[2],late[1]-late[2],late[0]-late[2])


def choose(a,b):
    delta = a[0]-b[0]
    first = .5 if abs(delta)<=1e-10 else float(delta>0)
    return (first,(2*first-1)*(a[1]-b[1]),
            first*a[1]+(1-first)*b[1],first*a[2]+(1-first)*b[2])


def artificial(seed,planted):
    def scaled(d,t):
        return d*(5 if (t//20000)%2 else 3)//4
    def side(s):
        rng = Random(s)
        t = [0]
        while t[-1]<60000:
            t.append(t[-1]+scaled(rng.randint(380,620),t[-1]))
        return t[:-1]
    y,z = side(seed+100000),side(seed+200000)
    x = [1000]
    rng = Random(seed)
    while x[-1]<60000:
        t = x[-1]
        if planted:
            short = (t-y[bisect_right(y,t)-1]<240) != (rng.random()<.1)
        else:
            short = rng.random()<.5
        x.append(t+scaled((350 if short else 650)+rng.randint(-35,35),t))
    return x[:-1],y,z


def calibration():
    rows = []
    for planted in (False,True):
        values = []
        for seed in range(2800,3200):
            x,y,z = artificial(seed,planted)
            if seed==2800:
                for lag in (4000,10000):
                    score(x,y,lag,True)
            values.append(choose(score(x,y,check=seed<2803),score(x,z,check=seed<2803)))
        rows.append([mean(v) for v in zip(*values)])
        print('planted',planted,len(values),'first D G H',*(f'{v:+.8f}' for v in rows[-1]))
    s,d,g,_ = rows[1]
    print('pass',s>=.70 and d>0 and g>0 and abs(rows[0][1])<d/2)
    print('exact encoder traces, packet reconstructions and prefix checks passed')


if __name__=='__main__':
    calibration()
