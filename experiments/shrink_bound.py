"""One common shrinkage factor after repeated slow marks. No raw input required."""
from fractions import Fraction as Q
from hashlib import sha256
from pathlib import Path
import sys

DIGEST = 'cb0b302a9a42d0dbf05cff75d75be81947969da7ebf7b684ddce285b7ded1a07'
EPS = Q(1,10000)


def mean(values):
    items = list(values)
    return sum(items,Q(0))/len(items)


def read(path):
    text = Path(path).read_text(encoding='utf-8-sig').strip()
    assert sha256(text.encode('utf-8')).hexdigest()==DIGEST
    panels = {}
    for line in text.splitlines():
        v = line.split()
        if v[:1]==['shift']:
            shift = int(v[1])
            rows, included = {}, []
        elif v[:1]==['included']:
            included.append(int(v[1]))
        elif v[1:2]==['repeat']:
            num = int(v[2])
            fields = tuple(map(Q,v[3:]))
            assert len(fields)==6
            base,quarter,last,zero,gain,move = fields
            assert abs(base-quarter-gain)<=3*EPS
            assert move>0 and abs(gain)<=move+2*EPS
            if v[0]!='equal':
                rows[int(v[0])] = (num,fields)
                continue
            assert num==len(set(included))==len(included)
            vals = [rows[i][1] for i in included]
            n = sum(rows[i][0] for i in included)
            assert all(abs(mean(col)-expected)<=EPS for col,expected in zip(zip(*vals),fields))
            if shift==0:
                assert included==[0,1,2,5] and n==114
                assert fields==tuple(map(Q,'17.2152 19.9867 15.7221 33.4619 -2.7715 7.2419'.split()))
            panels[shift] = vals,fields
            print('shift groups repeats base quarter last gain move',
                  shift,included,n,*(v[3:6]+v[7:9]))
    assert set(panels)=={0,-10,10}
    return panels


def uniform(panel):
    rows,overall = panel
    # x is the fraction of one quarter-step, i.e. reduction x/4.
    # At one step the pooled gain is negative. Concavity and G(0)=0
    # imply G(x)<=x*G(1)<0 for x>=1. We only have to check [0,1].
    assert overall[4]+EPS<0
    bounds = [(g+EPS,l+EPS) for *_,g,l in rows]
    knots = {Q(0),Q(1)}
    for g,l in bounds:
        x = (g+l)/(2*l)
        if 0<=x<=1:
            knots.add(x)

    def envelope(x):
        return mean(min(x*l,g+(1-x)*l) for g,l in bounds)

    value,at = max((envelope(x),x) for x in knots)
    assert value>=0
    need = overall[0]-overall[2]-2*EPS
    print('maxBound fraction',value,'at envelope reduction',at/4)
    print('saving upper / tie needs at least / last advantage lower',
          *(f'{float(z):.8f}' for z in (value,need,need-value)))
    print('last strictly better for all',value<need,'saving 1m ruled out',value<1)
    return value,need


def grid(panel,exact,need):
    # Independent grid calculation in integers of the last printed unit.
    # Every x is within half a step of a grid point. An absolute error
    # changes by at most the absolute change in its forecast.
    steps = 100000
    scale = 10000
    data = [(int(g*scale)+1,int(l*scale)+1) for *_,g,l in panel[0]]
    best = max(sum(min(i*l,steps*(g+l)-i*l) for g,l in data)
               for i in range(steps+1))
    factor = steps*scale*len(data)
    lower = Q(best,factor)
    upper = lower+Q(sum(l for g,l in data),2*factor)
    assert lower<=exact<=upper
    print('grid lower upper for envelope maximum',
          f'{float(lower):.8f}',f'{float(upper):.8f}','upper below hurdle',upper<need)


if __name__=='__main__':
    if not __debug__:
        raise ValueError('run with assertions enabled')
    panels = read(sys.argv[1])
    for shift, panel in panels.items():
        print('shift',shift)
        grid(panel,*uniform(panel))
