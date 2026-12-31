"""FL156. Exact binary histories, with a second solution by residual components."""
from collections import Counter,defaultdict
from itertools import product
from math import prod
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from replay import original
from consistency import schema


def replace(tables,edits):
    out = {tag:dict(s,flag=s['flag'].copy()) for tag,s in tables.items()}
    for (tag,i),value in edits.items():
        assert np.isfinite(out[tag]['flag'][i])
        out[tag]['flag'][i] = value
    return out


def build(p,tables,d):
    zero = {tag:dict(t,flag=np.where(np.isfinite(t['flag']),0.,t['flag'])) for tag,t in tables.items()}
    potential,_ = p.extract(zero)
    selected = set(zip(d['direction'],d['t']))
    assert len(selected)==len(d['C'])==2139
    slots = set(zip(potential['direction'],potential['t']))
    assert len(slots)==len(potential['C']) and selected<=slots
    entries,_,basic,_ = schema(p,tables,d)
    assert len(entries)==1956 and len(entries.keys()-basic.keys())==144
    cons = set()
    def add(tag,ix,lo,hi=None):
        assert len(ix)==len(set(ix)) and min(ix)>=0
        keys = tuple((tag,int(j)) for j in sorted(ix))
        cons.add((keys,int(lo),int(lo if hi is None else hi)))

    for di,t,x,y in zip(potential['direction'],potential['t'],potential['X'],potential['y']):
        a = di.split('>')[0]
        T = tables[a]
        s = int(t-60000-round(x[15]*60000))
        i = p.locate(T,s-60000)
        absent = (di,t) not in selected
        assert int(T['flag'][i])==int(absent)
        add(a,[i],absent)
    for di,t,x,y in zip(d['direction'],d['t'],d['X'],d['y']):
        a,b = di.split('>')
        s = int(t-60000-round(x[15]*60000))
        ix = [p.locate(tables[a],s-k*60000) for k in range(2,5)]
        iy = [p.locate(tables[b],t-k*60000) for k in range(5)]
        add(a,ix,round(x[13]*3))
        add(a,ix[:1],x[14])
        add(b,iy[:1],y)
        add(b,iy[1:2],x[4])
        add(b,iy[1:],round(x[5]*4))
        add(b,iy[1:3],0 if x[6] else 1,0 if x[6] else 2)
    keys = set(entries).union(*(set(v) for v,lo,hi in cons))
    old = {k:int(tables[k[0]]['flag'][k[1]]) for k in sorted(keys)}
    assert all(lo<=sum(old[k] for k in v)<=hi for v,lo,hi in cons)
    print('otherwise eligible, selected, unique constrained or cue keys',len(slots),len(selected),len(keys))
    return old,sorted(cons),entries


def chronological(old,cons,entries):
    # State records the last width assigned bits. For each ending state carry
    # every bit value seen on some valid prefix, plus two best predecessor paths.
    tags = defaultdict(list)
    for k in old:
        tags[k[0]].append(k)
    can = {}
    best = [{},{}]
    for tag,keys in tags.items():
        pos = {k:i for i,k in enumerate(keys)}
        rules = defaultdict(list)
        width = 0
        for v,lo,hi in cons:
            if v[0][0]!=tag:
                continue
            j = pos[v[-1]]
            mask = sum(1<<(j-pos[k]) for k in v)
            rules[j].append((mask,lo,hi))
            width = max(width,j-pos[v[0]])
        states = {0:(0,0,((0,0),(0,0)))}
        for i,k in enumerate(keys):
            nxt = {}
            for state,(seen0,seen1,paths) in states.items():
                for x in (0,1):
                    word = 2*state+x
                    if not all(lo<=(word&mask).bit_count()<=hi for mask,lo,hi in rules[i]):
                        continue
                    s = word&((1<<width)-1)
                    u,v,prev = nxt.get(s,(0,0,((-1,0),(-1,0))))
                    inc = (int(k in entries),len(entries.get(k,[]))) if x!=old[k] else (0,0)
                    scores = tuple(max(h,(count+w,bits|(x<<i)))
                                   for h,(count,bits),w in zip(prev,paths,inc))
                    nxt[s] = (u|seen0|((1-x)<<i),v|seen1|(x<<i),scores)
            assert 0<len(nxt)<=2**20
            states = nxt
        union = [0,0]
        for value in states.values():
            for j in range(2):
                union[j] |= value[j]
        for i,k in enumerate(keys):
            can[k] = {x for x in (0,1) if (union[x]>>i)&1}
            assert old[k] in can[k]
        for j in range(2):
            _,bits = max(q[2][j] for q in states.values())
            best[j].update({k:bits>>i&1 for i,k in enumerate(keys)})
    return can,best


