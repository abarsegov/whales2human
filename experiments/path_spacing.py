"""PS-06. Same arguments as path_strength.py."""
from path_cutoff import parse,DAYS,D,graph,links,issue,replay,combine,load,evaluate
from itertools import product
from pathlib import Path
import sys

def decision(A,B,off,guard,veto_full):
    a = [m for m in A if len(m.gaps)==4]
    b = [m for m in B if len(m.gaps)==4]
    edges,veto = graph(a,b,off)
    output = set()
    checks = 0
    for y in b:
        if y.role!=-1: continue
        bt = D(issue(y))/10
        at = bt+off
        def usable(Q,t):
            return any(r.role==1 and (guard or r.end<=t) for r in Q)
        def current(E,V):
            if not usable(A,at) or not usable(B,bt): return []
            if veto_full:
                banned = {m.line for pair in V for m in pair}
                return [(m,n) for m,n in links(E,[],at,bt) if m.line not in banned]
            return links(E,V,at,bt)
        items = current(edges,veto)
        if not guard and not veto_full:
            # Give B an extra wearer mark with the same intervals,
            # ending one tick beyond the decision. Include in role guard too.
            late = y._replace(line=-1,end=bt+D('.1'),start=bt+D('.1')-sum(y.gaps),role=1)
            extra,blocked = graph(a,[late],off)
            assert usable(B+[late],bt)==usable(B,bt)
            assert current(edges+extra,veto+blocked)==items
            checks += 1
        for x,v in items:
            if y!=v: continue
            prev = [(u,z) for u,z in items if 0<=x.start-u.end<=60 and z.end<=y.start]
            if not prev: continue
            u,z = max(prev,key=lambda pair:(pair[0].end,pair[0].line,pair[1].line))
            output.add((x.line,y.line,u.line,z.line,sum(x.gaps)>sum(u.gaps)))
    return output,checks

def space(records,marks):
    end = {}
    keep = set()
    for rec in sorted(records,key=lambda q:(issue(marks[q[1]][1]),q[1])):
        b,y = marks[rec[1]]
        tick = issue(y)
        if tick>=end.get(b,-1):
            keep.add(rec)
            end[b] = tick+50
    return keep

if __name__=='__main__':
    table,*dirs = map(Path,sys.argv[1:])
    _,axes = load(table,dirs)
    seq = parse(table)
    marks = {m.line:(k,m) for k,v in seq.items() for m in v}
    full,online = [],[]
    modes = {key:set() for key in product([False,True],repeat=2)}
    total = 0
    for a,b,lag in DAYS:
        for left,right,off in [(a,b,D(str(lag))),(b,a,-D(str(lag)))]:
            args = seq[left],seq[right],off
            base,now,_,_ = replay(*args)
            full.append(base)
            online.append(now)
            for mode in modes:
                rows,n = decision(*args,*mode)
                modes[mode].update(rows)
                total += n
    full,online = combine(full),combine(online)
    assert modes[False,False]==online[1]
    print('appended future checks',total)
    for name,group in [('full',full),('online',online)]:
        assert space(group[1],marks)==group[2]
        print(name,'no spacing',len(group[1]),'gain',evaluate(group[1],marks,axes)[2])
    shared = full[1]&online[1]
    diff = sorted(full[1]^online[1])
    assert len(diff)==3
    print('switches',*['add' if r in online[1] else 'drop' for r in diff])
    print('switches applied, selected, flips among common, gain')
    for bits in product([0,1],repeat=len(diff)):
        switched = full[1]^{r for flag,r in zip(bits,diff) if flag}
        chosen = space(switched,marks)
        print(''.join(map(str,bits)),len(chosen),len(shared&(chosen^full[2])),evaluate(chosen,marks,axes)[2])
    for key,rows in modes.items():
        chosen = space(rows,marks)
        print('retrospective guard veto',*key,'ready',len(rows),'selected',len(chosen),
              'different from full',len(chosen^full[2]),'gain',evaluate(chosen,marks,axes)[2])
