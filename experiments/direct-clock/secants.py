"""FL139. Necessary overlapping secants and a scalar return construction."""
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from curvature import A,B,C,V,HZ,DELAYED,SPLIT,measurement,reduce_domains,support


def need(t,boxes,m):
    a,b,c,d = boxes
    if not (a[1]<b[0] and b[1]<c[0] and c[1]<d[0]):
        return None
    first = B*(t[11]-t[3]+2*m)/(c[0]-a[1])
    last = A*(t[12]-t[6]-2*m)/(d[1]-b[0])
    delta = F(b[1]+d[1]-a[0]-c[0],2*HZ)
    k = (last-first)*(C-V)/(delta*(1+B**2))
    return first,last,k


def center(t,e,i,y,m):
    first = max(t[i]-54000-60-2*m,int(y)-61-m)
    last = min(t[i]-1200+60+2*m,int(y)+61+m)
    return next(j for j in range(first,last+1)
                if abs(y-j)<=60+m and (j<31 or j>=len(e)-30 or
                                        10000*int(e[j])>=int(e[t[i]])))


def verify(t,e,m,q,values,loud=False):
    # Exact common emission clock. Shift only its origin.
    tests = []
    for i,branch in zip(DELAYED,SPLIT):
        y,u = values[i]
        j = center(t,e,i,y,m)
        x = (y-200000)*q
        assert x<=y and abs(u-t[i])<=m and 1200<=u-y<=54000
        assert abs(y-j)<=60+m
        assert 31<=j<len(e)-30 and 10000*int(e[j])>=int(e[t[i]])
        tests.append((x,y,u,branch))
        if loud:
            print('mark branch emission direct return energy_center',i,branch+1,x,y,u,j)
    for i in t:
        if i not in DELAYED:
            tests.append(((t[i]-200000)*q,F(t[i]),None,None))
    for x,y in combinations(sorted(tests),2):
        low,high = A*(y[0]-x[0]),B*(y[0]-x[0])
        assert low<=y[1]-x[1]<=high
        if x[3] is not None and x[3]==y[3]:
            assert low<=y[2]-x[2]<=high
    assert A<=q<=B


def segment(t,e,i,m,s,r):
    # t_late = s*y+r. Intersect energy, timing, and actual delay bounds.
    ranges = []
    for lo,hi in support(t,e,i,m):
        x,y = max(F(lo),(t[i]-m-r)/s),min(F(hi),(t[i]+m-r)/s)
        if s==1:
            if not 1200<=r<=54000:
                continue
        else:
            a,b = sorted([(u-r)/(s-1) for u in (1200,54000)])
            x,y = max(x,a),min(y,b)
        if x<=y:
            ranges.append((y-x,-x,(x+y)/2))
    if ranges:
        z = max(ranges)[2]
        return z,s*z+r
    return None


def construct(t,e,boxes,m,margin=F(0)):
    a,b,c,d = boxes
    values = {3:(a[1]-margin,t[3]-m+margin),6:(b[0]+margin,t[6]+m-margin),
              11:(c[0]+margin,t[11]+m-margin),12:(d[1]-margin,t[12]-m+margin)}
    s = []
    for i,j in [(3,11),(6,12)]:
        x,u = values[i]
        y,v = values[j]
        s.append((v-u)/(y-x))
    q0,q1 = max(A,A*s[0],A*s[1]),min(B,B*s[0],B*s[1])
    if q0>q1:
        return None,'empty common slope interval'
    q = (q0+q1)/2
    for i,j,k in [(3,9,0),(6,13,1)]:
        x,u = values[i]
        pair = segment(t,e,j,m,s[k],u-s[k]*x)
        if not pair:
            return None,'no intersection for '+str(j)
        values[j] = pair
    verify(t,e,m,q,values)
    return (q,values,s),'verified'


def main(path):
    t,e = measurement(path)
    pending,passed,best = None,None,0
    for m in [12,*range(56,241)]:
        boxes,why = reduce_domains(t,e,m)
        limits = need(t,boxes,m) if boxes else None
        if limits and limits[2]>0:
            best = m
            assert passed is None
            if m==12:
                print('m12 required K m/s^2',limits[2],'%.9f'%float(limits[2]))
            continue
        if pending is None:
            pending = m
            print('first open',m,limits,why)
        if limits and passed is None:
            w,msg = construct(t,e,boxes,m)
            if m==pending:
                print('first attempt',msg)
            if w:
                passed = m
                q,v,s = w
                print('clock inverse direct slope, forward return vs direct slopes',q,*s)
                verify(t,e,m,q,v,True)
    print('last excluded / first open / first construction',best,pending,passed)
    for m in (best,pending):
        if m is None:
            continue
        boxes,_ = reduce_domains(t,e,m)
        if boxes:
            u,v,k = need(t,boxes,m)
            print('boundary',m,'early max and late min inverse slopes',u,v,
                  'required excess %.10f'%float(v-u))


if __name__=='__main__':
    main(Path(sys.argv[1]))
