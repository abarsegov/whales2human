"""Scattered-dropout tests of the all-50 horizontal span, no named callers."""
from fractions import Fraction as Q
import importlib.util
from itertools import combinations
from pathlib import Path
import sys

import numpy as np

spec = importlib.util.spec_from_file_location("blind", Path(__file__).with_name("range_blind.py"))
blind = importlib.util.module_from_spec(spec)
spec.loader.exec_module(blind)
n, c = blind.n, blind.c
targets = (2000,1400,1000)


def witness(rows, pt, threshold):
    cost = sum(c.travel(row, pt) < 0 for row in rows)
    signed = [row if c.travel(row,pt)>0 else n.reverse(row) for row in rows]
    assert c.bracket(signed,[pt])[1] < 1000*threshold
    return n.verify(rows,pt,cost,1000*threshold)


def grid(data):
    t, delay, z, _, b = data
    origin = float((min(t)+max(t))/2)
    o, p = (a.ravel() for a in np.meshgrid(np.arange(-100,101)/100, np.arange(-50,51)/1e6))
    forbidden = np.zeros(len(o), dtype=np.uint64)
    for i in range(len(t)):
        passed = abs(delay[i]-o-p*(t[i]-origin)) > max(0,z[i]/1500-.02)
        forbidden[~passed] |= np.uint64(1<<i)
    full = forbidden == 0
    base = c.r.span(data, t==t, origin, (o[full],p[full]))[0]
    assert sum(full)==233 and round(base,3)==2037.741
    print(f"Grid baseline {sum(full)} clocks, {base:.6f} m")
    families = {}
    for k in (1,2):
        results = []
        for drop in combinations(range(len(t)), k):
            active = np.ones(len(t),dtype=bool)
            active[list(drop)] = False
            allowed = np.uint64(sum(1<<i for i in drop))
            ok = (forbidden & ~allowed)==0
            span,(a,d) = c.r.span(data,active,origin,(o[ok],p[ok]))
            pt = Q(round(a*100),100), Q(round(d*1e6))
            results.append((span,drop,active,pt))
        results.sort(key=lambda x:x[0])
        assert len(results)==(50 if k==1 else 1225)
        low, dropped, use, example = results[0]
        print(f"Grid omit {k}: {len(results)} cases, smallest {low:.6f} m")
        for threshold in targets:
            count = sum(x[0]<threshold for x in results)
            print(f"  below {threshold} m: {count}")
            if count:
                check = witness(c.inputs(data,use), example, threshold)
                assert abs(low-check)<1e-6
        if k==2:
            i,j = dropped
            print("  minimizing pair in one original block:", bool(b[i]==b[j]),
                  "can fit one hour:", abs(Q(float(t[i]))-Q(float(t[j]))) < 3600)
        families[k] = results
    return families


def run(src,path):
    c.checks()
    data, _ = blind.extract(src,path)
    families = grid(data)
    answer = {}
    uncertain = {}
    for k,results in families.items():
        best = results[0][0]
        for threshold in targets:
            if threshold not in answer and best < threshold:
                answer[threshold] = k
        tests = [q for q in targets if q not in answer]
        seen = 0
        polygons = 0
        for _,_,use,_ in results:
            if not tests:
                break
            rows = c.inputs(data,use)
            seen += 1
            present = False
            for _,signed,poly in n.feasible(rows):
                present = True
                polygons += 1
                for target in tests.copy():
                    status, pt = n.decide(signed,poly,target*1000)
                    if status == "covered":
                        break  # implies every smaller target for this sign polygon
                    if status == "witness":
                        actual = witness(rows,pt,target)
                        print(f"Continuous failure below {target} after {k} removals: {actual:.6f} m")
                        answer[target] = k
                        tests.remove(target)
                    elif status == "unresolved":
                        uncertain.setdefault(target,k)
                if not tests:
                    break
            assert present
        print(f"Continuous omit {k}: checked {seen} deletion sets, {polygons} sign polygons")
    for target in targets:
        if target in answer:
            upper = answer[target]
            print(f"Minimum deletions for <{target} m: {uncertain.get(target,upper)}..{upper}")
        elif target in uncertain:
            print(f"Unresolved for {target} m from {uncertain[target]} deletions")
        else:
            print(f"At least {target} m after every one and two stretch deletion")


if __name__ == "__main__":
    run(*sys.argv[1:])
