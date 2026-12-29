"""A single, simultaneous assignment of moved buzzes to the two tag records."""
from collections import defaultdict
from dataclasses import replace
from itertools import groupby, product
from math import prod
from pathlib import Path
import sys
import numpy as np

from analysis import values,fmt
from inputs import P,PAIRS,load_data,roster,screen
from controls import prepare

LIMIT = 200_000


def candidates(tags,pair):
    # Conditions that moving observed binary flags cannot change.
    edges = []
    for a,b in [pair,pair[::-1]]:
        A,B = tags[a],tags[b]
        for i,t in enumerate(B.t):
            if not B.base[i] or not np.isfinite(B.mark[i]) or not B.z[i]>=20:
                continue
            if P["history"](B,i) is None:
                continue
            j = A.before(t,300)
            if P["history"](A,j+1) is None:
                continue
            assert 300 <= t-A.t[j]-600 < 900
            edges.append((a,j,b,i))
    return edges


def fields(edge):
    a,j,b,i = edge
    return [(a,j-2),(a,j-1),(b,i-3),(b,i-2),(b,i-1),(b,i)]


def outcome(edge,changes,tags):
    u,v,x,y,z,w = (changes.get((a,i),tags[a].mark[i]) for a,i in fields(edge))
    return int(w) if (u or v) and not (x or y or z) else -1


def domains(tags,pair,edges,target):
    variables = []
    rotations = rejected = runs = 0
    for a in pair:
        active = sorted(e[1] for e in edges if e[0]==a and target[e]>=0)
        for _,group in groupby(enumerate(active),lambda x:x[1]-x[0]):
            js = [j for _,j in group]
            bits = tuple(int(tags[a].mark[j]) for j in js)
            runs += 1
            variants = {}
            affected = [e for e in edges if e[0]==a and js[0]<e[1]<=js[-1]+2]
            for offset in range(len(js)):
                shifted = bits[offset:]+bits[:offset]
                edit = {(a,j):v for j,v in zip(js,shifted)}
                if bits!=shifted:
                    rotations += 1
                if all(outcome(e,edit,tags)==target[e] for e in affected):
                    variants[shifted] = edit
                else:
                    rejected += 1
            if len(variants)>1:
                variables.append(list(variants.values()))
    return variables,(runs,rotations,rejected)


def merged(items):
    out = {}
    for d in items:
        assert out.keys().isdisjoint(d)
        out.update(d)
    return out


def components(tags,variables,target):
    owner = {slot:k for k,vs in enumerate(variables) for slot in vs[0]}
    assert len(owner)==sum(len(v[0]) for v in variables)
    graph = {k:{k} for k in range(len(variables))}
    touched = defaultdict(set)
    for e in target:
        nodes = {owner[x] for x in fields(e) if x in owner}
        for u in nodes:
            graph[u].update(nodes)
            touched[u].add(e)
    groups = []
    biggest = 0
    while graph:
        pending = {min(graph)}
        connected = set()
        while pending:
            k = pending.pop()
            connected.add(k)
            pending.update(graph.pop(k)-connected)
        relevant = set().union(*(touched[x] for x in connected))
        choices = [variables[j] for j in sorted(connected)]
        size = prod(map(len,choices))
        biggest = max(biggest,size)
        assert size<=LIMIT
        allowed = []
        for assignment in product(*choices):
            changed = merged(assignment)
            if all(outcome(e,changed,tags)==target[e] for e in relevant):
                allowed.append(changed)
        assert allowed
        groups.append(allowed)
    return groups,biggest


def revise(tags,edge,row,edits):
    a,j,b,i = edge
    def bit(k,l):
        return int(edits.get((k,l),tags[k].mark[l]))
    both = list(row.both)
    both[8:10] = [bit(b,i-5),bit(b,i-4)]
    both[18:22] = [bit(a,k) for k in range(j-4,j)]
    return replace(row,own=tuple(both[:10]),both=tuple(both),x=bit(a,j))


def key(r):
    return r.a,r.ra,r.b,r.rb


