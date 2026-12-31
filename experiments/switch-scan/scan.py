"""Exact segmentation counts for the finite REC panels in T-1268."""
import hashlib
import itertools
import json
import math
from pathlib import Path
import sys
import time

import numpy as np


def read(path):
    """Read the private artifact and check the hash of the uncompressed contents."""
    with np.load(path,allow_pickle=False) as data:
        text = str(data['metadata'])
        meta = json.loads(text)
        digest = hashlib.sha256(text.encode())
        arrays = {}
        for key in sorted(k for k in data.files if k!='metadata'):
            a = arrays[key] = data[key]
            assert a.dtype.str=='<f8' and a.shape[:2]==(2,1000)
            digest.update(a.tobytes())
    if digest.hexdigest() != 'd4bb4b2ff777ae142d333f33f759db8bba6cc5e984eedac8d986206d04f30447':
        raise ValueError('wrong panel')
    fixed = []
    dimensions = []
    for record in meta:
        choices = record['options']
        if len(choices)==1:
            fixed.append(arrays[choices[0]['token']])
        else:
            dimensions.append([arrays[o['token']] for o in choices])
    active = [r for r in meta if len(r['options'])>1]
    shared = np.sort(np.concatenate(fixed,axis=2),axis=2)
    return meta,active,shared,dimensions


def labels(info):
    names = {}
    for label in ['kept','split','alternate']:
        digits = []
        for rec in info:
            state = [0 if label=='kept' else 2 if i==3228 and label=='alternate' else 1
                     for i in rec['ids']]
            digit, = [k for k,o in enumerate(rec['options']) if state in o['states']]
            digits.append(digit)
        names[label] = tuple(digits)
    return names


def weights(meta):
    w = np.array(1,dtype=np.int64)
    for rec in meta:
        m = np.array([len(o['states']) for o in rec['options']],dtype=np.int64)
        w = w*m[0] if len(m)==1 else w[...,None]*m
    assert w.sum()==3145728
    return w


def total(initial,terms):
    result = np.asarray(initial,dtype=np.int32)
    for term in terms:
        result = result[...,None]+np.asarray(term,dtype=np.int32)
    return result


class Block:
    def __init__(self,rows):
        self.rows = rows
        self.pool = np.sort(rows.ravel())
        self.n = len(rows)
        self.cut = int(self.pool.searchsorted(2.5))-self.n*int(rows[0].searchsorted(2.5))

    def signed(self,j,x):
        p = self.pool
        v = self.rows[j]
        return np.concatenate([p.searchsorted(x)-self.n*v.searchsorted(x),
                               self.n*v.searchsorted(x,'right')-p.searchsorted(x,'right')]).astype(np.int32)



def peak(j,fixed,choices,subtract=False,against=None):
    """Upper envelope of affine count functions, exactly on the discrete product."""
    x = np.unique(np.concatenate([fixed.rows[j]]+[b.rows[j] for g in choices for b in g]))
    assert x.size
    def contribution(block):
        return block.signed(j,x) - (block.cut if subtract else 0)
    base = contribution(fixed)
    terms = [np.stack([contribution(b) for b in g],axis=0) for g in choices]
    lower,upper = base.copy(),base.copy()
    for term in terms:
        lower += term.min(0)
        upper += term.max(0)
    if against is not None:
        if lower.max()>=against.max():
            return True
        if upper.max()<against.min():
            return False
    if subtract:
        # Only the sign of the maximum is needed. Cover obvious cases first.
        if lower.max()>=0:
            return True
        if upper.max()<0:
            return False
        keep = np.flatnonzero(upper>=0)
    else:
        keep = np.flatnonzero(upper>=lower.max())
    shape = tuple(len(g) for g in choices)
    result = np.full(shape, -2**30, dtype=np.int32)
    for col in keep:
        # Drop constant dimensions for this event and broadcast them back.
        value = base[col]
        varying = []
        axes = []
        for term in terms:
            v = term[:,col]
            if np.all(v==v[0]):
                value += v[0]
                axes.append(1)
            else:
                varying.append(v)
                axes.append(len(v))
        np.maximum(result,total(value,varying).reshape(axes),out=result)
    if against is not None:
        return result>=against
    return result>=0 if subtract else result


def brute(rows):
    # Exhaust the tiny example. Test both left and right at every gap in any table.
    n=len(rows)
    cut=int((rows<2.5).sum())-n*int((rows[0]<2.5).sum())
    m=np.zeros(n,dtype=np.int32)
    for x in np.unique(rows):
        for f in (rows<x,rows<=x):
            m = np.maximum(m,abs(f.sum()-n*f.sum(1)))
    return cut,m


def synthetic():
    fixed = Block(np.array([[.2,.2,3.],[.2,2.5,4.],[.2,2.,3.],[.2,1.,7.]]))
    groups = [[Block(np.empty((4,0))),Block(np.full((4,1),2.5))],
              [Block(np.array([[.8,3.],[.1,3.],[.9,3.],[3.,4.]])),
               Block(np.array([[8.],[.1],[.2],[6.]])),
               Block(np.array([[2.5],[2.5],[2.5],[1.]]))]]
    for state in itertools.product(*[range(len(g)) for g in groups]):
        parts=[g[i].rows for g,i in zip(groups,state)]
        cut,m = brute(np.column_stack([fixed.rows,*parts]))
        for j,v in enumerate(m):
            assert int(peak(j,fixed,groups)[state])==v
            sign = peak(j,fixed,groups,True)
            assert bool(sign if isinstance(sign,bool) else sign[state])==(v>=cut)
    print('synthetic 6 worlds, ties, frozen gaps, variable counts and strict cutoff verified')


