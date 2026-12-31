"""Reconstruct #5299 on common draws. No row-level exports."""
from collections import Counter
from dataclasses import replace
from hashlib import sha1
from itertools import groupby, product
from math import prod
from pathlib import Path
import sys

import numpy as np

root = Path(__file__).resolve().parents[1]/'repeat-transfer'
for file,pin in [('inputs.py','a52c21798103ea09defcbf74f24164a3fa442d44'),
                 ('controls.py','f8f7034e58d54727e1aba11efa8b97a96c4a59b0')]:
    raw = (root/file).read_bytes().replace(b'\r\n',b'\n')
    assert sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==pin
sys.path.insert(0,str(root))
from inputs import load_data, roster, P, PAIRS, screen
from controls import prepare

N = 200000
TARGET = [129775,36754,9719,133125,19587]


def schedule(tags,g,a,rows,blocks):
    # Reopen the A gate by supplying ones at every observed start flag.
    # This leaves all B flags, missingness and motion intact.
    tag = tags[a]
    always = np.where(np.isfinite(tag.mark),1.,tag.mark)
    tmp = {**tags,a:replace(tag,mark=always)}
    expanded = screen(tmp,{g:PAIRS[g]})[g]
    js = np.array([tag.before(r.t,300) for r in expanded if r.a==a],dtype=int)
    picked = [tag.before(r.t,300) for r in rows]
    assert all(tag.row[j]==r.ra for j,r in zip(picked,rows,strict=True))
    def keep(z):
        return js[(z[js-2]+z[js-1])>0].tolist()
    assert keep(tag.mark)==picked
    owner = {}
    for _,items in groupby(enumerate(picked),lambda it:it[1]-it[0]):
        offset,j = zip(*items)
        y = np.array([rows[i].y for i in offset])
        assert sum(y)<=1
        s,n = j[0],len(j)
        options = []
        for step in range(n):
            z = tag.mark.copy()
            z[s:s+n] = [tag.mark[s+(i+step)%n] for i in range(n)]
            if keep(z)==picked:
                options.append(tuple(map(int,z[s:s+n])))
        for i,k in enumerate(j):
            owner[k] = (len(blocks),i)
        actual = np.array([rows[i].x for i in offset])
        assert np.array_equal(options[0],actual)
        blocks.append((options,np.array(options,dtype=int)@y))
    assert all(len({owner[v][0] for v in (k-2,k-1) if v in owner})<=1 for k in js)
    for k in picked:
        indices = range(k-4,k+1)
        ids = tuple(sorted({owner[j][0] for j in indices if j in owner}))
        seqs = []
        for vals in product(*(blocks[i][0] for i in ids)):
            opts = dict(zip(ids,vals))
            seqs.append(tuple(opts[owner[j][0]][owner[j][1]] if j in owner else int(tag.mark[j])
                              for j in indices))
        yield ids,seqs


def construct(tags,test,known,g):
    blocks = []
    items = []
    for a in PAIRS[g]:
        rows = [r for r in test[g] if r.a==a]
        for r,(ids,seqs) in zip(rows,schedule(tags,g,a,rows,blocks),strict=True):
            items.append((r,ids,seqs))
    for (r,ids,seqs),(parent,_,vs) in zip(items,known[g],strict=True):
        assert r is parent and seqs==vs
    train = [r for h in PAIRS if g!=h for r in test[h]]
    variants = [replace(r,x=v[-1],both=(*r.both[:-6],*v[:-1],*r.both[-2:]))
                for r,_,seqs in items for v in seqs]
    c = P['forecast'](train,variants,'both','y')
    q = P['logistic'](P['forecast'](train,variants,'both','x'))
    y = np.array([r.y for r in variants])
    z = c+P['BETA']*(np.array([r.x for r in variants])-q)
    gains = P['loss'](y,c)-P['loss'](y,z)
    rows = []
    k = 0
    for r,ids,seqs in items:
        end = k+len(seqs)
        assert prod(len(blocks[b][1]) for b in ids)==end-k
        rows.append((r.y,ids,gains[k:end]))
        k=end
    assert k==len(gains)
    return blocks,rows


def draw(blocks,rows,rng):
    ix = [rng.integers(len(h),size=N) for _,h in blocks]
    hits = sum(h[ind] for (_,h),ind in zip(blocks,ix,strict=True))
    gain = np.zeros(N)
    for _,ids,money in rows:
        pos = ix[ids[0]]
        for j in ids[1:]:
            pos = pos*len(blocks[j][1])+ix[j]
        gain += money[pos]
    observed = sum(v[0] for _,_,v in rows)/len(rows)
    return gain/len(rows),observed,hits


def replay(folder):
    _,_,tags = load_data(folder)
    test = roster(tags,True)
    known = prepare(tags,test,True)
    rng = np.random.default_rng(5063)
    fits = [construct(tags,test,known,g) for g in PAIRS]
    assert sum(len(bs) for bs,rs in fits)==113
    assert sum(len(set(h))>1 for bs,rs in fits for _,h in bs)==24
    sim,real,hits = map(np.array,zip(*(draw(bs,rs,rng) for bs,rs in fits)))
    n = np.array([len(rs) for _,rs in fits],dtype=np.int64)
    actual = np.array([sum(h[0] for _,h in bs) for bs,rs in fits],dtype=np.int64)
    assert sum(actual)==38
    above = sim.mean(axis=0)>=real.mean()-1e-10
    matches = [int(sum(x>=t-1e-10)) for x,t in zip(sim,real)]+[int(above.sum())]
    print('draw counts',*matches,'real',*('%.10f'%m for m in real))
    assert matches==TARGET
    assert abs(real.mean()-.00515763)<5e-9
    print('all 113 run schedules and every history checked against the independent screening')
    return fits,n,actual,hits,above


if __name__=='__main__':
    replay(Path(sys.argv[1]))
