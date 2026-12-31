"""Analytic S102 supplement. No measured inputs. Exact rational certificates."""
from fractions import Fraction as F
from math import comb,factorial
import json


def constants():
    # q = integral (1-tanh(40x)) on [0,1]. Use the positive atanh series for log 2.
    loglo=sum(F(2,(2*j+1)*3**(2*j+1)) for j in range(12))
    loghi=loglo+F(2,25*3**25)*F(9,8)
    tail=F(1,2**80)
    q0,q1=(loglo-tail)/40,loghi/40
    # Extend r to infinity. Bound by consecutive geometric-series integrals.
    e=sum(F((-1)**(j-1),3200*j*j) for j in range(1,161))
    r0=e-tail*(F(1,40)+F(1,3200))
    r1=e+F(1,3200*161**2)
    assert 0<2*r1<q0 and r0>0 and q1<F(7,400)
    a0=1/(1-4*q0+6*r1)
    a1=1/(1-4*q1+6*r0)
    b0=a1*(-6*q1+12*r0)
    b1=a0*(-6*q0+12*r1)
    assert 1<a0<a1 and -1<b0<b1<0
    assert a0*(1-2*tail)+b0>0 and F(4,5)*a1**2<1
    # Use integral x f(x) dx = 1/2 for the cross term of f^2.
    upper=a1**2*(1-(1-2*tail)/40)+b1-b1**2/3-1
    lower=a0**2*F(39,40)+b0-b0**2/3-1
    assert F(979,100000)<lower<upper<F(98,10000)
    assert a1<F(10727,10000) and b1<F(-1082,10000)
    return lower,upper


def matrix(v,n):
    # Product of the replicated edge matrix and the centered moment matrix.
    c=F(16,9)
    x,y,z,w=F(1),F(0),F(0),F(0)
    for _ in range(n):
        t=v*v*w
        x,y,z,w=x+c*t,c*(v*z+t),c*(v*y+t),c*(x+v*y+v*z+t)
    return x


def runs(v,n):
    # Independent decomposition of each edge subset into maximal occupied runs.
    u=[F(1),F(0)]
    normal=[F(1)]
    for j in range(1,n+1):
        if j>1:
            u.append(v*(u[-1]+u[-2]))
        normal.append(normal[j-1]+sum(F(16,9)**r*u[r]**2*normal[max(0,j-r-1)]
                                      for r in range(2,j+1)))
        assert normal[j]==matrix(v,j)
    return normal[-1]


def logcosh_upper(t,q):
    # Geometric upper bound on the tail of cosh, positive lower bound on exp(q).
    assert t<=1 and q>0
    upper=sum(t**(2*i)/factorial(2*i) for i in range(10))+2*t**20/factorial(20)
    assert upper < sum(q**i/factorial(i) for i in range(14))
    return q


def cdf(p):
    return sum(comb(720,j)*p**j*(1-p)**(720-j) for j in range(6))


def binary_flag(b,log_bound):
    # Probability of same sign and at least one near-zero endpoint.
    t=logcosh_upper(40*b,log_bound)
    h=F(10727,10000)*t/40-F(1082,10000)*b*b/2
    assert 0<h<b<1
    ps=b*(2-b)/2-F(2,5)*h*(2-h)
    pg=b*(2-b)/10
    return pg,ps


def main():
    lo,hi=constants()
    j=runs(F(98,10000),29)
    d=j**48-1
    assert d<F(504,1000)
    # p=G(jump call), q=S(jump call). A p>=2/5 with q<=1/20 is impossible.
    assert (F(2,5)-F(1,20))**2>F(504,1000)*F(2,5)*F(3,5)
    # The derivative of (p-.05)^2/[p(1-p)] has sign (p-.05)(.90p+.05).
    b=F(1,40)
    g,s=binary_flag(b,F(433781,10**6))
    assert cdf(g)>F(85,100) and cdf(s)<F(34,1000)
    # Exact signs with a bounded amplitude error of 10 microseconds at 5 ms scale.
    err=F(1,500)
    low=b-err
    high=b+err
    _,smin=binary_flag(low,F(374253,10**6))
    gmax=high*(2-high)/10
    assert cdf(gmax)>F(81,100) and cdf(smin)<F(46,1000)
    print('PASS S102 sign bound and near-zero flag. Decimal diagnostics follow.')
    print(json.dumps(dict(v_range=[float(lo),float(hi)],chi2_bound=float(d),power=float(cdf(g)),
                          size_bound=float(cdf(s)),robust_power_bound=float(cdf(gmax)),
                          robust_size_bound=float(cdf(smin))),sort_keys=True))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Use assertions')
    main()