def residual(old,cons):
    # Different strategy: peel forced bits, then enumerate each connected rest.
    fixed = {}
    while True:
        length = len(fixed)
        pending = []
        for v,lo,hi in cons:
            sub = tuple(k for k in v if k not in fixed)
            z = sum(fixed.get(k,0) for k in v)
            assert z<=hi and z+len(sub)>=lo
            if z==hi or z+len(sub)==lo:
                for k in sub:
                    fixed[k] = int(z!=hi)
            elif len(sub) and (lo>z or hi<z+len(sub)):
                pending.append((sub,lo-z,hi-z))
        if len(fixed)==length:
            break
    adj = defaultdict(set)
    for v,lo,hi in pending:
        for k in v:
            adj[k].update(v)
    todo = set(old)-fixed.keys()
    solutions = []
    while todo:
        stack = [min(todo)]
        todo.remove(stack[0])
        for k in stack:
            more = adj[k]&todo
            stack.extend(sorted(more))
            todo.difference_update(more)
        keys = sorted(stack)
        assert len(keys)<=20
        sub = [(v,l,h) for v,l,h in pending if v[0] in keys]
        ok = []
        for bits in product((0,1),repeat=len(keys)):
            assignment = dict(zip(keys,bits))
            if all(l<=sum(assignment[k] for k in v)<=h for v,l,h in sub):
                ok.append(assignment)
        assert ok
        solutions.append(ok)
    return fixed,solutions


def validate(p,tables,d,entries,assignment):
    v,_ = p.extract(replace(tables,assignment))
    for name in d:
        if name not in ('C','future'):
            assert np.array_equal(d[name],v[name]),name
    for k,ix in entries.items():
        assert all(v['C'][i]==assignment[k] for i in ix)
    return v


def rotations(d,entries,can,fixed,solutions):
    keys = {i:k for k,ix in entries.items() for i in ix}
    cells = defaultdict(list)
    for i,group in enumerate(zip(d['g'],d['direction'],d['X'][:,6],d['older'],d['depthband'])):
        cells[group].append(i)
    assert len(cells)==596
    blocked = varied = 0
    anchors = {}
    options = []
    for cell in cells.values():
        order = sorted(cell,key=lambda i:d['t'][i])
        x = tuple(int(d['C'][i]) for i in order)
        varied += len(set(x))>1
        choices = []
        valid = []
        for j in range(len(order)):
            arr = x[-j:]+x[:-j]
            if any(z not in can[keys[i]] for i,z in zip(order,arr)):
                continue
            mapping = {keys[i]:z for i,z in zip(order,arr)}
            assert len(mapping)==len(order)
            valid.append(j)
            if mapping not in choices:
                choices.append(mapping)
        assert 0 in valid
        if len(order)>1 and len(valid)==1:
            blocked += 1
        if len(choices)==1:
            for k,x in choices[0].items():
                assert anchors.setdefault(k,x)==x
        else:
            options.append(choices)
    n = prod(len(s) for s in options)
    print('cells varied, blocked nonzero in nonsingletons, variable, Cartesian product',
          varied,blocked,len(options),n)
    if n>2**16:
        print('bound only',n)
        return None
    count = maximum = 0
    first = None
    for combo in product(*options):
        want = anchors.copy()
        if any(want.setdefault(k,x)!=x for m in combo for k,x in m.items()):
            continue
        assert want.keys()==entries.keys()
        assert all(want[k]==fixed[k] for k in want.keys()&fixed.keys())
        trial = fixed.copy()
        for possibilities in solutions:
            piece = next((a for a in possibilities if all(k not in want or want[k]==z
                          for k,z in a.items())),None)
            if piece is None:
                break
            trial.update(piece)
        else:
            count += 1
            delta = sum(len(ix) for k,ix in entries.items() if trial[k]!=d['C'][ix[0]])
            if delta>maximum:
                maximum,first = delta,trial
    assert count>=1
    print('joint distinct rotating cue columns incl observed, max changed entries',count,maximum)
    return first


def main(root):
    p,tables,d,_ = original(root)
    old,cons,entries = build(p,tables,d)
    can,paths = chronological(old,cons,entries)
    fixed,solutions = residual(old,cons)
    independent = {k:{x} for k,x in fixed.items()}
    for choices in solutions:
        for m in choices:
            for k,x in m.items():
                independent.setdefault(k,set()).add(x)
    assert can==independent
    free = [k for k in entries if len(can[k])==2]
    print('free physical cues, free entries',len(free),sum(len(entries[k]) for k in free))
    print('residual components, largest',len(solutions),max((len(v[0]) for v in solutions),default=0))
    for n,path in enumerate(paths):
        v = validate(p,tables,d,entries,path)
        changed = [k for k in entries if path[k]!=old[k]]
        count = int(np.count_nonzero(v['C']!=d['C']))
        assert count==sum(len(entries[k]) for k in changed)
        def merit(assignment):
            return sum((1 if n==0 else len(entries[k])) for k,x in assignment.items()
                       if k in entries and x!=old[k])
        assert merit(path)==sum(max(map(merit,ss)) for ss in solutions)
        print(('key','entry')[n],'maximum solution changes keys and entries',len(changed),count)
    alt = rotations(d,entries,can,fixed,solutions)
    if alt is not None:
        validate(p,tables,d,entries,alt)
        print('nonidentity witness replayed')
    print('chronological and component results agree, full design replayed')


if __name__=='__main__':
    main(Path(sys.argv[1]))
