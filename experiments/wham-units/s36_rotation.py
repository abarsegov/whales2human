"""S36 analytic example. No panel output, weights, recordings or training data."""
from pathlib import Path
import sys
from math import comb,prod,pi,sin
from fractions import Fraction
from itertools import product
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s34_check import tables,select


def identical_product_count(blocks,centered):
    # A single minus in each triple, never two neighboring minuses.
    # Columns are the three possible positions of the last minus.
    a,b,c=0,1,1
    for _ in range(1,blocks):
        a,b,c=a+b,a+b+c,a+b+c
    odd=a+b if centered else c
    # The only possible double-minus block is -+-. For even block count,
    # the non-touching double-minus blocks must alternate with +++.
    assert blocks%2==0
    even=0 if centered else 1
    return odd+even


def small():
    for n in (2,4,6):
        valid=[0,0]
        for neg in product((0,1),repeat=3*n):
            if neg[0] or sum(neg)!=n or any(a*b for a,b in zip(neg,neg[1:])):
                continue
            if len({sum(neg[i:i+3])%2 for i in range(0,len(neg),3)})==1:
                valid[1-neg[-1]]+=1
        assert valid==[identical_product_count(n,c) for c in (False,True)]


def main():
    if not __debug__:
        raise RuntimeError('Assertions required')
    small()
    n=22
    counter=tables(3*n)
    seen=set()
    for sector in range(6):
        phase=(sector+.5)*pi/3
        s=[1 if sin(phase+2*pi*j/3)>0 else -1 for j in range(3*n)]
        assert s==s[:3]*n and abs(sum(s[:3]))==1
        seen.add(tuple(s[:3]))
        assert len({prod(s[j:j+3]) for j in range(len(s)-2)})==1
        centered=s[0]==s[2]
        num=identical_product_count(n,centered)
        den=comb(2*n-1,n if centered else n-1)
        _,(_,k,a,q,_,_,p,call,paths,counts)=select(s,counter)
        assert int(counts.split()[2])==num and paths==den
        assert Fraction(num,den)<Fraction(1,180) and call
        print(''.join('+' if x>0 else '-' for x in s[:3]),num,den,'winner',k,a,q,'tail',p)
    assert len(seen)==6
    print('PASS all six sectors and short exact enumeration')


if __name__=='__main__':
    main()
