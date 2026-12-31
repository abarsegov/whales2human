"""FL138. Recompute the 40 dB direct domains and bound direct clock curvature."""
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations,product
from pathlib import Path
from statistics import median
import sys
import wave

import numpy as np

DIGEST = "4ab76d95ed34cda0e8df8fbd0372f2bbc25162c1c1c457a709f4f7b4fff99026"
HZ = 120000
C,V = 1450,6
A = F(C-V,C+V)
B = 1/A
DELAYED = (3,6,9,11,12,13)
SPLIT = (0,1,0,0,1,1)
# Numerical references only, #5315 d3413628bc1d03c718ead0c4e5eca13bb472dcb7.
# experiments/missing-direct/marks.tsv and the 12-frame rows of clocks.tsv.
REFERENCE = """1 1749 835010178 -20.40683491 0.8712963682
2 60004 418742617 -20.41059491 0.9027501157
3 73338 116565209 0.6753244234 0.9973502057
4 81645 436824566 -20.728319 0.8724789944
5 97620 270438271 -20.41091128 0.8686523582
6 105458 160804005 0.4614902058 0.9974393217
7 111228 29199404 -21.07358095 0.8874657957
8 127534 79046481 -20.51530426 0.8821624273
9 145351 155759104 0.5075741081 0.9976609226
10 147754 75755992 -20.7907564 0.8606905948
11 165074 151058302 0.5489607753 0.9973154669
12 181263 147492214 0.6368652814 0.9966378715
13 198208 139508381 0.8289264421 0.9963337897"""
EXAMPLE = """12 3 1 -23808311/182 34007 73326 33935
12 6 2 -16737043/182 73183 105470 73255
12 9 1 -3822493095/65702 13976440599/130321 145363 107317
12 11 1 -2515883791/65702 127103 165086 127175
12 12 2 -1103873919/65702 148417 23621353078/130321 148345
12 13 2 0 21549599695/130321 198196 165429"""


def measurement(path):
    assert sha256(path.read_bytes()).hexdigest()==DIGEST
    with wave.open(str(path),'rb') as f:
        assert (f.getnchannels(),f.getframerate(),f.getsampwidth(),f.getnframes())==(2,HZ,2,207752)
        z = np.frombuffer(f.readframes(f.getnframes()),dtype='<i2').reshape(-1,2).astype('int64')
    diff = np.sum(np.diff(z,axis=0)**2,axis=1)
    e = np.zeros(len(z),dtype=np.int64)
    e[31:-30] = np.convolve(diff,np.ones(61,dtype=np.int64),'valid')
    top = int(e.max())
    mid = int(2*np.median(e[31:-30]))
    candidate = np.flatnonzero((e>np.roll(e,1))&(e>=np.roll(e,-1)))
    chosen = []
    for j in sorted(candidate,key=lambda t:-e[t]):
        j = int(j)
        value = int(e[j])
        if value**10*10**22<top**10 or (2*value)**10<mid**10*10**18:
            break
        if all(abs(i-j)>2400 for i in chosen):
            chosen.append(j)
    t = dict(enumerate(sorted(chosen),1))
    assert len(t)==13
    lag = {}
    for line in REFERENCE.splitlines():
        i,frame,power,offset,cc = line.split()
        i = int(i)
        j = t[i]
        assert j==int(frame) and e[j]==int(power)
        strip = z[j-64:j+65,:]
        assert strip.min()>-32768 and strip.max()<32767
        v = [float(np.corrcoef(strip[6:-6,0],strip[k:k+117,1])[0,1]) for k in range(13)]
        k = int(np.argmax(v))
        assert 0<k<12 and v[k]>=.7 and v.count(v[k])==1
        r = (v[k+1]-v[k-1])/(2*(2*v[k]-v[k-1]-v[k+1]))
        lag[i] = (k-6+r)*1e6/HZ
        assert abs(lag[i]-float(offset))<1e-6 and abs(v[k]-float(cc))<1e-8
    assert tuple(i for i in t if lag[i]>0)==DELAYED
    assert all(lag[i]-lag[2]>20 for i in DELAYED)
    for positive in [True,False]:
        u = [x for x in lag.values() if (x>0)==positive]
        assert max(u)-min(u)<20
    print('S07 1387, 13 marks, all frames, energies, stereo lags and correlations match')
    return t,e


def support(t,e,i,m):
    lo,hi = t[i]-54000-m,t[i]-1200+m
    pad = 60+m
    k = np.arange(lo-pad,hi+pad+1)
    ok = (k<31)|(k>=len(e)-30)
    ok[~ok] = e[k[~ok]]*10000>=e[t[i]]
    centers = k[ok]
    if not len(centers):
        return []
    # Groups of centers with touching or overlapping closed intervals.
    cuts = np.flatnonzero(np.diff(centers)>2*pad)+1
    return [(max(lo,int(g[0])-pad),min(hi,int(g[-1])+pad)) for g in np.split(centers,cuts)]


def example(t,e):
    rows = {}
    m = 12
    for line in EXAMPLE.splitlines():
        _,i,path,emit,direct,late,center = line.split()
        i,j = int(i),int(center)
        x,y,u = map(F,(emit,direct,late))
        assert x<=y and 1200<=u-y<=54000 and abs(u-t[i])<=m
        assert abs(j-y)<=60+m and 31<=j<len(e)-30 and 10000*int(e[j])>=int(e[t[i]])
        assert any(l<=y<=r for l,r in support(t,e,i,m))
        rows[i] = (x,y,u,path)
    assert tuple(rows)==DELAYED
    assert tuple(int(r[-1])-1 for r in rows.values())==SPLIT
    for r,s in combinations(rows.values(),2):
        a,b = sorted([r,s])
        dt = b[0]-a[0]
        assert A*dt<=b[1]-a[1]<=B*dt
        if r[-1]==s[-1]:
            assert A*dt<=b[2]-a[2]<=B*dt
    print('12-frame scalar timing witness passes all direct and same-branch pairs')
    return rows


