"""FL140. Construct two fixed image translations, certify with exact inequalities."""
from fractions import Fraction as F
from math import hypot,sqrt
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from curvature import C,V,HZ,DELAYED,SPLIT,measurement,reduce_domains
from secants import construct,center

ZERO = (F(0),F(0))
SCALE = 10**8
ERR = F(1,100000)
M = 66


def lock(x):
    return F(round(float(x)*SCALE),SCALE)


def at(t):
    return V*t/HZ


def source(r,q):
    y0 = 90000
    e0 = y0-r*HZ/C
    k = float(C*(1-q)/(V*(1+q)))
    assert -1<k<1
    return lock(at(y0+e0)-r*k),lock(-r*sqrt(1-k*k))


def root(s,h,fixed,sign):
    # At equal times the x-component is 2V*t - S0_x + H_x.
    # sign=-1 for a known arrival, +1 for a known emission.
    t = float(fixed)
    x,y = 2*at(t)+float(h[0]-s[0]),float(h[1]-s[1])
    k = C*C-V*V
    duration = (sign*V*x+sqrt(V*V*x*x+k*(x*x+y*y)))/k
    return t+sign*duration*HZ


def margin(s,h,e,u):
    assert isinstance(e,F) and isinstance(u,F) and u>e
    length = C*(u-e)/HZ
    x = at(e+u)-s[0]+h[0]
    y = h[1]-s[1]
    return length*length-x*x-y*y


def bracket(value,radius=ERR):
    x = F(round(value*10**7),10**7)
    return x-radius,x+radius


def inverse(s,y):
    e = root(s,ZERO,y,-1)
    lo,hi = bracket(e)
    assert margin(s,ZERO,lo,y)>0>margin(s,ZERO,hi,y)
    return e,(lo,hi)


def offset(s,times,targets,i,j):
    p = float(targets[i][1])
    q = float(targets[j][1])
    a,b = times[i],times[j]
    ra,rb = C*(p-a)/HZ,C*(q-b)/HZ
    d = at(b+q-a-p)
    assert d>0
    # Differences of squared radii fix the longitudinal component.
    x = ((rb-ra)*(rb+ra)-d*d)/(2*d)
    if abs(x)>ra:
        return None
    y = -sqrt(ra*ra-x*x)
    return lock(x-at(p+a)+float(s[0])),lock(y+float(s[1]))


def slab(s,h,start,stop):
    # Projection onto H/|H|. The unnormalized slab width is |H|^2/2.
    projections = [h[0]*at(t) for t in (start,stop)]
    projections += [h[0]*(s[0]-at(t))+h[1]*s[1] for t in (start,stop)]
    norm = h[0]**2+h[1]**2
    clearance = norm/2-(max(projections)-min(projections))
    if clearance<=0:  # Sign on exact fractions before any display rounding.
        return None
    return sqrt(float(norm))/2,float(clearance)/sqrt(float(norm))


def certify(t,power,targets,s,emit,brackets,images):
    answers = []
    for i,k in zip(DELAYED,SPLIT):
        h = images[k]
        y = targets[i][0]
        j = center(t,power,i,y,M)
        assert 31<=j<len(power)-30 and 10000*int(power[j])>=int(power[t[i]])
        assert abs(y-j)<=60+M
        lo,hi = brackets[i]
        u = root(s,h,emit[i],1)
        left,right = bracket(u,2*ERR)  # Cover the full emission bracket.
        # For every emission in the bracket, the travel-time residual
        # increases in reception time and decreases in emission time.
        assert margin(s,h,lo,left)<0<margin(s,h,hi,right)
        if not (t[i]-M<=left<right<=t[i]+M):
            return None,'return window '+str(i)
        if not (1200<=left-y and right-y<=54000):
            return None,'delay '+str(i)
        answers.append((i,k,j,y,left,right))
    start = min(z[0] for z in brackets.values())
    stop = F(207752)
    checks = [slab(s,h,start,stop) for h in images]
    if any(pair is None for pair in checks):
        return None,'slab'
    return (answers,checks),'verified'


def trial(t,power,reference,q,r):
    s = source(r,q)
    emit,brackets = {},{}
    for i in t:
        y = reference[i][0] if i in reference else F(t[i])
        emit[i],brackets[i] = inverse(s,y)
    images = [offset(s,emit,reference,i,j) for i,j in [(3,11),(6,12)]]
    if None in images:
        return None,'circle'
    res,why = certify(t,power,reference,s,emit,brackets,images)
    if not res:
        return None,why
    return (s,images,res,brackets),why


def fixed_point(s,h,emission):
    r = emission
    for _ in range(20):
        dx = at(r)-(-at(emission)+float(s[0]))+float(h[0])
        r = emission+HZ*hypot(dx,float(h[1]-s[1]))/C
    return r


def main(path):
    t,power = measurement(path)
    boxes,msg = reduce_domains(t,power,M)
    assert boxes and msg=='ok'
    for eps in (F(1,8),F(1,32),F(1,128)):
        w,info = construct(t,power,boxes,M,eps)
        if not w:
            print('margin',eps,info)
            continue
        q,ref,_ = w
        for r in (10,30,100,300,1000,3000,10000,30000,100000):
            got,why = trial(t,power,ref,q,r)
            print('margin',eps,'reference m',r,why)
            if not got:
                continue
            s,images,(answers,checks),bounds = got
            print('S at frame zero',*s)
            for k,h in enumerate(images):
                print('image',k+1,*h,'slab width and spare m','%.6f %.6f'%checks[k])
            for i in t:
                y = ref[i][0] if i in ref else F(t[i])
                emit = root(s,ZERO,y,-1)
                assert abs(fixed_point(s,ZERO,emit)-float(y))<1e-6
                assert bounds[i][0]<emit<bounds[i][1]
            print('mark image center direct return_lo return_hi pick_offset')
            for i,k,j,y,left,right in answers:
                emit = root(s,ZERO,y,-1)
                independently = fixed_point(s,images[k],emit)
                assert left<independently<right
                print(i,k+1,j,y,left,right,'%+.7f'%(independently-t[i]))
            print('13 direct times and 6 return times verified at 66 frames')
            return
    print('no construction on frozen grid')


if __name__=='__main__':
    main(Path(sys.argv[1]))
