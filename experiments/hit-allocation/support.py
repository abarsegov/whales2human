"""FL160. Forward dynamic program on repeat words and cumulative hits."""
from collections import Counter
from dataclasses import dataclass,replace
from itertools import product
from math import prod
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from draw import load_data, PAIRS, P, roster, prepare, construct, screen


@dataclass
class Stat:
    count: int
    total: float
    lo: tuple
    hi: tuple
    any1: int
    every1: int


def merge(table,key,stat):
    if key not in table:
        table[key] = stat
        return
    left = table[key]
    left.count += stat.count
    left.total += stat.total
    left.lo = min(left.lo,stat.lo)
    left.hi = max(left.hi,stat.hi)
    left.any1 |= stat.any1
    left.every1 &= stat.every1


def solve(blocks,rows):
    # Store one canonical offset per distinct word. Within a run its
    # multiplicity must not depend on the word or on any adjacent run.
    memory = ()
    layer = {(0,()):Stat(1,0.,(0.,()),(0.,()),0,0)}
    factor = 1
    shift = 0
    width = 0
    for b,(words,hits) in enumerate(blocks):
        freq = Counter(words)
        assert len(set(freq.values()))==1
        factor *= freq[words[0]]
        last = [(ids,v) for y,ids,v in rows if max(ids)==b]
        assert len(last)==len(words[0])
        future = tuple(sorted({i for _,ids,_ in rows if max(ids)>b for i in ids if i<=b}))
        retain = {}
        for (k,history),s in layer.items():
            where = dict(zip(memory,history,strict=True))
            for word in freq:
                j = words.index(word)
                where[b] = j
                val = 0.
                for ids,v in last:
                    flat = 0
                    for i in ids:
                        flat = flat*len(blocks[i][0])+where[i]
                    val += float(v[flat])/len(rows)
                suffix = tuple(where[i] for i in future)
                mask = sum(bit<<(shift+i) for i,bit in enumerate(word))
                step = Stat(s.count,s.total+s.count*val,
                            (s.lo[0]+val,s.lo[1]+(j,)),(s.hi[0]+val,s.hi[1]+(j,)),
                            s.any1|mask,s.every1|mask)
                merge(retain,(k+int(hits[j]),suffix),step)
                if len(retain)>1000000:
                    raise RuntimeError('live state limit')
        memory = future
        layer = retain
        width = max(width,len(layer))
        shift += len(words[0])
    assert shift==len(rows) and not memory
    out = {k:entry for (k,h),entry in layer.items()}
    assert sum(s.count for s in out.values())*factor==prod(len(h) for words,h in blocks)
    union = {}
    for s in out.values():
        merge(union,None,replace(s))
    return out,union[None],factor,width


def verify(tags,test,g,bs,witness,target):
    # Read back the optimizing paths as physical A marks, independently
    # for each direction, then run the old extractor on the full tables.
    gain,route = witness
    flat = [bit for (words,_),j in zip(bs,route,strict=True) for bit in words[j]]
    assert len(flat)==len(test[g])
    moved = []
    pos = 0
    for a in PAIRS[g]:
        tag = tags[a]
        initial = [r for r in test[g] if r.a==a]
        flags = tag.mark.copy()
        bits = flat[pos:pos+len(initial)]
        for r,x in zip(initial,bits,strict=True):
            j = int(np.flatnonzero(tag.row==r.ra).item())
            flags[j] = x
        pos += len(initial)
        tmp = {**tags,a:replace(tag,mark=flags)}
        shifted = [r for r in screen(tmp,{g:PAIRS[g]})[g] if r.a==a]
        def keys(rs):
            return [(r.ra,r.rb,r.y,r.t,r.own) for r in rs]
        assert keys(shifted)==keys(initial)
        assert [r.x for r in shifted]==bits
        moved.extend(shifted)
    assert sum(r.x*r.y for r in moved)==target
    train = [r for t in PAIRS if t!=g for r in test[t]]
    c = P['forecast'](train,moved,'both','y')
    q = P['logistic'](P['forecast'](train,moved,'both','x'))
    z = c+np.log(1.5)*(np.array([r.x for r in moved])-q)
    y = np.array([r.y for r in moved])
    new = (np.logaddexp(0,c)-np.logaddexp(0,z)+y*(z-c)).mean()
    assert abs(new-gain)<1e-10


def freedom(stat,rows):
    varies = stat.any1 ^ stat.every1
    return [sum(((varies>>i)&1) for i,(flag,_,_) in enumerate(rows) if flag==y) for y in (0,1)]


def fmt(*v):
    return ' '.join('%.10f'%x for x in v)


def main(root):
    _,_,tags = load_data(root)
    test = roster(tags,True)
    known = prepare(tags,test,True)
    vec,parts,free,columns = [],[],[],[]
    expected = [-.0048287159,.0032278427,-.0005835742,.0222621112]
    for g,target,match in zip(PAIRS,[14,7,11,6],expected,strict=True):
        bs,rs = construct(tags,test,known,g)
        assert sum(int(h[0]) for _,h in bs)==target
        out,s,factor,width = solve(bs,rs)
        t = out[target]
        for witness in (t.lo,t.hi):
            verify(tags,test,g,bs,witness,target)
        assert abs(t.total/t.count-match)<1e-10
        real = sum(v[0] for _,_,v in rs)/len(rs)
        assert t.lo[0]-1e-12<=real<=t.hi[0]+1e-12
        part = [real,s.total/s.count,t.total/t.count,t.lo[0],t.hi[0]]
        moves = freedom(s,rs)+freedom(t,rs)
        print(g,'max layer',width,'offsets all fixed',s.count*factor,t.count*factor,
              'distinct all fixed',s.count,t.count)
        print('  variable y0 y1 all then fixed',*moves,'observed all fixed min max',fmt(*part))
        vec.append({k:(e.count*factor,e.total/e.count) for k,e in out.items()})
        columns.append((s.count,t.count))
        parts.append(part)
        free.append(moves)
    print('distinct joint all fixed',*(prod(a) for a in zip(*columns)))
    total = np.sum(free,axis=0)
    assert total[1]==24
    print('free y0 y1',*total,'passes',bool(min(x[1] for x in columns)>=2 and total[3]>=12))
    real,base,cond,lo,hi = np.mean(parts,axis=0)
    assert abs(cond-.0050194159)<1e-10 and abs(base-.0019251820)<1e-10
    num,den = 0.,0
    for combo in product(*(x.items() for x in vec)):
        if sum(k for k,_ in combo)!=38:
            continue
        w = prod(c for _,(c,v) in combo)
        den += w
        num += w*sum(v for _,(c,v) in combo)/4
    pooled = num/den
    effects = [pooled-base,cond-pooled,real-cond]
    assert abs(sum(effects)-(real-base))<1e-10
    print('observed all pooled38 four-count min max',fmt(real,base,pooled,cond,lo,hi))
    print('contrast pooled allocation residual',fmt(real-base,*effects))
    print('nonpositive possible',bool(lo<=0),'all eight extrema replayed, FL159 means verified')


if __name__=='__main__':
    main(Path(sys.argv[1]))
