"""S60. Integer support test with an explicit strict witness."""
from math import sqrt


def support(length,positions,radius):
    L=int(length)
    q=list(map(int,positions))
    r=int(radius)
    assert q and L>0 and L%2==0 and all(0<x<L for x in q) and 0<=r<=96
    target=len(q)*(14*L)**2
    # A possible raw scale t must intersect every interval [a_i/15,b_i/13].
    # Work in units of 1/195 so both endpoints of the t interval are integral.
    distance=[abs(2*x-L)*50 for x in q]
    a=[max(0,x-r*100-50)*195 for x in distance]
    b=[(x+r*100+50)*195 for x in distance]
    start=max(a)//15
    end=min(b)//13
    if start>end:
        return 'no',None
    def limits(t):
        return [max(x,13*t) for x in a],[min(x,15*t) for x in b]
    low=limits(start)[0]
    high=limits(end)[1]
    def norm2(v):
        return sum(x*x for x in v)
    goal=target*195**2
    u,v=norm2(low),norm2(high)
    if u>goal or v<goal:
        return 'no',None
    if u==goal or v==goal or start==end:
        return 'edge',None
    # The midpoint of the intersection at an interior scale gives a strict
    # feasible point. A segment to either norm extremum crosses the target.
    left,right=limits((start+end)/2)
    center=[(x+y)/2 for x,y in zip(left,right)]
    if norm2(center)==goal:
        witness=center
    else:
        lo,hi=(center,high) if norm2(center)<goal else (low,center)
        diff=[y-x for x,y in zip(lo,hi)]
        dot=sum(x*z for x,z in zip(lo,diff))
        gap=goal-norm2(lo)
        w=gap/(dot+sqrt(dot**2+norm2(diff)*gap))
        assert 0<w<1
        witness=[x+w*z for x,z in zip(lo,diff)]
    assert all(x<y<z for x,y,z in zip(a,witness,b))
    factor=(.13/min(witness)+.15/max(witness))/2
    raw=[(-1 if 2*j<L else 1)*x*factor for j,x in zip(q,witness)]
    assert all(.13<abs(x)<.15 for x in raw)
    scale=.14/sqrt(norm2(raw)/len(raw))
    reconstructed=[round(L*(.5+x*scale)) for x in raw]
    assert max(abs(x-y) for x,y in zip(q,reconstructed))<=r
    return 'yes',raw


if __name__=='__main__':
    from itertools import product
    import sys
    from pathlib import Path
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    from s60_box import classify
    tests=0
    for L in (6976,7200,7664):
        for q in product([int(L*x/1000) for x in (330,350,360,370,390,500,630,640,650)],repeat=3):
            for r in (0,16,48,96):
                outcome,raw=support(L,q,r)
                assert outcome==classify(L,q,r)
                assert bool(raw)==(outcome=='yes')
                tests+=1
    print('PASS',tests,'manufactured support and witness tests')
