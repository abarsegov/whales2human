"""FL159. Local conditional expectations and common-draw classification."""
from fractions import Fraction
from itertools import product
from math import lcm,prod
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from draw import N, PAIRS, replay


def counts(blocks,skip=()):
    out = [1]
    for b,(_,hits) in enumerate(blocks):
        if b in skip:
            continue
        assert set(hits)<={0,1}
        n1 = int(sum(hits))
        n0 = len(hits)-n1
        out = [u*n0+v*n1 for u,v in zip(out+[0],[0]+out)]
    assert sum(out)==prod(len(h) for i,(_,h) in enumerate(blocks) if i not in skip)
    return {i:v for i,v in enumerate(out) if v}


def conditional(blocks,rows):
    masses = counts(blocks)
    hist = {k:np.zeros(2) for k in masses}
    obs = np.zeros(2)
    uncond = np.zeros(2)
    ident = np.zeros(2)
    target = int(sum(h[0] for _,h in blocks))
    assert target in masses
    cache = {}
    for y,ids,values in rows:
        if ids not in cache:
            other = counts(blocks,ids)
            # A local configuration is counted once per offset tuple,
            # including multiple offsets that generate the same word.
            hit_rows = [blocks[i][1] for i in ids]
            local = list(product(*hit_rows))
            sums = [int(sum(x)) for x in local]
            fixed = [i for i,x in enumerate(local) if x==local[0]]
            weights = {}
            for k,t in masses.items():
                ways = [other.get(k-u,0) for u in sums]
                assert sum(ways)==t
                weights[k] = np.array([num/t for num in ways])
                assert abs(weights[k].sum()-1)<1e-12
            cache[ids] = fixed,weights
        fixed,weights = cache[ids]
        for k,w in weights.items():
            hist[k][y] += w@values
        obs[y] += values[0]
        uncond[y] += values.mean()
        ident[y] += values[fixed].mean()
    den = sum(masses.values())
    recovered = sum(hist[k]*(v/den) for k,v in masses.items())
    assert np.max(abs(uncond-recovered))<1e-11
    # The return-specific diagnostic holds each hit status individually.
    # As there is at most one return per run this does not couple runs.
    keep = prod(sum(int(x==h[0]) for x in h) for _,h in blocks)
    assert 0<keep<=masses[target]
    return np.array([obs,uncond,hist[target],ident])/len(rows),masses,hist,keep


def toy():
    blocks = [(None,np.array(v)) for v in [[1,0,0],[0,1],[0,0,0],[1,1,0]]]
    rows = [(0,(0,2),np.arange(9)**2),(1,(1,),np.array([.1,-.7])),
            (0,(1,2,3),np.linspace(-.6,.9,18)),(1,(0,3),np.arange(9)-.5)]
    result,masses,table,keep = conditional(blocks,rows)
    dim = [len(h) for _,h in blocks]
    brute = {k:[] for k in masses}
    same = []
    for picks in product(*(range(z) for z in dim)):
        flags = [h[i] for i,(_,h) in zip(picks,blocks)]
        loss = np.zeros(2)
        for y,ids,values in rows:
            j = np.ravel_multi_index([picks[b] for b in ids],[dim[b] for b in ids])
            loss[y] += values[j]
        brute[sum(flags)].append(loss)
        if flags==[h[0] for _,h in blocks]:
            same.append(loss)
    assert sum(map(len,brute.values()))==54
    assert {k:len(v) for k,v in brute.items()}==masses
    assert len(same)==keep
    assert np.max(abs(result[-1]*len(rows)-np.mean(same,axis=0)))<1e-12
    for k,vals in brute.items():
        assert np.max(abs(table[k]-np.mean(vals,axis=0)))<1e-12
    print('toy 54 complete schedules, all strata and return identities verified')


def fmt(v):
    return ' '.join('%.10f'%x for x in v)


def exact(masses,actual,n,scale):
    total = prod(sum(m.values()) for m in masses)
    grid = [[0,0],[0,0]]
    for combo in product(*(m.items() for m in masses)):
        h,wt = zip(*combo)
        j = int(sum(h)>=sum(actual))
        k = int(sum(int(s)*int(v) for s,v in zip(scale,h))>=scale@actual)
        oracle = sum(Fraction(int(a)-int(b),int(d)) for a,b,d in zip(h,actual,n))
        assert k==int(oracle>=0)
        grid[j][k] += prod(wt)
    assert sum(map(sum,grid))==total
    pool = Fraction(sum(grid[1]),total)
    pair = Fraction(sum(x[1] for x in grid),total)
    assert pool==Fraction(10413143553094193757351595399446528000000,
                         35629426958597064462686717214720000000000)
    assert abs(float(pair)-.11360544)<5e-9
    print('exact overall and pair-weighted hit fractions',fmt((float(pool),float(pair))))
    print('exact crossed pooled then pair 00,01,10,11',fmt([x/total for row in grid for x in row]))


def main(folder):
    toy()
    fits,n,actual,hits,above = replay(folder)
    results = [conditional(bs,rs) for bs,rs in fits]
    vals = np.stack([v[0] for v in results])
    avg = vals.mean(axis=0)
    assert abs(avg[1].sum()-.00192518)<5e-9
    print('pair hits observed unconditional same-count same-return, residual, fraction retained in same-count and same-return')
    for g,t,(v,m,h,keep) in zip(PAIRS,actual,results):
        print(g,t,fmt(v.sum(axis=1)),'%.10f'%(v[0]-v[2]).sum(),
              '%.9g %.9g'%(m[t]/sum(m.values()),keep/sum(m.values())))
    print('mean observed unconditional same-count same-return',fmt(avg.sum(axis=1)))
    print('observed minus control: total, y0, y1')
    for title,col in zip(('all','same-count','same-return'),avg[1:]):
        diff = avg[0]-col
        print(title,fmt([diff.sum(),*diff]))
    ratio = (avg[0]-avg[2]).sum()/(avg[0]-avg[1]).sum()
    wins = int(sum((vals[:,0]-vals[:,2]).sum(axis=1)>0))
    print('same-count fraction %.9f'%ratio,'pairs positive',wins,'pass',bool(ratio>=.5 and wins>=3))
    scale = np.array([lcm(*map(int,n))//int(x) for x in n],dtype=np.int64)
    assert sum(int(x)*int(y) for x,y in zip(scale,n))<2**63
    exact([v[1] for v in results],actual,n,scale)
    pooled = hits.sum(axis=0)>=38
    paired = scale@hits>=scale@actual
    code = 4*pooled.astype(int)+2*paired.astype(int)+above.astype(int)
    cells = np.bincount(code,minlength=8)
    print('draw order pooled, pair-weighted hits, full gain >= observed, 000 through 111',*cells)
    assert cells.sum()==N and cells[1::2].sum()==19587
    errors = []
    for lab,bit in [('pooled',pooled),('weighted',paired)]:
        a = int(sum(bit&~above))
        b = int(sum(~bit&above))
        print(lab,'above',int(sum(bit)),'count-only',a,'model-only',b,
              'disagreements',a+b,'%.8f'%((a+b)/N))
        errors.append(a+b)
    print('at least halved',errors[0]>=2*errors[1])
    print('stratum masses and integrated gains agree for every pair')


if __name__=='__main__':
    main(Path(sys.argv[1]))
