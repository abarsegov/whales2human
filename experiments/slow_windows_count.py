"""SW-05. Independent recurrence on endpoints instead of collecting minute matchings."""
from collections import Counter
from functools import lru_cache
from itertools import product
import sys

from slow_windows_read import read


def enumerate_sets(edges):
    # Bit i represents availability of endpoint i. The least set bit is earliest.
    times = sorted({s for e in edges for s in e[:2]})
    position = {s:k for k,s in enumerate(times)}
    ind = sorted({r[0] for e in edges for r in e[2:] if r[0]})
    remove = [sum(1<<j for j,s in enumerate(times) if abs(s-t)<10) for t in times]
    links = [[] for t in times]
    for cue,ctrl,x,y in edges:
        i,j = sorted([position[cue],position[ctrl]])
        contribution = tuple(int(x[0]==rank)-int(y[0]==rank) for rank in ind)
        links[i].append((j,abs(cue-ctrl),contribution))
    assert sum(map(len,links))==len(set((e[0],e[1]) for e in edges))
    empty = (0,)*len(ind)

    @lru_cache(None)
    def visit(mask):
        if mask==0:
            return 0,1,0,Counter({empty:1})
        bit = mask & -mask
        i = bit.bit_length()-1
        best,total,shortest,hist = visit(mask^bit)
        for j,d,values in links[i]:
            if not (mask>>j)&1:
                continue
            n,n_all,length,h = visit(mask & ~(remove[i]|remove[j]))
            if n+1<best:
                continue
            if n+1>best:
                best,total,shortest,hist = n+1,0,float('inf'),Counter()
            total += n_all
            if d+length>shortest:
                continue
            if d+length<shortest:
                shortest,hist = d+length,Counter()
            extra = Counter()
            for key,ways in h.items():
                signed = tuple(a+b for a,b in zip(key,values))
                assert all(u*v==0 for u,v in zip(key,values))
                extra[signed] += ways
            hist = hist+extra
        return best,total,shortest,hist

    sys.setrecursionlimit(max(sys.getrecursionlimit(),4*len(times)+100))
    return ind,visit((1<<len(times))-1)


def main(path):
    data = read(path)
    parts = []
    for sender in ('b','a'):
        ranks,(n,ways,d,h) = enumerate_sets(data['nominal',sender])
        print(sender,'maximum pairs',n,'ways',ways,'minimum distance',d,'closest ways',sum(h.values()))
        parts.append((ranks,n,ways,d,h))
    u,v = parts
    assert u[0]==[17,23,26,54] and v[0]==[21]
    assert u[1]+v[1]==52 and u[3]+v[3]==662
    hist = {a+b:i*j for a,i in u[4].items() for b,j in v[4].items()}
    assert sum(hist.values())==27648
    print('all maximum ways',u[2]*v[2])
    print('closest ways',sum(hist.values()),'signed contributions, + cue, - control')
    print('a17 a23 a26 a54 b21 count')
    for key in sorted(hist):
        print(*key,hist[key])
    print('credit a23 a26 min max (hits)')
    for left,right in product((0,1),repeat=2):
        w = (1,left,right,1,1)
        scores = [sum(a*b for a,b in zip(w,p)) for p in hist]
        print(left,right,min(scores),max(scores))


if __name__=='__main__':
    main(sys.argv[1])
