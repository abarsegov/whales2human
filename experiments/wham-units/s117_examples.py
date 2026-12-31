"""S117 hand and exhaustive fixtures. No access to archived scores."""
from collections import Counter
from math import comb
from fractions import Fraction
from itertools import permutations,combinations
import numpy as np
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s117_score import votes,cuts,tails


def brute(a,group,slot,start,end):
    prior={}
    signs=[]
    for i in range(start,end):
        x=a[i],slot[i]
        old=prior.setdefault(group[i],[])
        v=sum(1 if x>y else -1 for y in old)
        signs.append(1 if v>0 else (-1 if v<0 else 0))
        old.append(x)
    return tuple(signs)


def exercise():
    n=9
    group=[1,0,1,0,0,1,0,1,0]
    slot=[0,0,1,1,2,2,3,3,4]
    values=[0,0,2,1,2,2,0,-1,1]
    part=cuts(n)
    pairs=[(n,n)]+[(j,n) for j in range(1,n)]+list(combinations(range(1,n),2))
    assert pairs==list(zip(*part))
    mat,tied=votes(np.array(values),np.array(group),np.array(slot),part)
    assert tied==sum(int(group[i]==group[j] and values[i]==values[j]) for i,j in combinations(range(n),2))
    for k,(l,r) in enumerate(pairs):
        result=()
        for first,last in [(0,l),(l,r),(r,n)]:
            result+=brute(values,group,slot,first,last)
        assert list(mat[k])==[result.count(1),result.count(-1)]
    table,masses,limit=tails(18)
    for m in range(19):
        for j in range(m//2+1):
            probability=Fraction(sum(comb(m,t) for t in range(m+1) if abs(m-2*t)>=m-2*j),2**m)
            assert Fraction(masses[table[m,j]],2**18)==probability
            assert (table[m,j]<=limit)==(probability<=Fraction(1,80))


def law():
    for n in range(2,8):
        for scores in [list(range(n)),[0]*n,[i%2 for i in range(n)]]:
            counts=Counter()
            for order in permutations(range(n)):
                z=brute([scores[i] for i in order],[0]*n,order,0,n)
                mask=tuple(i for i,v in enumerate(z) if v!=0)
                counts[mask,z.count(1)]+=1
            for mask in {k for k,j in counts}:
                for j in range(len(mask)+1):
                    assert counts[mask,j]==counts[mask,0]*comb(len(mask),j)>0


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    law()
    exercise()
    print('PASS S117 exhaustive conditional law, ties, abstentions, interval enumeration and integer tails')