def reference(rows,extreme):
    table = [sorted(row) for row in rows.tolist()]
    pool = sorted(v for row in table for v in row)
    short = [sum(x<2.5 for x in row) for row in table]
    d = sum(short)-len(short)*short[0]
    high = [extreme(row,pool,len(table))[0] for row in table]
    return d,high


def verify_named(sample, fixed, groups, expected, extreme, secondary, deadline):
    seen = {}
    for label,idx in sample.items():
        assert time.monotonic()<deadline
        if idx not in seen:
            rows = np.column_stack([fixed.rows]+[g[i].rows for g,i in zip(groups,idx)])
            cut,high = reference(rows,extreme)
            compare = high[0] if secondary else cut
            seen[idx] = sum(x>=compare for x in high[1:])
        assert seen[idx]==expected[idx],(label,seen[idx],expected[idx])
    print('direct bisect agreement for',len(seen),'distinct settings')


def table_set(fixed,variants,panel):
    return Block(fixed[panel]), [[Block(val[panel]) for val in g] for g in variants]


def index(z,shape):
    return tuple(map(int,np.unravel_index(int(z),shape)))


def test_one(panel,active,shared,variants,weight,secondary,extreme,deadline):
    fixed,groups = table_set(shared,variants,panel)
    shape = weight.shape
    assert weight.size<=3145728
    cut = total(fixed.cut,[[b.cut for b in g] for g in groups])
    assert cut.min()>0 and cut.shape==shape
    threshold = peak(0,fixed,groups) if secondary else cut
    assert np.all(threshold>=cut)
    hits = np.zeros(shape,dtype=np.uint16)
    for j in range(1,1000):
        if j%10==1 and time.monotonic()>deadline:
            raise TimeoutError('panel budget')
        hit = peak(j,fixed,groups,not secondary,threshold if secondary else None)
        hits += hit
    print('panel',panel+1,'tail numerators out of 1000',1+int(hits.min()),1+int(hits.max()),
          'passing',weight[hits<=49].sum(),'of',weight.sum())
    sample = labels(active)
    sample.update({'min-deficit':index(cut.argmin(),shape),'max-deficit':index(cut.argmax(),shape),
                   'min-tail':index(hits.argmin(),shape),'max-tail':index(hits.argmax(),shape)})
    for label,idx in sample.items():
        code = ' '.join(str(i) for i in idx)
        print(label, 'options',code,'D',cut[idx],'reference',threshold[idx],
              'tail numerator',1+int(hits[idx]))
    for z in range(weight.size):
        if len(sample)>=11:
            break
        idx = index((z*7919+37)%weight.size,shape)
        if idx not in sample.values():
            sample['check'+str(z)]=idx
    assert len(sample)==11
    verify_named(sample,fixed,groups,hits,extreme,secondary,deadline)
    return hits


def run(args):
    import ast
    from bisect import bisect_left,bisect_right
    import subprocess
    from tables import blob
    synthetic()
    mode,path,cache = args
    cached = Path(cache)
    assert mode in ('parent','symmetric')
    secondary = mode=='symmetric'
    if not secondary and cached.exists():
        raise FileExistsError('use fresh output for primary counts')
    raw = subprocess.check_output(['git','show',
        '9d359f3acc23e6c5b003edc1489df3cf0dbfdd4c:experiments/switch_distribution.py'])
    assert blob(raw)=='3a458d83df957ceb32f4c30ef07060c47e3e1a53'
    func, = [node for node in ast.parse(raw).body if isinstance(node,ast.FunctionDef) and node.name=='extreme']
    ns = dict(bisect_left=bisect_left,bisect_right=bisect_right)
    exec(compile(ast.Module(body=[func],type_ignores=[]),'switch_distribution.py','exec'),ns)
    meta,active,shared,variants = read(path)
    weight = weights(meta)
    print(mode,'dimensions',*weight.shape,'representations',weight.size)
    deadline = time.monotonic()+900
    results = [test_one(panel,active,shared,variants,weight,secondary,ns['extreme'],deadline)
               for panel in (0,1)]
    for name,hit in zip(['first','second'],results):
        print(name,'count digest',hashlib.sha256(hit.astype('<u2').tobytes()).hexdigest())
    left,right = [h<=49 for h in results]
    for a,b in itertools.product([True,False],repeat=2):
        print('pass',int(a),int(b),weight[(left==a)&(right==b)].sum())
    if secondary:
        with np.load(cached,allow_pickle=False) as old:
            for j,h in enumerate(results):
                prior = old['arr_'+str(j)]
                assert np.all(h<=prior)
                print('panel',j+1,'changed numerator',weight[h!=prior].sum(),
                      'changed decision',weight[(h<=49)!=(prior<=49)].sum())
    else:
        with cached.open('xb') as file:
            np.savez_compressed(file,*results)
    print('verified multiplicities and endpoint witnesses')


if __name__=='__main__':
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    run(sys.argv[1:])
