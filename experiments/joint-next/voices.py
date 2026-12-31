"""FL149. Attribute disagreements without changing any forecast."""
from collections import Counter,defaultdict
from contextlib import redirect_stdout
from itertools import combinations
import io
from math import fsum
from pathlib import Path
import sys
import tempfile
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parent))
import recency


def audited(source,retag,may,library):
    # Retain source cases, but only after computing each unmodified forecast.
    sys.path.append(str(library.resolve()))
    before = recency.record
    cases = {}

    def capture(s,k,group,p):
        result = before(s,k,group,p)
        if result.y is not None and result.last!=result.joined:
            cases[id(result)] = k
        return result

    with tempfile.TemporaryDirectory(dir=retag.resolve().parent) as tmp, \
            redirect_stdout(io.StringIO()),patch.object(recency,'record',capture):
        x,y = recency.rebuild_panels(source,retag,may,Path(tmp))
    with redirect_stdout(io.StringIO()) as buf:
        print('published A-B checks 454 and 74 passed')
        recency.study('S19A',x)
        recency.study('S04',y)
        print('prefix, direct and algebraic comparisons passed')
    assert buf.getvalue().splitlines()==Path(recency.__file__).with_suffix('.txt').read_text().splitlines()
    assert len(cases)==15
    return x,y,cases


def overlaps(seq,cutoff=None):
    def end(r):
        return max(t for t in r.clicks if cutoff is None or t<=cutoff)

    assert all(x.t<=y.t for x,y in zip(seq,seq[1:]))
    stops = {}
    crossed = []
    for i,row in enumerate(seq):
        if stops.get(row.focal,row.t-1)>=row.t:
            crossed.append(i)
        stops[row.focal] = max(stops.get(row.focal,row.t),end(row))
    pairs = {(i,j) for i,j in combinations(range(len(seq)),2)
             if seq[i].focal==seq[j].focal and end(seq[i])>=seq[j].t}
    assert sorted({j for i,j in pairs})==crossed
    return bool(pairs)


def local(x):
    if x.focal==1:
        return 'W'
    return x.voice if x.focal==0 and 'None' not in x.voice else None


def category(k,pooled):
    t = k.t+1
    seq = [x for x in k.home.codas if k.t<=x.t<=t]
    a,b = k.pair
    assert seq[0] is a and b in seq and seq[-1].focal==a.focal
    assert len(seq)>=3
    risk = overlaps(seq,t),overlaps(seq),overlaps([*seq,k.next])
    assert risk[0]<=risk[1]<=risk[2]
    if pooled:
        return len(seq),risk,'unresolved','unresolved',False
    seen = {local(x) for x in seq}
    credit = local(k.next)
    prefix = 'unresolved' if None in seen else 'two' if len(seen)==2 else 'more'
    nextrole = ('unresolved' if credit is None else 'opener' if credit==local(a)
                else 'joiner' if credit==local(b) else 'other active' if credit in seen
                else 'unresolved' if None in seen else 'new')
    return len(seq),risk,prefix,nextrole,local(a) is not None and local(seq[-1])==local(a)


def part(label,raw,cases):
    rows = [r for r in raw if r.y is not None]
    days = Counter(r.day for r in rows)
    blocks = defaultdict(set)
    for r in rows:
        blocks[r.group].add(r.day)
    def effect(r):
        return r.gains[0]/days[r.day]/len(blocks[r.group])/len(blocks)

    info = [(r,category(cases[id(r)],label=='S04')) for r in rows if r.joined!=r.last]
    total = recency.metrics(rows)[0]
    assert abs(fsum(effect(r) for r,_ in info)-total)<1e-12
    print(label,'scored',len(rows),'different',len(info),'total %.10f'%total)
    for d in sorted({r.day for r,_ in info}):
        keep = [v for r,v in info if r.day==d]
        print('day',d,'prefix sizes',sorted(Counter(v[0] for v in keep).items()),
              'overlap observed full with-next',*(sum(v[1][i] for v in keep) for i in range(3)))
        if label=='S19A':
            print('labels',sorted(Counter((v[2],v[3]) for v in keep).items()),
                  'opener same as latest',sum(v[4] for v in keep))
    groups = defaultdict(list)
    for r,(n,risk,prefix,out,same) in info:
        if label=='S19A' and prefix!='two':
            groups['nonpair'].append(r)
        elif label=='S19A' and out not in ('opener','joiner'):
            groups['other outcome'].append(r)
        elif risk[2]:
            groups['class overlap'].append(r)
        elif not r.strict:
            groups['other strict exclusion'].append(r)
        else:
            groups['survive'].append(r)
    subtotal = []
    for group in ('nonpair','other outcome','class overlap','other strict exclusion','survive'):
        items = groups[group]
        x = fsum(effect(r) for r in items)
        print('exclusive',group,len(items),'%.10f'%x)
        subtotal.append(x)
    assert abs(fsum(subtotal)-total)<1.e-12
    if label=='S19A':
        print('two prefix, then also pair outcome %.10f %.10f'%(fsum(subtotal[1:]),fsum(subtotal[2:])))
    survivors = groups['survive']
    print('retained group and direction counts',len({r.group for r in survivors}),
          len({r.joined for r in survivors}))


def main(*args):
    x,y,cases = audited(*args)
    part('S19A',x,cases)
    part('S04',y,cases)
    print('FL148 replay, overlap and fixed weight checks passed')


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
