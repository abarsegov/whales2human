"""Diagnostic accounting at sealed S10 placements. No new proposals."""
import os
for env in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ[env]='1'
from pathlib import Path
from itertools import combinations, permutations, product
from math import sqrt
from hashlib import sha256
import time
import json
import csv
import sys

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import numpy as np
from threadpoolctl import threadpool_limits
import s10_source as source
from s10_search import normalize,surface
from s10_test import verify,require,PICKS,CACHE
from s11_phase import trajectories,phase_metrics

PAIRS=list(combinations(range(4),2))
OUTPUT=ROOT/'s11-table.csv'
HASHES={'s10_search.py':'ac626c0b6cff47637ab83a683353a26a80ea66b202f84994bbd1422795d76ce6',
        's10_test.py':'0ed89e1c1f2087a8378797ba4462b5e616d5d4630ef35d5391ecd1e0dc365546',
        's10_source.py':'a2aad83834725999c7d1bf18c222d5ce58d66deb4d231233497fa572cd1969ef'}
SEAL='729feda4ba1a7144754ad28749bbec430b1351c5e63fac9af6673116764a0567'
MANIFEST='b368dbdb71ef3ef7a93c69d84768466365e5132a424ba6c1408bd741c2f03d57'


def close(a,b):
    np.testing.assert_allclose(a,b,atol=1e-9,rtol=0,equal_nan=False)


def replay(i,matched):
    # Read the exact nuisance variables hashed by the original generator.
    # Replay in memory only. The generated pressure never enters any model.
    captures=[]
    original=source._hash_array
    def tap(digest,a):
        if a.shape==(3,) and np.issubdtype(a.dtype,np.floating):
            captures.append(tuple(a))
        if a.shape==(3,) and np.issubdtype(a.dtype,np.integer):
            captures.append(int(a[-1]))
        return original(digest,a)
    source._hash_array=tap
    try:
        require(source.record(i,'smooth')['matched_digest']==matched,'draw replay')
    finally:
        source._hash_array=original
    require(len(captures)==8,'parameter trace')
    truth=[]
    for offset,(period,phi,_) in zip(captures[::2],captures[1::2]):
        times=(np.arange(40)*1600+96800-offset)/16000
        truth.append(phi+times*(2*np.pi/period))
    angles=trajectories(i)
    close(angles,truth)
    return angles


def direction(inputs):
    chunks={arm:[] for arm in 'HD'}
    high=[]
    for i in range(19):
        with np.load(inputs[i,'shuffle'][0],allow_pickle=False) as data:
            e=data['E'][...,0].astype(float)
            high.append(e>e.mean(1,keepdims=True))
            for arm in 'HD':
                chunks[arm].append(normalize(data[arm]))
    mask=np.concatenate(high)
    require(mask.size==3040 and 0<mask.sum()<mask.size,'groups')
    result={}
    for arm in 'HD':
        z=np.concatenate(chunks[arm])
        diff=z[mask].mean(axis=0)-z[~mask].mean(axis=0)
        norm=np.linalg.norm(diff)
        require(np.isfinite(norm) and norm>1e-12,'bad direction')
        result[arm]=diff/norm
    return result


def profile(z,L):
    # Reconstruct the original fixed-length surface in the same summation order.
    n=z.shape[1]
    m=n+1-L
    dots=np.stack([z[a]@z[b].T for a,b in PAIRS])
    sums=np.zeros((6,m,m))
    for j in range(L):
        sums+=dots[:,j:j+m,j:j+m]
    scores=surface(sums)
    scale=6*sqrt(L)
    win=tuple(map(int,np.unravel_index(scores.argmax(),scores.shape)))
    prof=[]
    for a in range(4):
        arr=np.moveaxis(scores,a,0).reshape(m,-1)
        best=arr.argmax(1)
        for j,k in enumerate(best):
            others=list(map(int,np.unravel_index(k,(m,m,m))))
            others.insert(a,j)
            prof.append((float(arr[j,k]/scale),a,j,tuple(others)))
    prof.sort()
    left,right=prof[2*m-1:2*m+1]
    return win,float(scores[win]/scale),(left[0]+right[0])/2,left[-1],right[-1]


def at(z,loc,L):
    x=np.stack([z[a,s:s+L] for a,s in enumerate(loc)])
    # Pairwise inner products from the squared norm of a sum.
    return float((np.square(x.sum(axis=0)).sum()-np.square(x).sum())/(12*sqrt(L)))


def as_text(loc):
    return ' '.join(map(str,loc))


