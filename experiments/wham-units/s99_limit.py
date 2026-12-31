"""Exact arithmetic for the S99 post-run total-variation bound. No event data."""
from fractions import Fraction as F
from math import factorial


def main():
    # The positive Taylor terms through degree 3 already imply log(2)<.7.
    assert sum(F(7,10)**j/factorial(j) for j in range(4))>2
    qmax=F(7,400)
    amax=1/(1-4*qmax)
    assert amax==F(100,93) and F(4,5)*amax**2<1
    assert 6*qmax<F(1,2)  # tanh(40)>tanh(1)>1/2.
    # After multiplying by 1/A, the two moment identities and L1
    # expression are affine in q,r. Check all three coefficients.
    for q,r in [(0,0),(1,0),(0,1)]:
        inv=1-4*q+6*r
        slope=-6*q+12*r
        assert (1-q)+F(slope,2)==inv
        assert F(1,2)-r+F(slope,3)==F(inv,2)
        assert 1-inv-F(slope,2)+q==8*q-12*r
    T=48*(30-1)
    k=10**6
    q=F(7,10*k)
    upper=F(4,5)*8*q*T/(1-4*q)
    assert upper==F(448,100)*T/(k-F(28,10))
    power=F(1,20)+upper
    assert upper<F(6237,10**6) and power<F(5624,10**5)
    print('PASS S99 bound',T,k,'TV <=',upper,'power <=',power)


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Use assertions')
    main()
