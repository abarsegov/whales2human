"""GC-06. Pass the same local clall.txt as GC-04."""
from ast import literal_eval
from collections import Counter
from pathlib import Path
import sys

here = Path(__file__).resolve().parent
sys.path.insert(0,str(here))
import gulf_error as err
import gulf_fraction as fixed


def envelope(stream,ppm):
    xs,_ = stream
    local = (100*ppm*U+999999)//1000000
    width = (xs[-1]-xs[0])*ppm
    radius = (width+2000000*U-1)//(2000000*U)
    cells = err.possible(stream,local)
    enlarged = {x+h for x in cells for h in range(-radius,radius+1)}
    return enlarged,radius


streams,U = fixed.read(sys.argv[1])
err.U = fixed.U = U
s = (here/'gc4.txt').read_text(encoding='utf-8-sig')
witness = literal_eval(s.split('witness in elapsed ticks ')[1].splitlines()[0])
assert len(witness)==11 and all(fixed.direct(streams[0],x) and fixed.direct(streams[1],y)
                                for x,y in witness)
previous = [{x//U for x in axis} for axis in zip(*witness)]
last = 11
for rate in (10,25,50,100,200):
    (a,r),(b,t) = [envelope(stream,rate) for stream in streams]
    assert previous[0]<=a and previous[1]<=b
    n = err.ceiling(a,b)
    assert n>=last
    if rate==50:
        direct = 0
        for phase in range(30):
            counts = Counter(i-j for i in a if i%30==phase for j in b)
            direct = max(direct,max(counts.values(),default=0))
        print('primary direct count',direct)
        assert n==direct
    bound = 2*(n//2)
    print('ppm',rate,'radii',r,t,'cells',len(a),len(b),'joint ceiling',n,
          'match ceiling',bound,'excluded' if bound<30 else 'unresolved')
    previous = a,b
    last = n
print('nesting and witness inclusion verified')
