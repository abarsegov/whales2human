"""CY-06 | python -IB canyon_transfer.py PRIVATE_CACHE"""
from hashlib import sha256
from itertools import permutations
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from canyon_delay import FROZEN,RATE,analyze,band,read,samples

LAG = np.array([123,165])
SIGN = np.repeat([1,-1],4)


def scores(templates,signal,anchors,tolerance,shift=0):
    delta = np.arange(-tolerance,tolerance+1)
    centers = anchors[:,None,None]+LAG[None,:,None]+delta+shift
    offsets = np.arange(-samples(10),samples(10)+1)
    x = signal[centers[:,:,:,None]+offsets]
    dot = (x*templates[:,None,None,:]).sum(axis=-1)
    ss = (x*x).sum(axis=-1)*(templates*templates).sum(axis=-1)[:,None,None]
    return (abs(dot)/np.sqrt(ss)).max(axis=-1)


def margin(q):
    return (q[:,0]-q[:,1])*SIGN


def gate(m):
    a = m.reshape(2,4)
    return bool(min((a>0).sum(axis=1))>=3 and min(a.mean(axis=1))>=.05)


def compare(templates,y,ix,m):
    base = m.mean()
    displaced = [margin(scores(templates,y,ix,5,s)).mean() for s in range(-500,501,20) if s]
    # Four cyclic shifts give each source click at each receiver window.
    M = np.stack([margin(scores(np.roll(templates.reshape(2,4,-1),s,axis=1).reshape(8,-1),
                                y,ix,5)) for s in range(4)])
    np.testing.assert_allclose(M[0],m)
    def possibilities(start):
        return [sum(M[(j-k)%4,start+j] for j,k in enumerate(p))
                for p in permutations(range(4))]
    assignment = np.add.outer(possibilities(0),possibilities(4)).ravel()/8
    assert abs(assignment[0]-base)<1e-12
    other = assignment[1:]
    ties = sum(abs(other-base)<=1e-12)
    wins = sum(other<base-1e-12)
    print('check margin, shifted_max, shifted_beaten, reassigned_max, beaten, ties',
          f'{base:.5f}',f'{max(displaced):.5f}',sum(base>v for v in displaced),
          f'{max(other):.5f}',wins,ties)
    return bool(base>max(displaced) and wins>=.95*575)


def controls(y,templates,ix):
    offsets = np.arange(-samples(12),samples(12)+1)
    a = ix-ix[0]+RATE//2
    totals = []
    for direction in [1,-1]:
        shifts = np.repeat(LAG[::direction],4)
        n = 0
        for s in range(1,90,2):
            origin = s*RATE-RATE//2
            b = y[origin:origin+2*RATE,3].copy()
            for i,j in zip(ix,a+shifts):
                b[j+offsets] += y[i+offsets,0]
            n += gate(direction*margin(scores(templates,b,a,5)))
        totals.append(n)
    print('control forward reverse of 45',*totals)
    return min(totals)>=40


def run(root):
    a,strong,stable = analyze(root,False)
    assert sha256(a.tobytes()).hexdigest()==FROZEN and (strong[1:]&stable[1:]).all()
    x = read(root)
    tests = []
    for lo,hi in [(1800,4200),(1200,3600)]:
        y = band(x,lo,hi)
        for num,ix in enumerate(a[1:],2):
            templates = y[ix[:,None]+np.arange(-samples(10),samples(10)+1),0]
            print('pair',num,lo,hi)
            for tolerance in ([5,15] if lo==1800 else [5]):
                q = scores(templates,y[:,3],ix,tolerance)
                m = margin(q)
                for k,row in zip(LAG,q.T):
                    print('scores',k,*(f'{v:.4f}' for v in row))
                print('summary',tolerance,'count',*(m.reshape(2,4)>0).sum(1),
                      'mean',*(f'{v:+.5f}' for v in m.reshape(2,4).mean(1)),'direction',gate(m))
                if tolerance==5:
                    tests.append(gate(m))
                    if num==3:
                        tests.append(compare(templates,y[:,3],ix,m))
                    tests.append(controls(y,templates,ix))
    print('decision',all(tests),'each band pair2 directional controls, pair3 directional rivals controls',*tests)


if __name__=='__main__':
    run(Path(sys.argv[1]))
