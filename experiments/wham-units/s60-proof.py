"""After-study explanation of the OnGrid gain-4 support gap, no panel needed.

For integer h=2,3,4,5 and 14 steps, absolute sine has seven phase
residues modulo pi, each twice. With smallest distance d to a zero,
0<=d<=pi/14, the sorted distances are d, pi/7-d, pi/7+d, ...,
3*pi/7-d, 3*pi/7+d. Bound normalized minimum and its counterpart
in any two-level explanation using exact rational enclosures.
"""
from fractions import Fraction as F
from math import factorial,gcd


def atan_partial(q,n):
    return sum(F((-1)**j,(2*j+1)*q**(2*j+1)) for j in range(n+1))


def sin_partial(x,n):
    return sum((-1)**j*x**(2*j+1)/factorial(2*j+1) for j in range(n+1))


def tanh4_bounds(k):
    # Alternating series at both ends. All arguments stay below pi/2.
    lo=8*sin_partial(F(314159,100000)*k/14,7)
    hi=8*sin_partial(F(314160,100000)*k/14,8)
    assert 0<lo<hi<8
    a=sum(lo**j/factorial(j) for j in range(41))
    # Positive Taylor terms. Ratio after the first omitted term is <= hi/42.
    b=sum(hi**j/factorial(j) for j in range(41))+hi**41/factorial(41)/(1-hi/42)
    return (a-1)/(a+1),(b-1)/(b+1)


def main():
    assert all(gcd(7,h)==1 for h in (2,3,4,5))
    # Machin's identity and adjacent lower/upper partial sums.
    assert F(314159,100000)<16*atan_partial(5,7)-4*atan_partial(239,2)
    assert F(314160,100000)>16*atan_partial(5,8)-4*atan_partial(239,1)
    lower=[F(x,1000) for x in (711,939,986,996,998,999)]
    upper=F(712,1000)
    for j,y in enumerate(lower):
        a,b=tanh4_bounds(j+1)
        assert a>y
        if not j:
            assert b<upper
    amp=F(14,100)
    # Increasing in the smallest ordinate. Every other ordinate has a lower bound.
    smooth=7*(amp*upper)**2/(upper**2+sum(x*x for x in lower))
    assert smooth<F(1091,10000)**2
    # At two specified indices |x|<=z, the other 12 have |x|<=15z/13.
    discrete=14*amp**2/(2+12*F(15,13)**2)
    assert discrete>F(1235,10000)**2
    # Rounding can absorb at most one sample across the two descriptions.
    assert F(1235-1091,10000)*6976>96+1
    print('PASS rational bounds, gain 4 OnGrid excludes support throughout 0 to 96 samples')


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    main()
