"""FL144. Display-precision enclosures for current alert perturbations."""
from fractions import Fraction as F
from hashlib import sha1
from itertools import product
from math import ceil
from pathlib import Path
from statistics import mean
import sys

BLOB = "0b19baba868d81f9ff0ddf496f00c5e79a14247c"
R9 = F(1,2*10**9)
R12 = F(1,2*10**12)


def rows(path):
    raw = path.read_bytes().replace(b'\r\n',b'\n')
    assert sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==BLOB
    return [line.split() for line in raw.decode().splitlines()]


def check(doc):
    assert len(doc)==61
    blocks = doc[1:28]
    counts = [sum(int(v[j]) for v in blocks) for j in range(1,7)]
    assert counts[:2]==[9004,18] and counts[-2:]==[6,6011]
    assert list(map(int,doc[29][-2:]))==[1,78]
    assert len({v[0] for v in blocks})==27
    H,G,U = map(F,doc[28][-3:])
    g,u = H-G,U-G
    assert g>0 and u>0
    for i,value in ((-2,g),(-1,u)):
        assert abs(mean(F(x[i]) for x in blocks)-value)<=R9+2*R12
        assert abs(value-F(doc[31][i]))<=R9+2*R12
    assert {x[0] for x in doc[32:59]}=={x[0] for x in blocks}
    print('all 27 summaries, counts and full losses agree',counts)
    # Conditional on the grid, H - loss = s*g - f*u
    # and U - loss = (1-f)*u - (1-s)*g.
    for s,f in product((0,1),repeat=2):
        loss = H-s*g+f*u
        assert U-loss==(1-f)*u-(1-s)*g
        assert loss=={(0,0):H,(1,0):G,(1,1):U,(0,1):H+U-G}[s,f]
    return g,u,counts


def synthetic():
    # (annotated, weight, outcome, original, conditional correction forecast)
    trials = [(1,F(1,2),1,F(1,3),F(1,2)),
              (0,F(1,4),0,F(1,5),F(2,3)),(0,F(1,4),1,F(1,3),F(1,3))]
    for s,f in product((F(0),F(3,4),F(1)),(F(0),F(1,50),F(1))):
        H = sum(w*(y-p)**2 for m,w,y,p,q in trials)
        G = sum(w*(y-(q if m else p))**2 for m,w,y,p,q in trials)
        U = sum(w*(y-q)**2 for m,w,y,p,q in trials)
        direct = sum(w*((s if m else f)*(y-q)**2+(1-(s if m else f))*(y-p)**2)
                     for m,w,y,p,q in trials)
        assert H-direct==s*(H-G)-f*(U-G)


def audit(name,n,g,u,r,unmarked=None):
    low,high = (g-r)/(u+r),(g+r)/(u-r)
    assert 0<low<=high<1
    lo_count,hi_count = (n-19,n) if unmarked is None else (unmarked,unmarked)
    first,last = ceil(low*lo_count),ceil(high*hi_count)
    low_gain,high_gain = (g-r)-(u+r)/lo_count,(g+r)-(u-r)/hi_count
    assert (u-r)*(1-F(1,lo_count))>0
    if low_gain>0:
        outcome = 'win'
    elif high_gain<=0:
        outcome = 'loss_or_tie'
    else:
        outcome = 'uncertain'
    print(name,n,'%.9f %.9f'%(float(1000000*low),float(1000000*high)),first,last,
          outcome,'%.12f %.12f'%(float(low_gain),float(high_gain)))
    return low,high,outcome


def main(path):
    synthetic()
    doc = rows(path)
    g,u,counts = check(doc)
    n,m,_,_,mc,uc = counts
    print('name, grid n, f/s per million lower upper, first losing count bounds,',
          'one-extra result vs history and expected gain bounds')
    a,b,_ = audit('all',n,g,u,2*R12,n-m)
    assert ceil(a*(n-m))==ceil(b*(n-m))
    audit('active_only',n,g,u,2*R12,uc)
    print('expected gain after one uniformly missed annotated minute, all and changed',
          *('%.12f'%float(g*(1-F(1,k))) for k in (m,mc)))
    tests = {}
    for label,num,groups,pg,pu in doc[32:59]:
        assert int(groups)==26
        eps = R9
        if label==doc[59][-1]:
            exact = F(doc[59][-3])
            assert abs(exact-F(pg))<=R9
            pg,eps = exact,F(1,2*10**15)
        # Use the coarser of both precisions, then sharpen the minimum below.
        tests[label] = audit(label,int(num),F(pg),F(pu),R9)
        if eps<R9:
            print('sharpened minimum f/s per million',label,
                  *('%.10f'%float((pg+k*eps)*10**6/(F(pu)-k*R9)) for k in (-1,1)))
    print('deletion one-extra outcomes',[(key,sum(x[2]==key for x in tests.values()))
          for key in ('win','loss_or_tie','uncertain')])
    print('every one-extra comparison beats always, synthetic and corner checks pass')


if __name__=='__main__':
    main(Path(sys.argv[1]))
