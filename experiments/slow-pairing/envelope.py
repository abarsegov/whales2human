"""Optimize the convex weight and the pairing simultaneously, with no grid."""
from collections import Counter
from fractions import Fraction as F
from itertools import permutations
from pathlib import Path
import importlib.util
import sys

spec = importlib.util.spec_from_file_location("pairing",Path(__file__).with_name("pairing.py"))
p = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p)


def roots(rows,free):
    result = {F(0),F(1)}
    donors = [a for a,b,y in rows]
    for a,b,y in rows:
        for z in donors if free else [a]:
            if z!=b:
                w = F(y-b,z-b)
                if 0<=w<=1:
                    result.add(w)
    return result


def certify(x,z,value):
    # Dual witness for the absolute-distance assignment. A potential
    # with slope in [-1,1] gives a lower bound for every permutation.
    cx,cz = Counter(x),Counter(z)
    vertices = sorted(set(x+z))
    phi = {vertices[0]:0}
    excess = 0
    for a,b in zip(vertices,vertices[1:]):
        excess += cx[a]-cz[a]
        phi[b] = phi[a]+(b-a)*((excess<0)-(excess>0))
    assert all(phi[t]-phi[v]<=abs(t-v) for t in x for v in z)
    assert sum(phi[t] for t in x)-sum(phi[t] for t in z)==value


def benefits(rows,w,check=False):
    # Numerator in units of 1 / (scale * w.denominator).
    n,d = w.numerator,w.denominator
    x = [d*(y-b)+n*b for a,b,y in rows]
    z = [n*a for a,b,y in rows]
    base = d*sum(abs(y-b) for a,b,y in rows)
    actual = sum(abs(t-u) for t,u in zip(x,z))
    best = sum(abs(t-u) for t,u in zip(sorted(x),sorted(z)))
    assert best<=actual
    if check:
        certify(x,z,best)
    return F(base-actual,d),F(base-best,d)


def test():
    for rows in [[(2,0,1),(-1,0,2),(3,1,2),(0,4,-2)],
                 [(0,0,0),(2,2,-1),(2,-1,0)],
                 [(4,2,3),(-5,3,-2),(3,5,2),(-4,9,-2),(6,2,1)]]:
        brute = []
        for donors in permutations(a for a,b,y in rows):
            seq = [(z,b,y) for z,(a,b,y) in zip(donors,rows)]
            brute.append(max(benefits(seq,w)[0] for w in roots(seq,False)))
        assert max(brute)==max(benefits(rows,w,True)[1] for w in roots(rows,True))
    print("three exhaustive assignment fixtures passed")


def optimized(den,groups):
    pairs = {k:z for d in groups.values() for k,z in d.items()}
    assert len(pairs)==sum(map(len,groups.values()))
    sizes = {g:sum(map(len,d.values())) for g,d in groups.items()}
    ws = sorted(set.union(*(roots(z,True) for z in pairs.values())))
    real = set.union(*(roots(z,False) for z in pairs.values()))
    print("all and observed candidate weights",len(ws),len(real))
    gains = {k:[benefits(z,w) for w in ws] for k,z in pairs.items()}
    q = F(1,4)
    for k,v in pairs.items():
        actual,best = benefits(v,q,True)
        seq,prev,worst = p.direction(v)
        x = sorted(4*y-3*b for a,b,y in v)
        top = sorted((a for a,b,y in v),reverse=True)
        assert worst==4*sum(abs(y-b) for a,b,y in v)-sum(abs(l-r) for l,r in zip(x,top))
        assert 4*actual==seq[0] and 4*best==prev
    per = {}
    for g,keys in groups.items():
        per[g] = [[sum(gains[k][i][mode] for k in keys)/(den*sizes[g]) for i in range(len(ws))]
                  for mode in (0,1)]
    def check(keys,i):
        for k,z in keys.items():
            assert benefits(z,ws[i],True)==gains[k][i]
    best_dir = {}
    for k,z in pairs.items():
        best_dir[k] = []
        for mode in (0,1):
            index = max(range(len(ws)),key=lambda i:gains[k][i][mode])
            check({k:z},index)
            best_dir[k].append(gains[k][index][mode])
    for omit in [None,*groups]:
        ids = [g for g in groups if g!=omit]
        print("panel", "all" if omit is None else f"without {omit}")
        for mode,name in enumerate(("observed","permuted")):
            weighted = [sum(per[g][mode][i] for g in ids)/len(ids) for i in range(len(ws))]
            win = max(range(len(ws)),key=weighted.__getitem__)
            if mode==0:
                assert weighted[win]==max(v for w,v in zip(ws,weighted) if w in real)
            best_by_group = []
            best_by_direction = []
            for g in ids:
                check(groups[g],win)
                group_index = max(range(len(ws)),key=per[g][mode].__getitem__)
                check(groups[g],group_index)
                best_by_group.append(per[g][mode][group_index])
                best_by_direction.append(sum(best_dir[k][mode] for k in groups[g])/(den*sizes[g]))
            common = weighted[win]
            separate = sum(best_by_group)/len(ids)
            flexible = sum(best_by_direction)/len(ids)
            assert 0<=common<=separate<=flexible
            print(name,"weight common group direction",*(f"{float(v):.9f}" for v in
                  (ws[win],common,separate,flexible)),"goal",common>=1,separate>=1,flexible>=1)
            if omit is None:
                print("exact",ws[win],common)
    print("every reported optimum certified")


if __name__=="__main__":
    test()
    optimized(*p.fixed(p.load(sys.argv[1])))
