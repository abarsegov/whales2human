"""IT-05. Same-tag paired pre/post turns, including bounds for missing prior."""
from itertools import combinations, product
from pathlib import Path
from statistics import mean
import sys

import numpy as np

from identity_turn_audit import pins,cohort,groups,contrast,extrema
from turn_endpoint_check import samples


def footprints(r):
    result = set()
    for t in [r.start-30,r.end]:
        result |= samples(t,t+2) | samples(t+28,t+30)
    return result


def delta(row):
    return row.turn-row.prior


def endpoint(rows):
    types = [[i for i,r in enumerate(rows) if r.identity==t] for t in (True,False)]
    masks = list(map(footprints,rows))
    for n in range(min(map(len,types)),0,-1):
        diff = []
        for a,b in product(*[combinations(group,n) for group in types]):
            if all(masks[i].isdisjoint(masks[j]) for i,j in combinations(a+b,2)):
                diff.append(mean(delta(rows[i]) for i in a)-mean(delta(rows[j]) for j in b))
        if diff:
            return n,len(diff),min(diff),max(diff)
    return 0,1,None,None


def bounds(rows):
    def fill(maximize):
        def gain(r):
            if np.isfinite(r.prior):
                return delta(r)
            return r.turn-(0. if maximize==r.identity else 180.)
        return mean(gain(r) for r in rows if r.identity)-mean(gain(r) for r in rows if not r.identity)
    return fill(False),fill(True)


if __name__ == '__main__':
    inputs = pins(list(map(Path,sys.argv[1:])))
    for ep,tag,rows in groups(cohort(*inputs,'acc')):
        if tag=='pooled' or len({r.identity for r in rows})<2:
            continue
        good = [r for r in rows if np.isfinite(r.prior)]
        counts,(post,prior) = contrast(good)
        print(ep,tag,'valid',*counts,'missing',len(rows)-len(good),
              f'after {post:+.4f} before {prior:+.4f} difference {post-prior:+.4f}',
              'all-row bounds',*(f'{x:+.4f}' for x in bounds(rows)))
        complete = extrema((round(10*(r.start-30)),round(10*(r.end+30)),r.identity,delta(r)) for r in good)
        for name,(n,ways,lo,hi) in [('endpoints',endpoint(good)),('full',complete)]:
            print(name,n,ways,f'{lo:+.4f} {hi:+.4f}' if n else 'unsupported')
