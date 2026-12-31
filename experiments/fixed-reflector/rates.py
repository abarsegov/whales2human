"""Joint ratio of frame lengths over all launches in each selected recording."""
from fractions import Fraction as Q
from itertools import combinations, product
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import plane
import timing


def envelope(obs,eps):
    w = 2*eps
    intervals = []
    for i,j in combinations(range(len(obs)),2):
        x,y = (b-a for a,b in zip(obs[i],obs[j],strict=True))
        assert min(x,y)>w
        intervals.append((Q(y-w,x+w),Q(y+w,x-w),i,j,x,y))
    lo = max(intervals,key=lambda t:t[0])
    hi = min(intervals,key=lambda t:t[1])
    return lo,hi


def passes(env,mm,bounded=True):
    k = Q(1400000+mm,1400000-mm)
    l,u = env[0][0],env[1][1]
    return l<=u*k*k and (not bounded or (l<=k*Q(101,99) and k*u>=Q(99,101)))


def floorbound(env,bounded):
    left,right = 0,1399999
    assert passes(env,right,bounded)
    while left<right:
        mid = (left+right)//2
        if passes(env,mid,bounded):
            right = mid
        else:
            left = mid+1
    k = Q(1400000+left,1400000-left)
    l,u = env[0][0],env[1][1]
    equality = (l==u*k*k or (bounded and (l==k*Q(101,99) or k*u==Q(99,101))))
    exact = left if equality or left==0 else left-1
    return timing.fmt(Q(exact,1000))


def report(env,ids):
    for s,(_,_,i,j,x,y) in zip(("L","U"),env,strict=True):
        print("constraint",s,ids[i],ids[j],x,y)
    print("speed free-rate bounded-rate",floorbound(env,False),floorbound(env,True),
          "allow20",passes(env,20000,False),passes(env,20000,True))


def check(group,ms):
    group.sort(key=lambda r:timing.times(r,True)[0])
    ids = [r["id"] for r in group]
    opts = [timing.times(r,True) for r in group]
    eps = ms*16
    def arrivals(bits):
        return [(r[bits[2*i]],r[2+bits[2*i+1]]) for i,r in enumerate(opts)]
    nominal = [timing.times(r,False) for r in group]
    env = envelope(nominal,eps)
    lp = timing.feasible(nominal,eps,20)
    assert not lp or passes(env,20000)
    print("file",group[0]["file"],ms,"LP20 earlier",lp,*ids)
    report(env,ids)
    retained = []
    n = 0
    for bits in product((0,1),repeat=2*len(group)):
        n += 1
        if passes(envelope(arrivals(bits),eps),20000):
            retained.append(bits)
    assert n==4**len(group)
    print("survivors",len(retained),"of",n)
    for k,bits in enumerate(sorted(retained,key=lambda x:(sum(x),x)),1):
        obs = arrivals(bits)
        if timing.feasible(obs,eps,20):
            merged = sum(bits[2*i+int(name[0]=="B")] for i,name in enumerate(ids))
            print("first feasible",k,"bits","".join(map(str,bits)),
                  "merged later",merged,"separated later",sum(bits)-merged)
            report(envelope(obs,eps),ids)
            return
    print("no feasible choice")


def main(folder):
    assert __debug__
    events,_ = plane.inputs(folder)
    for file,count in (("230",5),("446",7)):
        group = [r for r in events if r["file"]==file]
        assert len(group)==count
        for ms in (4,8):
            check(group,ms)


if __name__=="__main__":
    main(*sys.argv[1:])
