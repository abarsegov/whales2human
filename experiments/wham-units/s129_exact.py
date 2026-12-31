"""S129. Adaptive integrals and a forward recurrence for cell words."""
from pathlib import Path
from math import exp,sqrt
from scipy.integrate import quad
from itertools import product
import json,sys,time

HOME=Path(__file__).resolve().parent
FILE=HOME/'s129-values.json'
D=1/4096
W=1/12
B=1/40
R=.8
EPS=1e-9


def bump(z):
    return exp(1-1/(1-z*z)) if abs(z)<1 else 0.


def integrate(f,a=0.,b=1.):
    return quad(f,a,b,epsabs=2e-14,epsrel=2e-13,limit=150)[0]


def cells(i):
    return (i/6-W,i/6+W)


def total(f):
    return sum(integrate(f,a,b) for a,b in [(0,D),(D,W),*[cells(i) for i in range(1,6)],(11/12,1.)])


def paths(g,h,gh):
    # Signs and near/far indicators condition the independent reference measure.
    letters=[(sign,sign*g,sign*h,gh) if near else (sign,sign,sign,1.)
             for sign,near in product((-1.,1.),(False,True))]
    n=0
    err=0.
    for size in range(1,7):
        for word in product(letters,repeat=size):
            a,b,sharp,last=1.,0.,1.,0.
            for sign,x,y,z in word:
                a,b=a-R*b*y,a*x-R*b*z
                sharp*=1-R*last*sign
                last=sign
            n+=1
            err=max(err,abs(a-sharp))
    return n,err


def compute():
    i=integrate(bump,-1,1)
    j=integrate(lambda z:bump(z)**2,-1,1)
    assert .7<i<=2 and .5<j<=2
    def ramp(t):
        return 2*integrate(bump,0,t/D)/i if t<D else 1.
    u=integrate(lambda t:1-ramp(t),0,D)
    v=integrate(lambda t:t*(1-ramp(t)),0,D)
    l=integrate(lambda t:(1-ramp(t))**2,0,D)
    c1=(2*u-6*v)/(W*i)
    c2=(6*v-u)/(W*i)
    sq=W*j*(c1*c1+c2*c2)
    a=sqrt((l+sq)/(6*W*j))
    assert 0<v<=D*u and 0<u<=D and 0<l<=D
    assert max(abs(c1),abs(c2))<=2*D/(.7*W)<.07
    assert 2*a<=2*sqrt((D+10*D**2/(.49*W))/(3*W))<.07
    floor=1-R*1.07**2
    assert floor>0
    def c(t):
        return c1*bump((t-1/6)/W)+c2*bump((t-2/6)/W)
    def d(t):
        return a*sum(k*bump((t-z/6)/W) for k,z in [(1,3),(-2,4),(1,5)])
    def profile(t,orientation):
        if t<0:
            return -profile(-t,orientation)
        if t>=1:
            return 1.
        return ramp(t)+c(t)+orientation*d(t)
    def g(t):
        return profile(t,1)
    def h(t):
        return profile(t,-1)
    sym=max(abs(f(t)+f(-t)) for f in (g,h) for t in (0,D/2,D,1/6,.5,2/3,1,2))
    mg,mh=total(g),total(h)
    gh=total(lambda t:g(t)*h(t))
    xg,xh=[B*B*total(lambda t:t*f(t))+(1-B*B)/2 for f in (g,h)]
    sg,sh=1-B+B*mg,1-B+B*mh
    eg2=1-B+B*total(lambda t:g(t)**2)
    lag1=-R*sg*sh
    delay=-3*R*xg*xh
    lag2=R**2*sg*sh*(1-B+B*gh)
    excess=R**2*sg**2*eg2-R**2
    gap=R/2*(1-integrate(g,0,D)/D)
    witness=R*abs(g(.5)*h(1.)-g(1.)*h(.5))
    count,err=paths(mg,mh,gh)
    constraints=[sym,i/2-integrate(bump),total(c)-u,total(lambda t:t*c(t))-v,
                 total(d),total(lambda t:t*d(t)),total(lambda t:c(t)**2)-sq,
                 total(lambda t:d(t)**2)-l-sq,mg-1,mh-1,gh-1,xg-.5,xh-.5,
                 lag1+R,lag2-R**2,delay+.75*R,witness-2*R*a,excess-R**2*(eg2-1)]
    worst=max(map(abs,constraints))
    assert count==5460 and max(err,worst)<=EPS and min(witness,excess,gap)>EPS
    return dict(I=i,J=j,U=u,V=v,L=l,c1=c1,c2=c2,A=a,g=mg,h=mh,gh=gh,xg=xg,xh=xh,
                sign_lag1=lag1,sign_lag2=lag2,delay_lag1=delay,density_floor=floor,
                reversible_excess=excess,switch_gap=gap,direction_gap=witness,words=count,
                max_word_error=err,max_identity_error=worst)


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Enable assertions')
    started=time.process_time()
    raw=(json.dumps(compute(),indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
    if '--check' in sys.argv:
        assert FILE.read_bytes()==raw
    else:
        with FILE.open('xb') as fp:
            fp.write(raw)
    print('PASS S129 adaptive integrals and recursion, CPU',round(time.process_time()-started,3))
