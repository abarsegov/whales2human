"""Separate squared-norm check. Floats choose a trial dual only."""
from fractions import Fraction as F
from math import isqrt, sqrt


S=10**14
def root(x, up=True):
    if x < 0: raise ValueError(x)
    n=isqrt(x.numerator*S*S//x.denominator)
    return F(n+(up and n*n*x.denominator < x.numerator*S*S),S)
T=F(5321,120000)+F(8,1000)
G=(1410*T+2*1400*F(5,100)/1385)/240
M=(10*T+F(1,2000))/240
t=F(1005,100)/ (1400-F(1005,100))
J=F(182,1000); d=F(20,1000)

def run(N):
    bounds=[F(27,100),F(30,100),F(305,1000),G]
    best=F(0); where=None
    for l,r in zip(bounds,bounds[1:]):
      for i in range(N):
        a,b=F(i,N),F(i+1,N); mid=(a+b)/2
        Umax=root(1-l*l*a/4)
        if a==1: L=F(2)
        else: L=min(F(2),l/2+root((1-l*l*a/4)/(1-a),False))
        E=(1+F(15,1385))*M/(L-M)
        sa=root(1-a); sb=root(1-b,False)
        for g in (l,r):
          for U in (F(0),Umax):
            z=float(mid); gf=float(g); uf=float(U); tf=float(t)
            h=F(round(max(0.,gf*z-2*tf*uf*sqrt(1-z)-.17*sqrt(z)*(gf*sqrt(1-z)+2*tf*uf))*10**9),10**9)
            A=g*g*b+4*t*t*U*U+h*h-2*h*g*a+4*h*t*U*sa
            B=(1-t)**2*(U*U+g*g*b/4)+h*h-2*h*(1-t)*(U*sb+g*a/2)
            v=F(50000,1400)*(root(A)+J*h+d*root(B)+E)
            if v>best: best=v; where=(l,r,i,g,U,h)
    ceil=-(-best*10**9//1)
    print('bins',N,'boxes',3*N,'upper us','%d.%09d'%divmod(ceil,10**9),
          'strict_below_target',best<F(7537639,1000000),'bin',where[2])
    assert best<F(7537639,1000000)

if __name__=='__main__':
    assert __debug__
    run(4096)
