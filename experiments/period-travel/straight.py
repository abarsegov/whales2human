"""FL142. Equal emission periods on constant-velocity direct rays."""
from collections import defaultdict
from fractions import Fraction as Q
from math import hypot
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from period import A,B,V,C,balanced,groups,inventory,evaluate


def upper(x,z,err):
    # m and delta are separately relaxed to cover the whole perturbation box.
    m = (x+z)/2+err
    delta = z-x-4*err
    assert delta>0
    p = m*(C*C+V*V)/(C*C-V*V)
    best = 8*V*V*C*C*m*m/(C*C-V*V)-(C*C-V*V)*delta*delta/2
    u,w = m-delta/2,m+delta/2
    def quadratic(t):
        return V*V*((t+u)**2+(t+w)**2)-C*C*((t-u)**2+(w-t)**2)
    assert quadratic(p)==best and quadratic(p-1)<best and quadratic(p+1)<best
    return best/(2*(C-V)*delta)


def intercept(x,z):
    assert x<z and z<B*B*x
    def left(p):
        return V*V*(p+x)**2-C*C*(p-x)**2
    def right(p):
        return V*V*(p+z)**2-C*C*(z-p)**2
    def test(p):
        return left(p)*(z-p)-right(p)*(p-x)
    lo,hi = max(x,A*z),min(z,B*x)
    assert test(lo)>0 and test(hi)<0
    for _ in range(100):
        p = (lo+hi)/2
        if test(p)>0:
            lo = p
        else:
            hi = p
    assert x<lo<=hi<z and test(lo)>=0>=test(hi)
    # Rational interval enclosure for d over this P bracket.
    l = (V*V*(lo+x)**2-C*C*(hi-x)**2)/(2*C*(hi-x))
    h = (V*V*(hi+x)**2-C*C*(lo-x)**2)/(2*C*(lo-x))
    assert 0<l<=h and h-l<Q(1,10**16)
    p,d = (lo+hi)/2,(l+h)/2
    assert abs(left(p)-2*C*d*(p-x))<Q(1,10**14)
    assert abs(right(p)-2*C*d*(z-p))<Q(1,10**14)
    return p,d


def trace(p,w,s,r):
    # Middle emission at zero. At time |w|/c the hydrophone is at w.
    p = float(p)
    w = tuple(map(float,w))
    t0 = hypot(*w)/C
    def root(t):
        u = t0+t
        for _ in range(18):
            offset = [w[j]+r[j]*(u-t0)-s[j]*t for j in range(2)]
            u = t+hypot(*offset)/C
        return u
    return t0-root(-p),root(p)-t0


def check(x,z,err):
    u,w = balanced(x,z,err)
    p,d = intercept(u,w)
    assert A*w<=p<=B*u
    a,b = trace(p,(0,d),(-V,0),(V,0))
    assert abs(a-float(u))<1e-11 and abs(b-float(w))<1e-11
    ceiling = upper(x,z,err)
    assert 0<d<=upper(u,w,Q(0))<=ceiling
    solo = None
    if w<=B*u:
        period,extra = (u+w)/2,C*(w-u)/2
        solo = ((V*period)**2-extra**2)/(2*extra)
        assert 0<solo<=ceiling
        a,b = trace(period,(0,solo),(-V,0),(0,0))
        assert abs(a-float(u))<1e-11 and abs(b-float(w))<1e-11
    return d,ceiling,solo,C*(w-u)/2


def fixtures():
    a,b = trace(1,(100,0),(3,0),(-4,0))
    assert abs(a-b)<1e-13
    checked = 0
    for d in (5,100,1000):
        for w in [(0,d),(d,d),(-d,2*d)]:
            for s in [(0,0),(3,4),(-V,0)]:
                for r in [(V,0),(-4,3),(0,-5)]:
                    x,z = trace(2,w,s,r)
                    assert x<=z+1e-12 and z<=float(B*B)*x+1e-12
                    if z-x>1e-9:
                        assert float(upper(Q(x),Q(z),Q(0)))+1e-6>=hypot(*w)
                        checked += 1
    print('off-axis and collinear nonzero cases bounded',checked)


def main(path):
    fixtures()
    seq = inventory(groups(path))
    for err in (Q(0),Q(1,2000)):
        panel = defaultdict(list)
        for (date,v),row in zip(seq,evaluate(seq,err)):
            if not row[5]:
                continue
            a,b,c = [m.time for m in v[1::2]]
            assert c-b>b-a and row[6]
            result = check(b-a,c-b,err)
            panel[date,row[1]].append(result)
            if abs(row[2]-Q('21.9'))<Q(1,10000):
                print('nearest pick_ms',float(err*1000),'d upper solo spread in metres',
                      *('%.8f'%float(x) for x in result))
        assert sum(map(len,panel.values()))==4
        for (date,role),rows in sorted(panel.items()):
            d,u,s,h = zip(*rows)
            print(date,role,'pick_ms',float(err*1000),'n',len(rows),
                  'witness min max, min max upper, min spread m',
                  *('%.8f'%float(x) for x in (min(d),max(d),min(u),max(u),min(h))),
                  'solo',sum(x is not None for x in s))
    print('brackets, propagation checks and distance bounds passed')


if __name__=='__main__':
    main(Path(sys.argv[1]))