def reduce_domains(t,e,m):
    if support(t,e,2,m):
        return None,'mark 2 has a possible earlier time'
    domains = {i:support(t,e,i,m) for i in DELAYED}
    if not all(domains.values()):
        return None,'empty direct component'
    edges = {}
    for i,j in combinations(DELAYED,2):
        dt = t[j]-t[i]
        assert dt>2*m
        low,high = A*A*(dt-2*m),B*B*(dt+2*m)
        ok = [(x,y) for x in domains[i] for y in domains[j]
              if y[1]-x[0]>=low and y[0]-x[1]<=high]
        edges[i,j] = ok
    surviving = {}
    for tail in product((0,1),repeat=len(DELAYED)-1):
        assignment = (0,)+tail
        label = dict(zip(DELAYED,assignment))
        d = {i:set(v) for i,v in domains.items()}
        while all(d.values()):
            before = sum(map(len,d.values()))
            for (i,j),pairs in edges.items():
                if label[i]==label[j]:
                    ok = [(x,y) for x,y in pairs if x in d[i] and y in d[j]]
                    d[i].intersection_update(x for x,_ in ok)
                    d[j].intersection_update(y for _,y in ok)
            if sum(map(len,d.values()))==before:
                surviving[assignment] = d
                break
    if set(surviving)!={SPLIT}:
        return None,'surviving partitions '+str(len(surviving))
    d = surviving[SPLIT]
    if not all(len(d[i])==1 for i in (3,6,11,12)):
        return None,'nonunique boxes '+str([len(d[i]) for i in (3,6,11,12)])
    return [next(iter(d[i])) for i in (3,6,11,12)],'ok'


def test_secants():
    # Constant relative speed, then a stationary source moving past the
    # receiver in relative coordinates. Clock for the latter includes zero range.
    for f in (lambda y:A*y-1,lambda y:y-F(5,1450)*abs(y-2),
              lambda y:y-F(4,1450)):
        x = [F(i,4) for i in range(18)]
        for a,b,c,d in combinations(x,4):
            left,right = b-a,d-c
            if left<right:
                continue
            assert A*left<=f(b)-f(a)<=B*left
            assert f(d)-f(c)-(f(b)-f(a))<=-A*(left-right)
    # e(y) = y - distance(y)/C with acceleration K directed toward a
    # stationary source. Positive range and speed below V on [0,3].
    f = lambda y:y-(100-y*y)/F(C)
    for a,b,c,d in combinations([F(i,4) for i in range(13)],4):
        w,z = b-a,d-c
        if w>=z:
            assert f(d)-f(c)-(f(b)-f(a))<=-A*(w-z)+z*(d-b)*2*(1+B**2)/(C-V)
    assert f(3)-f(2)>f(1)-f(0)


def bound(t,e,m,detail=False):
    boxes,msg = reduce_domains(t,e,m)
    if boxes is None:
        return False,msg
    a,b,c,d = boxes
    short = d[1]-c[0]
    long = b[0]-a[1]
    span = d[1]-b[0]
    if not (long>short>0 and b[1]<c[0] and c[1]<d[0]):
        return False,'ordered disjoint boxes not certified'
    returns = B*(t[11]-t[3]+2*m)-A*(t[12]-t[6]-2*m)
    scalar = returns+B*short-A*long
    joint = returns-A*(long-short)
    assert scalar-joint==short*(B-A)
    # Independently maximize the constant-speed direct bound over all
    # endpoint combinations and expand the alternate return expression.
    direct = max(A*((y4-y3)-(y2-y1)) for y1,y2,y3,y4 in product(*boxes))
    assert joint==direct+(t[11]+m-t[3]+m)/A+(t[6]+m-t[12]+m)/B
    if m==11:
        assert scalar==F(-72823,18772)
    if detail:
        print('m',m,'boxes 3 6 11 12',boxes,'lengths and span',long,short,span)
        print('cycle upper bounds frames scalar, affine',scalar,joint,
              '%.9f %.9f'%(float(scalar),float(joint)))
        if scalar>=0 and joint<0:
            k = -joint*HZ*(C-V)/(short*span*(1+B**2))
            assert k>0 and joint+short*min(B-A,k*(1+B**2)*span/((C-V)*HZ))==0
            print('necessary max endpoint acceleration m/s^2',k,'%.10f'%float(k))
    return joint<0,('negative affine cycle' if joint<0 else 'nonnegative affine cycle')


def main(path):
    test_secants()
    t,e = measurement(path)
    assert bound(t,e,11,True)[0]
    example(t,e)
    print('primary',bound(t,e,12,True))
    status = [bound(t,e,m) for m in range(11,241)]
    last = max(i for i,(result,_) in enumerate(status,11) if result)
    print('strongest certified integer slack',last,'of 240')
    for j in sorted({last,min(last+1,240)}):
        outcome = bound(t,e,j,True)
        assert outcome==status[j-11]
        print('boundary',j,outcome)
    print('other success beyond first loss',
          any(ok for i,(ok,_) in enumerate(status) if any(not x for x,_ in status[:i])))
    print('rational interval, motion fixtures and endpoint checks passed')


if __name__=='__main__':
    main(Path(sys.argv[1]))
