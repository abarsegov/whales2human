"""FL229. Partial recovery at the original fit, with hierarchical reweighting."""

from collections import defaultdict
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tracks import rebuild, weights
from step import clip


def hierarchy(rows):
    groups = defaultdict(lambda: defaultdict(list))
    for i, r in enumerate(rows):
        groups[r["block"]][r["key"]].append(i)
    return [list(g.values()) for g in groups.values()]


def reward(r, step):
    p, q = clip(F(r["p"][0])), F(r["recent"])
    y = F(r["y"]) if r["y"] is not None else F(q >= 0)
    return (p-y)**2-(clip(p+step*q)-y)**2


def direct(rows, data, keep):
    active = [i for i, r in enumerate(rows) if r["y"] is not None or i in keep]
    den = weights([rows[i] for i in active])
    return sum(data[k]/d for k, d in zip(active, den))


def combine(children):
    # An empty selected set in a child contributes neither value nor weight.
    states = {(0, 0): (F(0), ())}
    for child in children:
        more = {}
        for (used, size), (value, witness) in states.items():
            for k, (v, add) in child.items():
                key = used+k, size+int(v is not None)
                candidate = value+(v or 0), witness+add
                if key not in more or more[key] < candidate:
                    more[key] = candidate
        states = more
    result = {}
    for (used, count), (score, witness) in states.items():
        value = (score/count if count else None, witness)
        if used not in result or result[used] < value:
            result[used] = value
    return result


def by_count(rows, data, groups):
    def recording(indices):
        fixed = [i for i in indices if rows[i]["y"] is not None]
        optional = sorted(set(indices)-set(fixed), key=data.__getitem__, reverse=True)
        out = {}
        for k in range(len(optional)+1):
            picked = fixed+optional[:k]
            v = sum(data[i] for i in picked)/len(picked) if picked else None
            out[k] = v, tuple(optional[:k])
        return out

    results = combine([combine([recording(g) for g in group]) for group in groups])
    for k, (score, cert) in results.items():
        assert len(set(cert)) == k and direct(rows, data, set(cert)) == score
    return {k: value for k, (value, _) in results.items()}


def unconstrained(rows, data, groups):
    # With no count constraint optimize a child whenever it is included.
    def merge(items):
        required, optional = [], []
        for must, value in items:
            (required if must else optional).append(value)
        if not required:
            return False, max(optional)
        n, total = len(required), sum(required)
        for value in sorted(optional, reverse=True):
            if value*n <= total:
                break
            total += value
            n += 1
        return True, total/n

    return merge(merge(merge((rows[i]["y"] is not None, data[i]) for i in file)
                       for file in group) for group in groups)[1]


def check():
    rows = [dict(block=k//4, key=k//2, y=1 if k in (0, 3) else None) for k in range(12)]
    data = [F((i*19) % 11-5, 20) for i in range(len(rows))]
    opt = [i for i, r in enumerate(rows) if r["y"] is None]
    bm = {}
    for mask in product((0, 1), repeat=len(opt)):
        picked = {i for i, yes in zip(opt, mask) if yes}
        bm[len(picked)] = max(bm.get(len(picked), -1), direct(rows, data, picked))
    assert by_count(rows, data, hierarchy(rows)) == bm
    assert unconstrained(rows, data, hierarchy(rows)) == max(bm.values())


def report(rows, end):
    groups = hierarchy(rows)
    table = by_count(rows, [reward(r, F(1, 5)) for r in rows], groups)
    assert sorted(table) == list(range(len(rows)-54+1))
    assert abs(float(table[0])+0.083517733) < 1e-9
    assert abs(float(table[len(table)-1])-end) < 1e-9
    print("issues", len(rows), "numbers restored 0 through", len(table)-1)
    print("best gains by count", *(f"{float(table[i]):+.7f}" for i in range(len(table))))
    print("best and first maximizer", f"{float(max(table.values())):+.9f}",
          min(k for k, v in table.items() if v == max(table.values())))
    print("first >0 and >=0.01", min((k for k, v in table.items() if v > 0), default=None),
          min((k for k, v in table.items() if v >= F(1, 100)), default=None))
    mesh = [unconstrained(rows, [reward(r, F(i, 1000)) for r in rows], groups)
            for i in range(201)]
    assert mesh[-1] == max(table.values()) and not mesh[0]
    bound = max(mesh)+F(19, 20000)
    print("grid max, step, continuous upper, target blocked",
          f"{float(max(mesh)):+.9f}", mesh.index(max(mesh))/1000,
          f"{float(bound):+.9f}", bound < F(1, 100))


if __name__ == "__main__":
    check()
    roster = rebuild(False)
    report(roster, -0.008451402)
    report([r for r in roster if r["reason"] != "speed"], -0.028718225)
    print("toy subsets, witnesses, empty/full cases and nested optimum checked")