def account(z,u,p):
    L=p['length']
    w,peak,base,left,right=profile(z,L)
    require(list(w)==p['starts'],'fixed winner')
    close([peak,base,peak-base],[p['peak'],p['baseline'],p['prominence']])
    q=(z@u)[...,None]
    r=z-q*u
    close(r@u,0)
    def contrast(y):
        return at(y,w,L)-(at(y,left,L)+at(y,right,L))/2
    axis,rest=contrast(q),contrast(r)
    close(axis+rest,p['prominence'])
    return dict(left=as_text(left),right=as_text(right),axis=axis,rest=rest)


def assignments(x,loc,L):
    periods=np.asarray(list(permutations(loc)))
    chunks=x[np.arange(4)[None,:,None],periods[:,:,None]+np.arange(L)]
    each=np.square(chunks.sum(axis=1))-np.square(chunks).sum(axis=1)
    return each.mean(axis=1)/12


def measures(x,loc,L):
    scores=assignments(x,loc,L)
    true=float(scores[0])
    ties=np.abs(scores-true)<=1e-12
    rank=((scores<true-1e-12).sum()+.5*ties.sum())/24
    return true,float(scores.mean()),float(rank)


def trial():
    for n,L in [(6,3),(7,5)]:
        for z in [np.zeros((4,n,2)),np.random.default_rng(n).normal(size=(4,n,4))]:
            starts=range(n-L+1)
            table={p:sum(float(z[a,p[a]+j]@z[b,p[b]+j]) for j in range(L) for a,b in PAIRS)
                   /(6*sqrt(L)) for p in product(starts,repeat=4)}
            winner=max(table,key=table.get)
            ref=[]
            for a,j in product(range(4),starts):
                chosen=max((p for p in table if p[a]==j),key=table.get)
                ref.append((table[chosen],a,j,chosen))
            mid=len(ref)//2
            lb,rb=sorted(ref)[mid-1:mid+1]
            w,peak,base,l,r=profile(z,L)
            require((winner,lb[-1],rb[-1])==(w,l,r),'profile placement')
            close([peak,base,at(z,w,L)],[table[winner],(lb[0]+rb[0])/2,peak])
    print('Direct fixed-profile checks passed')


def run():
    start=time.monotonic()
    require(not OUTPUT.exists(),'existing analysis')
    for name,expected in HASHES.items():
        require(sha256((ROOT/name).read_text(encoding='utf8').encode()).hexdigest()==expected,name)
    require(sha256(PICKS.read_bytes()).hexdigest()==SEAL,'archived choices')
    require(sha256((CACHE/'complete.json').read_bytes()).hexdigest()==MANIFEST,'archive')
    inputs,ids=verify()
    phases={i:replay(i,ids[i]) for i in range(19,35)}
    axes=direction(inputs)
    rows=[]
    for p in json.loads(PICKS.read_text()):
        i,c,a=p['draw'],p['case'],p['arm']
        if i<19:
            continue
        L,loc=p['length'],p['starts']
        row=dict(draw=i,case=c,arm=a,called=p['called'],starts=as_text(loc),
                 length=L,prominence=p['prominence'],left='',right='',axis='',rest='')
        with np.load(inputs[i,c][0],allow_pickle=False) as data:
            e=normalize(data['E'])[...,0]
            if a in axes:
                row.update(account(normalize(data[a]),axes[a],p))
        row['energy'],row['energy_ref'],row['energy_rank']=measures(e,loc,L)
        row.update(phase='',phase_ref='',phase_rank='')
        if c in ('smooth','shuffle'):
            t=phases[i]
            stats=phase_metrics(t,loc,L)
            # Independently verify with a vector resultant formula.
            coh=assignments(np.cos(t),loc,L)+assignments(np.sin(t),loc,L)
            rank=((coh<coh[0]-1e-12).sum()+.5*(np.abs(coh-coh[0])<=1e-12).sum())/24
            close(list(stats.values()),[coh[0],coh.mean(),rank])
            row.update(stats)
        require(all(np.isfinite(x) for x in row.values() if not isinstance(x,str)),'finite')
        rows.append(row)
    require(len(rows)==len({(r['draw'],r['case'],r['arm']) for r in rows})==336,'coverage')
    require(time.monotonic()-start<600,'time')
    with OUTPUT.open('x',encoding='utf8',newline='') as out:
        writer=csv.DictWriter(out,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    require(OUTPUT.stat().st_size<64*2**20,'size')
    print('336 fixed placements, elapsed',round(time.monotonic()-start,2),'s')
    print('table',sha256(OUTPUT.read_bytes()).hexdigest())


if __name__=='__main__':
    with threadpool_limits(limits=1), np.errstate(over='raise',invalid='raise',divide='raise'):
        trial()
        if len(sys.argv)==1:
            run()
        elif sys.argv[1:]!=['--self-test']:
            raise SystemExit('unexpected arguments')
