"""GC-05. Same command line input as GC-04."""
from bisect import bisect_right
from collections import Counter
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import gulf_fraction as fixed


def possible(stream,d):
    xs,deep = stream
    runs = []
    current = []
    shallow = []
    for x,g in zip(xs,deep):
        if not g:
            shallow.append(x)
            current = []
            continue
        if not current or x-current[-1]>5*U+2*d:
            current = []
            runs.append(current)
        current.append(x)
    bins = set()
    for run in runs:
        if len(run)<10:
            continue
        lo = (run[0]+26*U-d)//U
        hi = (run[-1]+3*U+d)//U
        for q in range(lo,hi+1):
            t = q*U
            i = bisect_right(run,t-30*U-d)
            j = bisect_right(run,t+U+d)
            if j-i<10 or run[i]>t-26*U+d or run[j-1]<t-3*U-d:
                continue
            # Any shallow time in (t-29+d,t-d] must stay in the true bin.
            if bisect_right(shallow,t-d)>bisect_right(shallow,t-29*U+d):
                continue
            bins.add(q)
    return {q for q in bins if q-30 in bins and q-60 in bins}


def ceiling(a,b):
    # For fixed residues, coefficient of index k counts pairs with
    # quotient difference k-limit. Base 65536 exceeds every coefficient.
    limit = max(b)//30
    def packed(values,reverse):
        words = [0]*30
        assert len(values)<65536 and min(values)>=0
        for x in values:
            q,r = divmod(x,30)
            words[r] += 1 << (16*(limit-q if reverse else q))
        return words
    best = 0
    right = packed(b,True)
    for x in packed(a,False):
        for y in right:
            number = x*y
            if number:
                # The input bound above precludes carries.
                raw = number.to_bytes(2*((number.bit_length()+15)//16),'little')
                if sys.byteorder=='little':
                    best = max(best,max(memoryview(raw).cast('H')))
                else:
                    best = max(best,max(int.from_bytes(raw[i:i+2],'little') for i in range(0,len(raw),2)))
    return best


if __name__=='__main__':
    streams,U = fixed.read(sys.argv[1])
    fixed.U = U
    previous = [set(fixed.histories(s)[0]) for s in streams]
    last = 11
    for tenths in (0,1,5,10,20,50):
        assert U%10==0
        a,b = [possible(s,U*tenths//10) for s in streams]
        assert previous[0]<=a and previous[1]<=b
        previous = [a,b]
        n = ceiling(a,b)
        assert n>=last
        last = n
        if tenths==10:
            direct = max(max(Counter(i-j for i in a if i%30==r for j in b).values())
                         for r in range(30))
            assert direct==n
            print('one second direct count',direct)
        bound = 2*(n//2)
        print('error',tenths/10,'cells',len(a),len(b),'joint ceiling',n,
              'match ceiling',bound,'excluded' if bound<30 else 'unresolved')
    print('checks projection inclusion and nesting passed')
