"""WY-16. Same arguments as WY-09. Import replays WY-15 with these arguments."""
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from outside_drift import D,Counter,lines,held,track,candidates,ids,data,start,ok
from outside_minute import role


def first(a,lo,hi,who):
    seq = sorted((start(data[i]),i) for i in ids[0] if lo<=start(data[i])-a<hi and role(data[i])==who)
    assert seq and (len(seq)==1 or seq[0][0]<seq[1][0])
    return seq[0][1]


def test(i):
    t = start(data[i])
    end = t+D(data[i]['Duration'])
    assert end>t
    margin = min(int(track.end)-end-m*end-b for m,b in lines)
    covered = margin>0 and all(t+m*t+b>=int(track.start) for m,b in lines)
    matches,residuals = [],[]
    shifted = 0
    for pool in pools:
        for m,b in lines:
            errors = {(x,y):z-m*start(data[x])-b for (x,y),z in pool.items()}
            shifted += sum(any(abs(v-d)<=D('.1') for d in (-5,-1,1,5))
                           for (x,y),v in errors.items() if x==i)
            pairs = [(x,y) for (x,y),v in errors.items() if abs(v)<=D('.1')]
            degrees = Counter(k for pair in pairs for k in pair)
            for x,y in pairs:
                if x==i and degrees[i]==degrees[y]==1:
                    matches.append(y)
                    residuals.append(abs(errors[x,y]))
    good = covered and not shifted and len(matches)==36 and len(set(matches))==1
    print('mark',role(data[i]),'covered',covered,'end margin',round(margin,3),'links of 36',len(matches),
          'counterparts',len(set(matches)),'shift hits',shifted,
          'max ms',round(max(residuals)*1000,3) if residuals else None,
          'confirmed receiver role',role(data[matches[0]]) if good else 'unresolved')
    return data[matches[0]] if good else None


assert ok and len(lines)==12
pools = [candidates(*ids,data,D(ms)/1000) for ms in (1,2,3)]
test(first(held[0],0,60,'outside'))
f = test(first(held[1],0,60,'outside'))
g = test(first(held[1],60,300,'own'))
print('decision reciprocal sequence',bool(f and g and start(f)<start(g) and role(f)=='own' and role(g)=='outside'))
