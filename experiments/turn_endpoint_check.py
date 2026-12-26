"""IT-04. Direct enumeration. Only count a shared sample across different rows once."""
from itertools import combinations, product
from pathlib import Path
import sys

import numpy as np

from identity_turn_audit import pins,cohort,groups,extrema


def samples(a,b):
    return set(range(round(10*a),round(10*b)+1))


def enumerate_sets(rows,mode):
    def footprint(r):
        if mode == 'endpoints':
            return samples(r.end,r.end+2) | samples(r.end+28,r.end+30)
        return samples(r.end if mode == 'outcome' else r.start-30, r.end+30)

    used = [footprint(r) for r in rows]
    one,other = [[k for k,r in enumerate(rows) if r.identity == flag] for flag in (True,False)]
    for n in range(min(len(one),len(other)),0,-1):
        values = []
        for a,b in product(combinations(one,n),combinations(other,n)):
            if any(not used[i].isdisjoint(used[j]) for i,j in combinations(a+b,2)):
                continue
            values.append((sum(rows[i].turn for i in a)-sum(rows[i].turn for i in b))/n)
        if values:
            return n,len(values),min(values),max(values),sum(x>0 for x in values)
    return 0,1,None,None,0


def run(args):
    checked = 0
    for ep,tag,rows in groups(cohort(*args,'acc')):
        if tag=='pooled':
            priors = [[r.prior for r in rows if r.identity==flag and np.isfinite(r.prior)]
                      for flag in [True,False]]
            print('prior',ep,*map(len,priors),'difference',round(float(np.mean(priors[0])-np.mean(priors[1])),4))
            continue
        for sub in [rows,[r for r in rows if r.match]]:
            for mode in ('outcome','full'):
                selection = enumerate_sets(sub,mode)
                dp = extrema((round(10*(r.end if mode=='outcome' else r.start-30)),round(10*(r.end+30)),
                              r.identity,r.turn) for r in sub)
                assert selection[:2] == dp[:2]
                if dp[0]:
                    assert np.allclose(selection[2:4],dp[2:],rtol=0,atol=1e-9)
                checked += 1
        n,total,lo,hi,pos = enumerate_sets(rows,'endpoints')
        print('endpoint',ep,tag,'per class',n,'selections',total,'positive',pos,
              'range',f'{lo:+.4f} {hi:+.4f}' if n else 'unsupported')
    print('Full interval and outcome cases confirmed',checked)


if __name__ == '__main__':
    run(pins(list(map(Path,sys.argv[1:]))))
