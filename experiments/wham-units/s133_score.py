"""Closed forms for S133, exact throughout. Standard library only."""
import csv
import hashlib
import io
import json
from fractions import Fraction as F
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parent
R = F(4, 5)
CAPS = [F(1), F(9,10), F(17,20), F(161,200), F(801,1000), F(8001,10000)]
CODE = ['s133-plan.md','s133_score.py','s133_verify.py']


def sha(name):
    return hashlib.sha256((ROOT/name).read_bytes()).hexdigest()


def ceiling(L):
    assert L >= 0
    return L/2 if L<=1 else 1-1/(2*L)


def row(c, strong):
    L = c*c/(2*(c-R))
    w = c/L
    assert R < c <= 1 and L>=F(5,2) and ceiling(L)>=R
    assert c*(1-w/2) == R
    lag2 = c*c*(1-2*w/3)
    excess = lag2-R*R
    assert excess == (c-R)*(3*R-c)/3 > 0
    m = c*(F(1,2)-w*w/6)
    a = F(0)
    if strong:
        assert c<=F(161,200)
        d = F(1,3)-m/(2*R)
        a = (m*m/R-R/4)/(d*d)
        assert 0<a<F(2,5) and d>0
        lower = 1-c*c/R-a/4
        xy = -m*m/R+a*d*d
        assert xy==-R/4 and lower>0
    else:
        lower = (1-c)**2/(1-R)
        xy = -m*m/R
    return dict(kernel='matched' if strong else 'base',cap=c,L=L,width_us=5000*w,
                slope_per_ms=L/5,mean_xf=m,coefficient=a,lower=lower,
                corr_x=3*xy,lag1=-R,lag2=lag2,excess=excess)


def table(records):
    temp = io.StringIO(newline='')
    writer = csv.DictWriter(temp,list(records[0]),lineterminator='\n')
    writer.writeheader()
    writer.writerows(records)
    return temp.getvalue().encode('ascii')


def solve(check):
    assert ceiling(F(249,100))<R==ceiling(F(5,2))
    rows = [row(c,False) for c in CAPS]+[row(c,True) for c in CAPS[-3:]]
    e = F(1,100)
    b = (1-2*e)**2
    noisy = dict(error=e,lag1=-b*R,lag2=b*R*R,excess=R*R*b*(1-b))
    out = {'s133-bound.csv':table(rows),'s133-noise.csv':table([noisy])}
    pins = dict(code={n:sha(n) for n in CODE},
                output={n:hashlib.sha256(v).hexdigest() for n,v in out.items()})
    out['s133-ledger.json'] = (json.dumps(pins,indent=2)+'\n').encode('ascii')
    if not check:
        assert not any((ROOT/name).exists() for name in out)
    for n,v in out.items():
        if check:
            assert (ROOT/n).read_bytes()==v
        else:
            with (ROOT/n).open('xb') as file:
                file.write(v)
    return sha('s133-ledger.json')


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Enable assertions')
    start = time.process_time()
    print('PASS S133 exact formulas',solve(bool(sys.argv[1:])), 'CPU',time.process_time()-start)
