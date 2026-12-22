"""PI-02. Upper bounds over caller labels and possible excerpt boundaries."""
from collections import deque,defaultdict
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import paired_entry_ceiling as prior
import check_entry_edges as independent

STAGES = ['prefix','onset','onset_copy','any_click']


def matching(edges):
    graph = defaultdict(set)
    for a,b in edges:
        graph[a].add(b)
    used = {}
    def augment(a,seen):
        for b in sorted(graph[a]):
            if b in seen:
                continue
            seen.add(b)
            if b not in used or augment(used[b],seen):
                used[b] = a
                return True
        return False
    for a in sorted(graph):
        augment(a,set())
    assert len(set(used.values()))==len(used)
    assert all((a,b) in edges for b,a in used.items())
    return len(used)


def flow(edges):
    # Residual graph with unit capacities.
    s,t = 's','t'
    g = defaultdict(set)
    for a,b in edges:
        g[s].add((0,a))
        g[0,a].add((1,b))
        g[1,b].add(t)
    n = 0
    while True:
        q = deque([s])
        parent = {s:None}
        while q and t not in parent:
            u = q.popleft()
            for v in g[u]:
                if v not in parent:
                    parent[v] = u
                    q.append(v)
        if t not in parent:
            return n
        v = t
        while v!=s:
            u = parent[v]
            g[u].remove(v)
            g[v].add(u)
            v = u
        n += 1


def stable(r):
    if len(r.gaps)<2:
        return None
    a,b = sorted(r.gaps[:2])
    if .030<=a<=b<=.300 and b<=1.2*a+1e-9:
        return (a+b)/2
    return None


def graphs(m,left,right,relabel):
    edges = [set() for _ in STAGES]
    n,linked = 0,0
    for rev,(here,there) in enumerate(((left,right),(right,left))):
        for b in here:
            q = stable(b)
            if q is None or (not relabel and b.focal!=1):
                continue
            n += 1
            matched = False
            for other in there:
                if (not relabel and other.focal!=0) or not m.similar(b,other,2):
                    continue
                pair = (other.line,b.line) if rev else (b.line,other.line)
                matched = True
                edges[0].add(pair)
                for x,y,rows,copies in ((b,other,here,there),(other,b,there,here)):
                    low,high = x.times[2]+q-.025-1e-9,x.times[2]+q-.005+1e-9
                    def near(t):
                        return x.times[2]<t and low<=t<=high
                    for a in rows:
                        if a.line==x.line:
                            continue
                        if near(a.start):
                            edges[1].add(pair)
                            if any(z.line!=y.line and m.similar(a,z,2) for z in copies):
                                edges[2].add(pair)
                        if any(near(t) for t in a.times):
                            edges[3].add(pair)
            linked += matched
    assert edges[2]<=edges[1]<=edges[3]<=edges[0]
    return tuple(edges),n,linked


def synthetic(m):
    from dataclasses import replace
    def row(i,tag,start,focal,gap=.1):
        return m.Row(i,tag,str(i),'role',focal,start,None,3,(gap,gap),
                     (start,start+gap,start+2*gap),(3.,)*4)
    b = row(2,'x',0.,1)
    d = row(3,'y',10.,0)
    early = row(4,'x',.21,0,.08)
    copy = row(5,'y',10.4,None,.08)
    pair = {(2,3)}
    for t in (.275,.295):
        f = row(6,'x',t,0,.08)
        a,_,_ = graphs(m,[b,early,f],[d,copy],False)
        assert a==(pair,pair,pair,pair)
    e,n,k = graphs(m,[b],[d],True)
    assert e[0]==pair and n==k==2 and not any(e[1:])
    other = replace(d,line=7)
    e,_,_ = graphs(m,[b,f],[d,other],False)
    assert len(e[1])==2 and flow(e[1])==matching(e[1])==1
    click = row(8,'x',.205,0,.08)
    e,_,_ = graphs(m,[b,click],[d],False)
    assert not e[1] and e[3]==pair
    a = {(1,3),(1,4),(2,3)}
    assert matching(a)==flow(a)==2


def main(folder,file):
    if not __debug__:
        raise ValueError('assertions required')
    m = prior.source(folder)
    synthetic(m)
    streams = m.read(file)
    print('synthetic checks passed')
    for relabel in (False,True):
        print('panel','free labels' if relabel else 'original B labels')
        print('date stable possible',' '.join(x+'_edges/matched' for x in STAGES))
        separate = independent.edges(file,relabel)
        cases = []
        for day,(x,y) in m.DATES.items():
            es,n,k = graphs(m,streams[x],streams[y],relabel)
            assert es==separate[day],day
            row = [n,k]
            for e in es:
                z = matching(e)
                assert z==flow(e)
                row.extend([len(e),z])
            cases.append(row)
            print(day,*row)
        total = [sum(col) for col in zip(*cases)]
        print('total',*total)
        if not relabel:
            assert total[:2]==[216,91]
        print('Decimal edges and flow agree')
        for i,name in enumerate(STAGES):
            j = 2*i+3
            nd = sum(r[j]>0 for r in cases)
            print('stage',name,'max pairs',total[j],'dates',nd,
                  'insufficient',total[j]<10 or nd<3)


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
