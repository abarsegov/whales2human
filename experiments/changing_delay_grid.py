"""MS-02. Check a timing grid against off-grid drift on matched inputs."""
from collections import Counter,defaultdict
from fractions import Fraction as F
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import changing_delay_controls as c
import numpy as np

S,U = c.S,c.UNIT
RATES = tuple(k for k in range(-14,15) if 10<=abs(k)<=14)  # units of .0005


def inject(a,k):
    # Delay slope k/2000, input ticks 1000 times as long as subticks.
    out = []
    for j,tick in enumerate(a):
        time = int(tick)*1000
        z = time+35_000_000+round(F(k*(time-15*U),2000))+(2-j%5)*100_000
        if (j+1)%7 and 0<=z<60*U:
            out.append(z)
    return np.array(out,dtype=np.int64)


def fit_line(pairs,fallback):
    n = len(pairs)
    x = [a-15*U for a,b in pairs]
    y = [b-a for a,b in pairs]
    xx = n*sum(v*v for v in x)-sum(x)**2
    if n<2 or xx==0:
        return fallback
    xy = n*sum(u*v for u,v in zip(x,y))-sum(x)*sum(y)
    slope = max(-F(1,100),min(F(1,100),F(xy,xx)))
    offset = max(-U,min(U,(F(sum(y))-slope*sum(x))/n))
    return slope,F(offset)


def arrival(tick,line):
    slope,offset = line
    t = int(tick)*1000
    return round(t+offset+slope*(t-15*U))


def fitted(a,b):
    _,p,_,hits,_ = c.refit(a,b)
    slope,offset = p
    R = F(slope,1000),F(offset*1000)
    # For each eligible original A row, seek the first remaining B in range.
    idx = 0
    pairs = []
    y = b[(b>=2*U)&(b<28*U)]
    for tick in a[a<30*S]:
        mapped = arrival(tick,R)
        if not 2*U<=mapped<28*U:
            continue
        idx = max(idx,int(y.searchsorted(mapped-c.TOL)))
        if idx<len(y) and y[idx]<=mapped+c.TOL:
            pairs.append((int(tick)*1000,int(y[idx])))
            idx += 1
    assert len(pairs)==hits
    assert sum(abs(arrival(t//1000,R)-u) for t,u in pairs)==c.assess(
        a[a<30*S],y,p)[1]
    return R,fit_line(pairs,R)


def outcome(m,a,b,line):
    enough = passes = True
    for start,stop,lo,hi in ((0,30,2,28),(30,60,32,58)):
        x = np.array([arrival(z,line) for z in a if start*S<=z<stop*S],dtype=np.int64)
        x = x[(x>=lo*U)&(x<hi*U)]
        y = b[(b>=lo*U)&(b<hi*U)]
        h = c.ordered(x,y)[0]
        assert h==m.match(x,y)
        enough &= min(len(x),len(y))>=12
        passes &= 5*h>=4*max(len(x),len(y))
    return int(enough),int(enough and passes)


def synthetic():
    x = np.arange(4,27,dtype=np.int64)*S
    line = F(11,2000),F(35_000_000)
    y = np.array([arrival(v,line) for v in x])
    pairs = list(zip((int(v)*1000 for v in x),map(int,y)))
    assert fit_line(pairs,None)==line
    assert fit_line([(0,2*U),(U,4*U)],None)==(F(1,100),F(U))
    assert fit_line([(0,-2*U),(U,-2*U)],None)==(-F(1,100),F(-U))
    assert fit_line([],line)==line
    assert arrival(0,(F(0),F(3,2)))==2 and arrival(0,(F(0),F(5,2)))==2
    assert fitted(x,y)==fitted(np.r_[x,41*S],np.r_[y,40*U])


def common(m):
    windows,tracks = m.ranges_and_tracks(m.records())
    rows = defaultdict(list)
    counts,veto = Counter(),Counter()
    for (date,aid,bid),minute,old,a,b in m.cases(windows,tracks):
        counts[date] += 1
        if old:
            veto[date] += 1
            continue
        arms = b*1000,m.plant(a),m.rotate(b)
        if not c.possible(a,arms):
            continue
        vals = [m.evaluate(a,y) for y in arms]
        if all(r[model][-2] for r in vals for model in m.MODELS):
            rows[date].append(((minute,aid),a,arms,vals))
    for i,d in enumerate(m.DATES):
        orig = rows[d]
        passed = sum(r[3][1]['moving'][-1] for r in orig)
        assert (counts[d],veto[d],len(orig),passed)==[
            (1139,0,227,183),(1313,1,220,178),(4375,0,602,481)][i]
        assert all(not r[3][k]['moving'][-1] for r in orig for k in (0,2))
        assert all(not v['fixed'][-1] for r in orig for v in r[3])
        print('replay',d,counts[d],veto[d],len(orig),passed)
    return rows


def summary(pairs):
    covered,success = map(sum,zip(*pairs))
    return covered,success,len(pairs)-covered,covered-success


def main(root):
    if not __debug__:
        raise ValueError('assertions required')
    m = c.source(root)
    synthetic()
    print('synthetic line, clamping, rounding and future invariance checks passed')
    rows = common(m)
    adequate = {'R':True,'C':True}
    print('blocks report covered, passes, uncovered, misses despite coverage')
    for i,date in enumerate(m.DATES):
        panel = rows[date]
        distinct = {key:a for key,a,_,_ in panel}
        n = len(distinct)
        assert n==[133,133,292][i]
        print('date',date,'sources',n,'pairs',len(panel))
        for j,label in [(0,'real'),(2,'rotation')]:
            outcomes = defaultdict(list)
            for _,a,arms,_ in panel:
                y = arms[j]
                for name,line in zip(('R','C'),fitted(a,y)):
                    outcomes[name].append(outcome(m,a,y,line))
            for name in ('R','C'):
                result = summary(outcomes[name])
                print(label,name,*result)
                if label=='rotation' and name=='C':
                    adequate[name] &= result[0]>=20 and 20*result[1]<=len(panel)
        rates = defaultdict(dict)
        for k in RATES:
            scores = defaultdict(list)
            for a in distinct.values():
                y = inject(a,k)
                if k==12:
                    assert np.array_equal(y,m.plant(a))
                R,C = fitted(a,y)
                for name,line in [('known',(F(k,2000),F(35_000_000))),('R',R),('C',C)]:
                    scores[name].append(outcome(m,a,y,line))
            report = []
            for name in ('known','R','C'):
                result = summary(scores[name])
                report.extend([name,*result])
                rates[name][k] = result[1]/n
                if name in adequate:
                    adequate[name] &= 5*result[1]>=4*n
                    if name=='C':
                        adequate[name] &= result[0]>=20
                if name=='R' and k==12:
                    assert result[1]==n
            print('slope %.4f' % (k/2000),*report)
        for name,v in rates.items():
            grid = [r for k,r in v.items() if k%2==0]
            half = [r for k,r in v.items() if k%2]
            print('rates',name,'min grid %.6f max half %.6f min half %.6f' %
                  (min(grid),max(half),min(half)))
    print('adequate R',adequate['R'],'C',adequate['C'])


if __name__=='__main__':
    main(Path(sys.argv[1]))
