"""SPX-06/07. Enumerate all maximum sets on each date and refit each triple."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import runpy
import sys

import numpy as np


stage = sys.argv[1]
assert stage in ('verify','refit','all')
sys.argv[1] = 'bounds'
with redirect_stdout(StringIO()):
    prior = runpy.run_path(str(Path(__file__).with_name('shared_pressure.py')))
api = prior['api']
ids = prior['ids']
panels = prior['bydate'](prior['cases'])


def schedules(rows,mode):
    # Enumerate maximal compatible sets, retaining all and only the largest.
    (target,count,lo,hi),_,_ = prior['checked'](rows,mode)
    conflicts,_ = prior['graph'](rows,mode)
    full = (1<<len(rows))-1
    graph = [full^(v|(1<<i)) for i,v in enumerate(conflicts)]
    bits = prior['bits']

    def visit(chosen,free,excluded):
        if chosen.bit_count()==target:
            yield chosen
            return
        if not free or chosen.bit_count()+free.bit_count()<target:
            return
        pivot = max(bits(free|excluded),key=lambda i:(free&graph[i]).bit_count())
        for i in bits(free & ~graph[pivot]):
            bit = 1<<i
            yield from visit(chosen|bit,free&graph[i],excluded&graph[i])
            free ^= bit
            excluded |= bit

    answer = list(visit(0,full,0))
    assert count==len(answer)==len(set(answer))
    assert all(m.bit_count()==target and all(not conflicts[i]&m for i in bits(m)) for m in answer)
    index = np.array([list(bits(m)) for m in sorted(answer)])
    totals = np.array([r['gains'] for r in rows])[index].sum(axis=1)
    np.testing.assert_allclose([totals.min(axis=0),totals.max(axis=0)],[lo,hi],rtol=0,atol=1e-9)
    return index

def verify_triples(sets,obs,metrics):
    # Refit extrema, first, last and an evenly spaced grid directly.
    y = np.column_stack([metrics,metrics.mean(axis=1)])
    check = set(np.linspace(0,len(metrics)-1,25,dtype=int))
    check.update(np.argmin(y,axis=0))
    check.update(np.argmax(y,axis=0))
    sizes = tuple(len(s) for s in sets)
    for i in sorted(check):
        choice = np.unravel_index(i,sizes)
        selected = [a[s[j]] for a,s,j in zip(obs,sets,choice)]
        labels = np.repeat(prior['dates'],list(map(len,selected)))
        z,b,t = np.vstack(selected).T
        p = api['fit'](labels,z[:,None],b[:,None],t[:,None])[0][:,0]
        gains = abs(b-t)-abs(p-t)
        direct = [gains[labels==d].mean() for d in prior['dates']]
        np.testing.assert_allclose(metrics[i],direct,rtol=0,atol=1e-9)
    return len(check)


def calculate(sets,ident):
    # Within a date reduce each training set to two sufficient statistics.
    obs = [np.array([prior['raw'](r,ident) for r in panel]) for panel in panels]
    stats,fixed = [],[]
    for s,a,panel in zip(sets,obs,panels):
        z,b,y = a.T
        stats.append(np.column_stack([(z*(y-b))[s].mean(axis=1),(z*z)[s].mean(axis=1)]))
        fixed.append(np.array([r['gains'][ids.index(ident)] for r in panel])[s].mean(axis=1))
    shape = tuple(len(s) for s in sets)
    results = np.empty((int(np.prod(shape)),3))
    dense = np.empty_like(results)
    for start in range(0,len(results),4096):
        ix = np.arange(start,min(start+4096,len(results)))
        choices = np.unravel_index(ix,shape)
        for test in range(3):
            j,k = (test+1)%3,(test+2)%3
            cross,var = ((stats[j][choices[j]]+stats[k][choices[k]])*.5).T
            beta = np.divide(.8*cross,var,where=var>1e-12,out=np.zeros_like(cross))
            selected = choices[test]
            z,b,y = obs[test][sets[test][selected]].transpose(2,0,1)
            estimate = np.maximum(0,b+z*beta[:,None])
            results[ix,test] = (abs(b-y)-abs(estimate-y)).mean(axis=1)
            dense[ix,test] = fixed[test][selected]
    verified = verify_triples(sets,obs,results)
    print('ID',ident,'direct checks',verified)
    for label,arr in [('fixed',dense),('refit',results)]:
        metric = np.column_stack([arr,arr.mean(axis=1)])
        wins = np.sum(metric>1e-10,axis=0)
        print(label,'positive on all dates',np.all(arr>1e-10,axis=1).sum(),'of',len(arr),
              'positive separately',*wins)
        print('ranges mm',*['%+.5f..%+.5f'%(1000*lo,1000*hi) for lo,hi in
                              zip(metric.min(axis=0),metric.max(axis=0))])


def main():
    print('SPX-06 per-date set counts, sizes and number of triples')
    selected = {}
    for mode in ('main','6529','3735'):
        s = [schedules(panel,mode) for panel in panels]
        selected[mode] = s
        print(mode,*map(len,s),'sizes',*(a.shape[1] for a in s),'triples',np.prod(list(map(len,s))))
    if stage=='verify':
        return
    print('SPX-07 order 078 090 091 equal-date mean')
    for mode,s in selected.items():
        print('rule',mode)
        for ident in ids if mode=='main' else (int(mode),):
            calculate(s,ident)


main()