def rebuild(tags,pair,g,edge_list,groups,orig):
    applied = set()
    checks = 0
    # Seek a simultaneous change, including when first and last are
    # alternatives that modify only one side.
    tests = [merged([v[0] for v in groups]),merged([v[-1] for v in groups])]
    possible = {0:{}}
    for group in groups:
        old = list(possible.items())
        for v in group:
            flag = sum(1<<pair.index(a) for a in
                       {a for (a,j),x in v.items() if tags[a].mark[j]!=x})
            for mask,c in old:
                if flag|mask not in possible:
                    possible[flag|mask] = merged([c,v])
    if 3 in possible:
        tests.append(possible[3])
    for changes in tests:
        changed = {t:replace(tags[t],mark=tags[t].mark.copy()) for t in pair}
        for (a,j),v in changes.items():
            if tags[a].mark[j]!=v:
                changed[a].mark[j]=v
        applied.add(len({a for (a,j),v in changes.items() if v!=tags[a].mark[j]}))
        replay = {key(r):r for r in screen(changed,{g:pair})[g]}
        assert set(replay)==set(orig)
        for r,e in edge_list:
            got = replay[key(r)]
            calc = revise(tags,e,r,changes)
            assert (got.x,got.y,got.both,got.own)==(calc.x,calc.y,calc.both,calc.own)
        checks += 1
    return checks,max(applied)


def score(train,batch):
    expanded = []
    starts,lengths = [],[]
    for variants in batch:
        starts.append(len(expanded))
        lengths.append(len(variants))
        expanded.extend(variants)
    c = P["forecast"](train,expanded,"both","y")
    q = P["logistic"](P["forecast"](train,expanded,"both","x"))
    x = np.array([r.x for r in expanded])
    y = np.array([r.y for r in expanded])
    gain = P["loss"](y,c)-P["loss"](y,c+P["BETA"]*(x-q))
    return gain[starts],np.add.reduceat(gain,starts)/lengths


def main(path):
    early,_,tags = load_data(path)
    test = roster(tags,True)
    prior = prepare(tags,test,True)
    counts = np.zeros(3,dtype=int)
    results = []
    total = possible = 1
    returns = 0
    for g,pair in PAIRS.items():
        orig = {key(r):r for r in test[g]}
        edges = candidates(tags,pair)
        target = {e:outcome(e,{},tags) for e in edges}
        lookup = {(a,tags[a].row[j],b,tags[b].row[i]):(a,j,b,i)
                  for a,j,b,i in edges if target[a,j,b,i]>=0}
        assert set(lookup)==set(orig) and all(target[e]==orig[k].y for k,e in lookup.items())
        variables,stats = domains(tags,pair,edges,target)
        counts += stats
        groups,largest = components(tags,variables,target)
        before,after = prod(map(len,variables)),prod(map(len,groups))
        assert 0<after<=before
        total *= before
        possible *= after
        listing = [(row,lookup[key(row)]) for row,_,_ in prior[g]]
        checks,sides = rebuild(tags,pair,g,listing,groups,orig)
        owner = {slot:k for k,options in enumerate(groups) for slot in options[0]}
        batch = []
        movable = history = width = 0
        for r,edge in listing:
            a,j,b,i = edge
            touch = [(a,z) for z in range(j-4,j+1)]+[(b,i-5),(b,i-4)]
            needed = sorted({owner[v] for v in touch if v in owner})
            options = [groups[k] for k in needed]
            width = max(width,prod(map(len,options)))
            assert width<=LIMIT
            variants = [revise(tags,edge,r,merged(choice)) for choice in product(*options)]
            assert (variants[0].x,variants[0].both)==(r.x,r.both)
            movable += int(bool(r.y) and any(v.x!=r.x for v in variants))
            history += int(any(v.own!=r.own for v in variants))
            batch.append(variants)
        returns += movable
        print(g,"distinct independent / joint",before,after,"fraction %.9f"%(after/before))
        print("  varying runs",len(variables),"components",len(groups),"largest",largest,
              "max row choices",width,"movable returns",movable,"B histories",history,
              "full replays",checks,"max altered sides",sides)
        scores = []
        other = [r for h in test if h!=g for r in test[h]]
        for fit,train in [("early",early),("2019",other)]:
            actual,moved = score(train,batch)
            sep = values(train,prior[g])
            assert np.max(abs(actual-sep[:,3]))<1e-10
            d = (actual-moved).mean()
            scores.append(d)
            print(" ",fit,"G, moved, D, separate D",fmt([actual.mean(),moved.mean(),d,sep[:,7].mean()]))
        results.append(scores)
    assert tuple(counts)==(113,204,46)
    print("total independent",total,"joint",possible,"retained %.9f"%(possible/total),
          "movable returns",returns)
    vals = np.array(results)
    for fit,s in zip(["early","2019"],vals.T):
        omit = (s.sum()-s)/3
        ok = returns>0 and sum(s>1e-10)>=3 and min(omit)>1e-10
        print(fit,"mean %.9f"%s.mean(),"D omitting each",fmt(omit),"passes",bool(ok))


if __name__=="__main__":
    main(Path(sys.argv[1]))
