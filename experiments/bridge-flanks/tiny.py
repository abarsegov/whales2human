"""Small exhaustive checks without the block cost formula used for optimization."""
from fractions import Fraction as F
from itertools import pairwise, product
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from engine import T, S, MARCH, solve, encode, optimum


def exact(rows):
    h = F(0)
    for seq in rows:
        parts = []
        for i,(t,x) in enumerate(seq):
            if i == 0 or t-seq[i-1][0] > T:
                parts.append([])
            parts[-1].append(x)
        for p in parts:
            h += sum(x != y for x,y in pairwise(p)) - F(2*p.count(1)*p.count(0),len(p))
    return h


def pair(t,u):
    a = F(3*(u-t-T),4)
    return t+a,u-a


def tiny():
    count = 0
    for n in range(2,6):
        for bits in product(range(2),repeat=n):
            for steps in ([tuple([T]*(n-1))] if n==5 else
                          product([T,T*3//2,T*3],repeat=n-1)):
                ts = [0]
                for g in steps:
                    ts.append(ts[-1]+g)
                seq = list(zip(ts,bits))
                data = encode([(MARCH,seq)])
                for mode in ("fixed","negative","free"):
                    fixed = mode == "fixed"
                    checks = set(range(1,n)) if mode == "negative" else set()
                    choices = []
                    for i,((t,x),(u,y)) in enumerate(pairwise(seq)):
                        group = [()]
                        if u-t <= T or (not fixed and not checks and u-t <= 2*T):
                            group.extend([((F(t+u,2),v),) for v in range(2)])
                        if fixed and u-t <= T:
                            group.extend([( (t+1,v),(u-1,w) ) for v,w in product(range(2),repeat=2)])
                        if checks and T < u-t <= 2*T:
                            a,b = pair(t,u)
                            group.extend([((a,v),(b,w)) for v,w in {(x,x),(x,y),(y,y)}])
                        choices.append(group)
                    vals = {}
                    for insert in product(*choices):
                        d = sum(len(z)==2 for z in insert)
                        if d > 2:
                            continue
                        aug = sorted(seq + [p for z in insert for p in z])
                        k = len(aug)-len(seq)
                        h = exact([aug])
                        vals[d,k] = min(h,vals.get((d,k),F(50)))
                    dp = solve(data,checks,2,n+1,fixed)
                    for d,k in product(range(3),range(n+2)):
                        target = min(h for (i,j),h in vals.items() if i<=d and j<=k)
                        delta = F(optimum(dp,d,k)[0],S)-target
                        assert 0 <= delta < F(n,S)
                    count += 1
    print("Exhaustive small cases",count,"passed")
    for u in (T+1,T+T//2,2*T):
        a,b = pair(0,u)
        assert 0 < a < u-T <= T < b < u
        assert max(a,b-a,u-b) <= T
    print("Closed endpoints checked just above 10 s, at 15 s and at 20 s")


if __name__ == "__main__":
    tiny()
