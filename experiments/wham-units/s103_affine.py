"""Post-run S103 theorem. Two exact rational computations, no model or study inputs."""
from fractions import Fraction as F
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parent
B=F(1,40)


def via_misses(n,b):
    # Given X_i=x inside the true window, integrate over the furthest other point.
    h=b*n/(n-2)
    assert 0<b<h<1
    c=(1-h)/(1+h)
    lo=(1-b)/2
    hi=(1+b)/2
    assert lo>=c*(1-lo)
    tails=(1+c)**(n-2)*((hi**n-lo**n)+((1-lo)**n-(1-hi)**n))/n
    return 1-tails/b


def via_range(n,b):
    # Given the sample range r, integrate the overlap trapezoid directly.
    h=b*n/(n-2)
    def overlap(r):
        L=1-r
        W=r*h
        # Integral inside the central band. Its height is min(L,b) on a plateau.
        height=min(L,b)
        base=abs(L-b)
        if W<=base:
            return W*height
        if W>=L+b:
            return L*b
        return W*height-(W-base)**2/4
    points=sorted(set([F(0),F(1),1-b,(1-b)/(1+h),(1+b)/(1+h)]))
    acc=F(0)
    for x,y in zip(points,points[1:]):
        # Recover each quadratic from its two endpoints and midpoint.
        dx=y-x
        a=2*(overlap(x)+overlap(y)-2*overlap((x+y)/2))/dx**2
        t=(overlap(y)-overlap(x))/dx-a*(x+y)
        u=overlap(x)-a*x*x-t*x
        r=x+dx/3
        assert a*r*r+t*r+u==overlap(r)
        for i,mul in enumerate((u,t,a)):
            k=n-2+i
            acc+=mul*(y**k-x**k)/k
    return (n-1)*(n-2)*acc/b


def main(check):
    values={}
    output='events,window_fraction,flag_fraction,best_min_precision_recall\n'
    for n in range(3,121):
        b=B
        h=b*n/(n-2)
        score=via_misses(n,b)
        assert score==via_range(n,b)
        assert score==1-((1+b)**n-(1-b)**n)/(2*b*n*(1+h)**(n-2))
        assert score>values.get(n-1,B) and score<1
        values[n]=score
        output+=f'{n},{float(h):.12f},{float(h*(n-2)/n):.12f},{float(score):.12f}\n'
    assert F(48170,100000)<values[30]<F(48171,100000)
    assert values[31]<F(1,2)<values[32]
    assert values[99]<F(4,5)<values[100]
    path=ROOT/'s103-affine.csv'
    if check:
        assert path.read_bytes()==output.encode()
    else:
        with path.open('xb') as f:
            f.write(output.encode())
    print('PASS S103 affine theorem, 118 exact integrals, 50% at 32, 80% at 100')


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Use assertions')
    main('--check' in sys.argv)
