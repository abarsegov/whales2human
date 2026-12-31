"""FL246. Uniform-bin check on two slices, separate from bound.py."""
from fractions import Fraction as Q
from math import isqrt

S = 10**18


def root_lo(x):
    assert x >= 0
    return Q(isqrt((x.numerator*S*S)//x.denominator), S)


def root_hi(x):
    z = root_lo(x)
    return z if z*z == x else z + Q(1,S)

T = Q(5321,120000)+Q(8,1000)
tau = Q(15,1385)
G = (1410*T+2*1400*Q(5,100)/1385)/240
m = (10*T+Q(5,10000))/240
K, J = Q(591,1000), Q(182,1000)
R = root_hi((1-tau*tau)*Q(20,1000)**2+4*tau*tau)
target = Q(7537639,1000000)


def certify(a,b,n):
    r = b/(4*(1+tau))
    best = Q(0)
    for i in range(n):
        x, z = Q(i,n), Q(i+1,n)
        uhi = root_hi(1-(a/2)**2*x)
        ulo = root_lo(1-(a/2)**2*z)
        vhi = root_hi(1-x)
        vlo = root_lo(1-z)
        L = min(Q(2), a/2+ulo/vhi)
        assert L > m
        d2 = uhi*uhi+r*r-2*r*ulo*vlo
        distance = root_hi(d2)
        f = b/2+2*J*r-b*max(x-K,0)**2+R*max(r,distance)+tau*b*Q(1,100)+(1+tau)*m/(L-m)
        best = max(best, f*50000/1400)
    return best


def ceil_decimal(x, places=9):
    scale=10**places
    k=(x.numerator*scale+x.denominator-1)//x.denominator
    return f'{k//scale}.{k%scale:0{places}d}'

if __name__ == '__main__':
    assert Q(27,100) < Q(305,1000) < G
    for q in (Q(0), Q(1), Q(1,2), 1-(Q(27,200))**2):
        lo,hi=root_lo(q),root_hi(q)
        assert lo*lo <= q <= hi*hi
    n=32768
    for a,b in ((Q(27,100),Q(305,1000)),(Q(305,1000),G)):
        cap=certify(a,b,n)
        print('slice',str(a),str(b),'bins',n,'cap_us',ceil_decimal(cap),'PASS' if cap < target else 'FAIL',flush=True)
        assert cap < target
