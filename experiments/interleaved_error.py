"""TO-03. python -I interleaved_error.py DIALOGUES_CSV RETAGGED_CSV."""
from itertools import permutations, product, combinations
from pathlib import Path
import sys
import numpy as np
from scipy.optimize import linprog

sys.path.insert(0,str(Path(__file__).resolve().parent))
import interleaved_design as q
import interleaved_band as band


def orders(values,delta):
    for ix in permutations(range(4)):
        if all(values[i]-values[j]<=2*delta for i,j in combinations(ix,2)):
            yield ix


def regimes(d,delta):
    if d-2*delta<=-40:
        yield -1
    if abs(d)<=40+2*delta:
        yield 0
    if d+2*delta>=40:
        yield 1


def minimize(rows,delta):
    # Four of each variable: x, y, f(x), g(y), absolute residual.
    basis = np.eye(20)
    X,Y,F,G,R = np.split(basis,5)
    x = np.array([z.x/q.U for z in rows])
    y = np.array([z.y/q.U for z in rows])
    bounds = [(v-delta,v+delta) for v in np.r_[x,y]]+[(0,0)]+[(None,None)]*7+[(0,None)]*4
    obj = R.sum(0)/4
    best = float('inf')
    pieces = 0
    # Tiny slack in pruning only, LP constraints use the full unexpanded box.
    tol = delta+1e-9
    for ox,oy in product(orders(x,tol),orders(y,tol)):
        shape = []
        for idx,coords,vals in [(ox,X,F),(oy,Y,G)]:
            for i,j in zip(idx,idx[1:]):
                delta_c = coords[j]-coords[i]
                delta_v = vals[j]-vals[i]
                shape.extend([(-delta_c,0),(-delta_v,0),(delta_v-delta_c/4,0)])
        for mode in product(*(regimes(d,tol) for d in x-y)):
            constraints = shape.copy()
            for i,sign in enumerate(mode):
                diff = X[i]-Y[i]
                resid = G[i]-F[i]
                if sign:
                    constraints.append((-sign*diff,-40))
                else:
                    constraints.extend([(diff,40),(-diff,40)])
                    resid = resid+diff/4
                constraints.extend([(resid-R[i],-10*sign),(-resid-R[i],10*sign)])
            A,b = zip(*constraints)
            sol = linprog(obj,A_ub=A,b_ub=b,bounds=bounds,method='highs')
            if sol.status==2:
                continue
            assert sol.success
            pieces += 1
            if sol.fun<best:
                best = sol.fun
                arg = sol.x[:8].copy()
    assert pieces
    assert max(abs(arg-np.r_[x,y]))<=delta+1e-6
    shifted = [z._replace(x=round(arg[i]*q.U),y=round(arg[4+i]*q.U)) for i,z in enumerate(rows)]
    recovered = q.score(shifted)/(16*q.U)
    nominal = q.score(rows)/(16*q.U)
    assert abs(recovered-best)<=1e-6 and nominal-delta/2-1e-6<=best<=nominal+1e-6
    return best, arg-np.r_[x,y], pieces


def main(dialogues,retagged):
    rows = [z for z in q.prefixes(dialogues,retagged) if z.tag in q.DAYS]
    assert len(rows)==59
    pairs = {}
    for t,total,count in [(1,43,2),(2,10,0)]:
        hits = [tuple(sorted(r)) for r in q.rows_of_days(rows) if q.score(r)>=t*16*q.U]
        assert len(hits)==total
        pairs[t] = [(a,b) for a,b in combinations(hits,2) if len({z.day for z in a+b})==8]
        assert len(pairs[t])==count
    sets = sorted({r for pair in pairs[1] for r in pair})
    minima = []
    for i,r in enumerate(sets):
        nominal = q.score(r)/(16*q.U)
        zero,_,_ = minimize(r,0)
        assert abs(zero-nominal)<=1e-6
        minimum,shift,pieces = minimize(r,2)
        minima.append(minimum)
        print(i,'rows',*(z.line for z in r),'span %.6f nominal %.9f min %.9f drop %.9f pieces' %
              (q.span(r)/q.U,nominal,minimum,nominal-minimum),pieces)
        print('  shifts x then y',' '.join('%.7f' % v for v in shift))
    for pair in pairs[1]:
        i,j = [sets.index(r) for r in pair]
        v = min(minima[i],minima[j])
        print('pair',i,j,'weaker min %.9f' % v,
              'unresolved' if abs(v-1)<=1e-6 else ('survives' if v>1 else 'can fall below 1'))
    low = 3961583*q.U//10000
    selected = [z for z in rows if low<=z.pace<=low+40*q.U]
    days = sorted({z.day for z in selected})
    assert len(selected)==12 and len(days)==5
    for d in [None]+days:
        kept = [z for z in selected if z.day!=d]
        a,b = band.interval(kept)
        v = band.numerical(kept)
        assert a/band.GRID-1e-6<=v<=b/band.GRID+1e-6
        if d is None:
            assert abs(v-2.58445625)<1e-6
        print('band omit',q.DAYS[d] if d is not None else 'none',
              'n',len(kept),'bracket [%.8f, %.8f]' % (a/band.GRID,b/band.GRID))
    print('overlap, nominal, bounds, shift replay and minimax checks passed')


if __name__=='__main__':
    main(*sys.argv[1:])
