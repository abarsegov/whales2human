"""FL175. Test whether even the most favorable 10 Hz grid can help."""
from decimal import Decimal as D
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from capacity import GROUPS,exclusions,reconcile,rows,support


def best(duration):
    # Partition the grid phases in [0,100) by all places at which the count
    # can change. Include the exact change point and the intervening intervals.
    breaks = sorted({D(0),duration%100,D(100)})
    phases = breaks[:-1]+[(l+r)/2 for l,r in zip(breaks,breaks[1:])]
    n = max(sum(phi+100*i<duration for i in range(12)) for phi in phases)
    assert (n>=10)==(duration>900)
    assert (n>=11)==(duration>1000)
    return n


def native(b):
    f = b.start
    c = f+sum(b.gaps[:2])
    # Exact integer common denominator for start and end. Last eligible grid
    # index is floor((deadline-1)/tick) after scaling the time unit.
    scale = 10**max(0,-f.as_tuple().exponent,-c.as_tuple().exponent)
    l,r = int((f-500)*scale),int((c-500)*scale)
    first = -(-l//(100*scale))
    last = (r-1)//(100*scale)
    have = last-first+1
    opt,after,_,_ = support(f,c,500)
    assert opt==(have>=10) and after==(have>=11)
    more = max(0,first-(last-9))
    # Check minimality by counting the added ticks directly.
    def count(k):
        return sum((first-k+j)*100<c-500 for j in range(11))
    assert count(more)>=10 and (not more or count(more-1)<10)
    return more


def main(path):
    for n in (10,11):
        d = D(100*(n-1))
        assert best(d)==n-1 and best(d+D('0.001'))==n
    data = rows(path)
    bad,collision = exclusions()
    kept = {}
    for left,right,off,n,k in GROUPS:
        pairs = reconcile(data[left],data[right],off)
        kept[left] = [(a,b) for a,b in pairs if not (left=='078c' and a.end>=16346000)
                      and not ({a.line,b.line}&(bad|collision)) and a.slow==b.slow]
    assert list(map(len,kept.values()))==[8,3,59]
    kept['pooled'] = sum(kept.values(),[])
    print('group set n possible on some phase (including first tick / after first) B A B+4')
    for name,pairs in kept.items():
        slow = [(a,b) for a,b in pairs if b.slow]
        for label,items in [('all',pairs),('slow',slow)]:
            counts = []
            for i,extra in [(1,0),(0,0),(1,4)]:
                ticks = [best(sum(pair[i].gaps[:2])+extra) for pair in items]
                counts.extend([sum(k>=10 for k in ticks),sum(k>=11 for k in ticks)])
            print(name,label,len(items),*counts)
        maximum = max(sum(b.gaps[:2]) for a,b in slow)
        more = [native(b) for a,b in slow]
        print('slow max duration ms, extra ms must exceed, earlier ticks min max',
              f'{maximum:.5f}',f'{900-maximum:.5f}',min(more),max(more))
        assert all(abs(sum(a.gaps[:2])-sum(b.gaps[:2]))<=4 for a,b in pairs)
    print('boundary tests, phase intervals and native indices agree')


if __name__=='__main__':
    main(Path(sys.argv[1]))
