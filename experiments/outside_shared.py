"""WY-05 | python -IB outside_shared.py CHECKOUT S19A_CSV S06_DIR [...]"""
from collections import Counter,defaultdict
from decimal import Decimal as D
from itertools import combinations
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from outside_first import deep,firsts,keep,load,role,start


def windows(rows,tracks):
    both = []
    for tag,t in tracks.items():
        events = sorted([r for r in rows[tag] if keep(tag,r) and role(r) in ('own','outside')
                         and r['guy_coda_type']=='5R1'],key=start)
        for a,_ in deep(t.filled):
            who,lag = firsts(events,a)
            if who.endswith('-only'):
                continue
            assert who in ('own','outside')
            ids = tuple(id(next(r for r in events if a<=start(r)<a+300 and role(r)==u))
                        for u in ('own','outside'))
            all_ids = {id(r) for r in rows[tag] if a<=start(r)<a+300}
            both.append((tag,ids,all_ids,who,lag))
    assert len(both)==11
    return both


def links(rows,tracks,tol):
    # No role, type or window labels are used below.
    by_tag = {}
    for tag,seq in rows.items():
        by_tag[tag] = defaultdict(list)
        for r in seq:
            n = int(r['nClicks'])
            if 4<=n<=41:
                gaps = tuple(D(r[f'ICI{i}'] or 0) for i in range(1,n))
                if min(gaps)>0:
                    by_tag[tag][n].append((gaps,start(r),id(r)))
    pool = []
    unique = 0
    for x,y in combinations(sorted(rows),2):
        if tracks[x].day!=tracks[y].day:
            continue
        a,b = by_tag[x],by_tag[y]
        hits = [(i,j,u,v) for n in a for g,u,i in a[n] for h,v,j in b[n]
                if all(abs(k-l)<=tol for k,l in zip(g,h))]
        degrees = Counter(z for i,j,_,_ in hits for z in [i,j])
        matches = [m for m in hits if degrees[m[0]]==degrees[m[1]]==1]
        unique += len(matches)
        supported = set()
        for m,n in combinations(matches,2):
            dx,dy = m[2]-n[2],m[3]-n[3]
            if max(abs(dx),abs(dy))<=60 and abs(dx-dy)<=D('.1'):
                supported.update([m,n])
        pool.extend(supported)
    degrees = Counter(z for i,j,_,_ in pool for z in (i,j))
    kept = [(i,j) for i,j,u,v in pool if degrees[i]==degrees[j]==1]
    joined = dict(kept+[(j,i) for i,j in kept])
    assert len(joined)==2*len(kept)
    print('support tolerance',tol,'unique supported retained',unique,len(pool),len(kept))
    return joined


def audit(all_rows,pairs,match,ms):
    starts = {id(r):start(r) for seq in all_rows.values() for r in seq}
    offsets = Counter()
    covered = Counter()
    for idx,(tag,ids,window,who,lag) in enumerate(pairs):
        how_many = sum(i in match for i in ids)
        covered[how_many] += 1
        print('window',ms,idx+1,tag,who,lag,'linked endpoints',how_many)
    used = set()
    for (i,(t,a,x,w,l)),(j,(u,b,y,v,m)) in combinations(enumerate(pairs),2):
        if t==u:
            continue
        shared = [(k,match[k]) for k in x if match.get(k) in y]
        if not shared:
            continue
        extras = sum(k not in a and h not in b for k,h in shared)
        common = [(k,match[k]) for k in a if match.get(k) in b]
        offsets['overlap'] += 1
        offsets['one'] += int(len(common)==1)
        offsets['two'] += int(len(common)==2)
        verdict = 'partial' if common else 'no same firsts'
        if len(common)==2:
            swap = match[a[0]]==b[1]
            order = (starts[a[0]]<starts[a[1]])==(starts[match[a[0]]]<starts[match[a[1]]])
            shift = [starts[h]-starts[k] for k,h in common]
            close = abs(shift[0]-shift[1])<=D('.1')
            verdict = f'swap {swap} order {order} offset {close}'
            if order and close:
                assert i not in used and j not in used
                used.update([i,j])
                offsets['duplicates'] += 1
                offsets['strict'] += int(extras>0)
                offsets['swap'] += int(swap)
                offsets['quick'] += int((w=='outside' and l<=1) or (v=='outside' and m<=1))
        print('joint',ms,i+1,j+1,'shared links',len(shared),'first links',len(common),'extra',extras,verdict)
    print('summary',ms,'endpoints linked 0/1/2',*[covered[k] for k in range(3)],
          'any-window one two duplicate strict swap quick',*[offsets[k] for k in
           ('overlap','one','two','duplicates','strict','swap','quick')])
    print('decision',ms,'sequences after exact collapse',len(pairs)-offsets['duplicates'])


if __name__=='__main__':
    data,tracks = load(*map(Path,sys.argv[1:]))
    selected = windows(data,tracks)
    for ms in [2,1,3]:
        audit(data,selected,links(data,tracks,D(ms)/1000),ms)
