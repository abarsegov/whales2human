"""WY-07 | python -IB outside_offsets.py CHECKOUT S19A_CSV S06_DIR [...]"""
from decimal import Decimal as D
from pathlib import Path
from statistics import median
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from outside_shared import links,windows,load,start

T = D('.1')


def gaps(r):
    n = int(r['nClicks'])
    if 4<=n<=41:
        a = [D(r[f'ICI{i}'] or 0) for i in range(1,n)]
        if min(a)>0:
            return a


def candidates(a,b,data,tol):
    possible = {}
    for r in a:
        x = gaps(data[r])
        if not x:
            continue
        for s in b:
            y = gaps(data[s])
            if y and len(x)==len(y) and all(abs(g-h)<=tol for g,h in zip(x,y)):
                possible[r,s] = start(data[s])-start(data[r])
    return possible


def center(offsets):
    if len(offsets)<5:
        return None
    c = median(offsets)
    e = [abs(z-c) for z in offsets]
    if median(e)<=D('.05') and sum(v<=T for v in e)*5>=4*len(e):
        return c


def check(c,x,y,pool,data):
    if c is None:
        return 0,False,False
    hits = {(r,s) for (r,s),z in pool.items() if abs(z-c)<=T}
    valid = [(r,s) for r,s in hits if r in x and s in y
             and sum(a==r for a,b in hits)==1 and sum(b==s for a,b in hits)==1]
    if len(valid)!=2:
        return len(valid),False,False
    rx,ry = sorted(x,key=lambda k:start(data[k])),sorted(y,key=lambda k:start(data[k]))
    same = set(zip(rx,ry))==set(valid)
    swapped = same and (x[0],y[1]) in valid
    return len(valid),same,swapped


def test(rows,tracks):
    pairs = windows(rows,tracks)
    data = {id(r):r for seq in rows.values() for r in seq}
    held = {i for t,ids,all_ids,w,l in pairs for i in ids}
    training = {tag:[r for r in seq if id(r) not in held] for tag,seq in rows.items()}
    assert len(held)==22
    results = {(3,5):[],(4,6):[]}
    for ms in [2,1,3]:
        tol = D(ms)/1000
        matched = links(training,tracks,tol)
        assert held.isdisjoint(matched)
        for i,j in results:
            l,x,a,_,_ = pairs[i-1]
            r,y,b,_,_ = pairs[j-1]
            assert l=='sw091a' and r=='sw091b'
            z = sorted(start(data[matched[k]])-start(data[k]) for k in a if matched.get(k) in b)
            c = center(z)
            left,right = [[id(r) for r in rows[t]] for t in [l,r]]
            # The complete candidate search is needed only for edges incident on a first mark.
            possibilities = candidates(x,right,data,tol)
            possibilities.update(candidates(left,y,data,tol))
            n,same,swapped = check(c,x,y,possibilities,data)
            shifted = []
            if c is not None:
                for shift in [-5,-1,1,5]:
                    shifted.append(check(c+shift,x,y,possibilities,data)[0])
            print('summary',ms,i,j,'anchors',len(z),'supported',c is not None,
                  'first links ordered swapped',n,same,swapped,'shifted links',shifted)
            print('pairs timing-admissible own-own own-out out-own out-out before checking uniqueness',
                  *[int(c is not None and (k,h) in possibilities and abs(possibilities[k,h]-c)<=T)
                    for k in x for h in y])
            results[i,j].append(swapped and max(shifted,default=2)<2)
            if ms==2:
                deletions = [check(center(z[:k]+z[k+1:]),x,y,possibilities,data)[2] for k in range(len(z))]
                print('check reciprocal under leave-one-anchor',i,j,sum(deletions),'of',len(deletions))
                results[i,j].append(len(deletions)>0 and all(deletions))
    for pair,passed in results.items():
        print('decision',*pair,'reciprocal timing supported' if all(passed) else 'unresolved')


if __name__=='__main__':
    test(*load(*map(Path,sys.argv[1:])))
