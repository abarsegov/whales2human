"""TO-02. python -I interleaved_band.py DIALOGUES_CSV RETAGGED_CSV."""
import sys
from pathlib import Path
import numpy as np
from scipy.optimize import linprog

sys.path.insert(0,str(Path(__file__).resolve().parent))
import interleaved_design as q
U = q.U
GRID = 10**8
TICK = 4*U//GRID
assert GRID*TICK==4*U


def interval(rows):
    # Vertices are fitted function values, measured here in ticks of 1/(4 U) ms.
    nodes = {}
    fixed, data = [], []
    for coord in ('x','y'):
        values = sorted({getattr(z,coord) for z in rows})
        for a in values:
            nodes[coord,a] = len(nodes)
        for a,b in zip(values,values[1:]):
            u,v = nodes[coord,a],nodes[coord,b]
            fixed.extend([(u,v,b-a),(v,u,0)])
    for z in rows:
        u,v = nodes['x',z.x],nodes['y',z.y]
        data.extend([(v,u,q.c4(z)),(u,v,-q.c4(z))])

    def feasible(t):
        edges = fixed+[(u,v,d+t*TICK) for u,v,d in data]
        y = [0]*len(nodes)
        for _ in range(len(y)):
            changed = False
            for a,b,d in edges:
                if y[b]>y[a]+d:
                    y[b] = y[a]+d
                    changed = True
            if not changed:
                return True
        return False

    if feasible(0):
        return 0,0
    lo,hi = 0,10*GRID
    assert feasible(hi)
    while hi-lo>1:
        mid = (hi+lo)//2
        if feasible(mid):
            hi = mid
        else:
            lo = mid
    return lo,hi


def numerical(rows):
    n = len(rows)
    basis = np.eye(2*n+1)
    eps = basis[-1]
    constraints = []
    for i,r in enumerate(rows):
        a = basis[i]-basis[n+i]
        c = np.clip((r.x-r.y)/U/4,-10,10)
        constraints += [(a-eps,c),(-a-eps,-c)]
        for j in range(i):
            for k,key in ((0,'x'),(n,'y')):
                dx = (getattr(r,key)-getattr(rows[j],key))/U
                delta = basis[k+i]-basis[k+j]
                constraints.extend([(delta,max(0.,dx/4)),(-delta,max(0.,-dx/4))])
    A,b = zip(*constraints)
    sol = linprog(eps,A_ub=A,b_ub=b,bounds=[(0.,0.)]+[(None,None)]*(2*n-1)+[(0.,None)],method='highs')
    assert sol.success
    return sol.fun


def bands(rows,errors):
    for w in (10,20,40):
        found = []
        for low in sorted({z.pace for z in rows}):
            cover = [z for z in rows if low<=z.pace<=low+w*U]
            if len({z.day for z in cover})<4:
                continue
            a,b = interval(cover)
            test = numerical(cover)
            errors.append(max(a/GRID-test,test-b/GRID,0.))
            found.append((a,b,low,cover))
        if not found:
            print(w,'no support')
            continue
        a,b,low,cover = max(found,key=lambda v:v[1])
        print(w,'bands / exact',len(found),sum(v[1]==0 for v in found),
              'max bracket [%.8f, %.8f] at [%.6f, %.6f]' % (a/GRID,b/GRID,low/U,low/U+w))
        print('  n / dates',len(cover),len({z.day for z in cover}),'rows',*(z.line for z in cover))
        print('  delta 2 fixed membership range [%.8f, %.8f]' % (max(0.,a/GRID-1),b/GRID+1))


def leverage(rows):
    days = sorted({z.day for z in rows})
    tests = []
    for group in q.rows_of_days(rows):
        value = q.score(group)
        tests.append((frozenset(z.day for z in group),value,q.span(group)))
    assert len(tests)==91589
    for t,want in [(1,43),(2,10)]:
        hits = [d for d,s,_ in tests if s>=16*U*t]
        assert len(hits)==want
        pairs = sum(a.isdisjoint(b) for i,a in enumerate(hits) for b in hits[:i])
        print('threshold / count / disjoint pairs',t,len(hits),pairs,
              'shared tags',*[q.DAYS[d] for d in sorted(set.intersection(*map(set,hits)))])
    print('omit  best  count>=1 minspan  count>=2 minspan')
    for drop in days:
        left = [(s,w) for d,s,w in tests if drop not in d]
        cols = []
        for threshold in (1,2):
            spans = [w for s,w in left if s>=threshold*16*U]
            cols += [len(spans),'%.6f' % (min(spans)/U) if spans else '-']
        print(q.DAYS[drop],'%.9f' % (max(left)[0]/(16*U)),*cols)


def main(dialogues,retagged):
    all_rows = q.prefixes(dialogues,retagged)
    primary = [z for z in all_rows if z.tag in q.DAYS]
    assert (len(primary),len(all_rows))==(59,62)
    a,b = interval(primary)
    print('full primary bracket [%.8f, %.8f]' % (a/GRID,b/GRID))
    assert 3.861<=a/GRID<=b/GRID<=3.862
    test = numerical(primary)
    errors = [max(a/GRID-test,test-b/GRID,0.)]
    for name,rows in [('primary',primary),('either tag',all_rows)]:
        print(name)
        bands(rows,errors)
    print('independent LP checks / max outside bracket',len(errors),'%.3g' % max(errors))
    assert max(errors)<1e-6
    leverage(primary)


if __name__=='__main__':
    main(*sys.argv[1:])
