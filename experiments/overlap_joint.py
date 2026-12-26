"""OO-09 joint translation relaxation. Project admissible offsets by role pair."""
from collections import Counter
from itertools import product, permutations
from pathlib import Path
import sys
import numpy as np
from scipy.optimize import linprog

sys.path.insert(0,str(Path(__file__).resolve().parent))
import overlap_fixed as fixed
oo = fixed.oo


def constraints(seq, roles):
    n = len(roles)
    # D[i,j] bounds delta_i - delta_j. The box implies the 3 s cap.
    D = np.full((n,n), 3.)
    np.fill_diagonal(D,0.)
    for a,b in zip(seq,seq[1:]):
        i,j = roles[a[3]],roles[b[3]]
        D[i,j] = min(D[i,j],b[0]-a[0])
        if a[0] == b[0]:
            D[j,i] = 0.
    for k in range(n):
        D = np.minimum(D, D[:,k,None] + D[None,k,:])
    # Independent optimization uses every ordered onset pair and the box directly.
    code = np.eye(n)
    inequalities = {}
    for k,a in enumerate(seq):
        for b in seq[k+1:]:
            if a[3] == b[3]:
                continue
            i,j = roles[a[3]],roles[b[3]]
            gap = b[0]-a[0]
            inequalities[i,j] = min(inequalities.get((i,j),np.inf),gap)
            if gap == 0:
                inequalities[j,i] = 0.
    mat = [code[i]-code[j] for i,j in inequalities]
    rhs = list(inequalities.values())
    for i,j in permutations(range(n),2):
        result = linprog(code[j]-code[i], A_ub=mat, b_ub=rhs, bounds=(-1.5,1.5),
                         method='highs')
        assert result.success and abs(-result.fun - D[i,j]) < 1e-7
    return D


def run(data):
    tally = Counter()
    lo, hi = (np.zeros((2,2,2), int) for _ in range(2))
    for k in data:
        keys = sorted({q['voice'] for q in data[k]})
        rows = oo['reconstruct'](k,dict.fromkeys(keys,0.),True)
        if not rows:
            continue
        witness = {}
        check = fixed.audit_unit(k, data, True, witness)
        tally['single'] += check[0][4]
        seq = sorted((s,e,i,v) for s,e,v,i,_ in oo['ready'][k])
        pos = {q[2]: j for j,q in enumerate(seq)}
        roles = {v:i for i,v in enumerate(keys)}
        n = len(roles)
        tally['active'] += 1
        tally['opts'] += n*(n-1)
        tally['binary'] += int(n == 2)
        tally['binary rows'] += len(rows) * (n == 2)
        D = constraints(seq, roles)

        def values(idx, original):
            j = pos[idx]
            a,b = seq[j-1],seq[j]
            assert j and a[3] != b[3]
            i,h = roles[a[3]],roles[b[3]]
            signed_gap = b[0]-a[1]
            assert int(signed_gap < 0) == original
            # Both outcomes allowed at a boundary, to overestimate flexibility.
            if signed_gap-D[i,h] <= 1e-9 and signed_gap+D[h,i] >= -1e-9:
                return (0,1)
            return (original,)

        for q,(current, prior, x,y,touch,*_) in enumerate(rows):
            xs,ys = values(prior,x), values(current,y)
            mutable = np.array([len(xs)==2,len(ys)==2])
            assert not (witness['mutable'][q] & ~mutable).any()
            tally['n'] += 1
            tally['x'] += int(mutable[0])
            tally['y'] += int(mutable[1])
            tally['either'] += int(mutable.any())
            for a,b in product(xs,ys):
                hi[1-touch,a,b] += 1
            if not mutable.any():
                lo[1-touch,x,y] += 1
    return tally,lo,hi


if __name__ == '__main__':
    print('OO-09 joint order-only outer relaxation, closed boundaries')
    for label in ['dev','later','may']:
        row = run(oo['panel'][label])
        t = row[0]
        assert (t['n'],t['active'],t['single']) == dict(dev=(1020,69,119),later=(207,30,27),may=(147,13,25))[label]
        print(label,'active units, binary units, rows, binary rows, LP checks',
              *(t[k] for k in ['active','binary','n','binary rows','opts']))
        print('  one-role either, relaxed X, Y, either', *(t[k] for k in ['single','x','y','either']))
        fixed.envelope([row])
