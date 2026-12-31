"""FL148. When can discouraging the joiner differ from discouraging the last role?"""
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from decimal import Decimal as D
import io
from math import fsum, log2
from pathlib import Path
from statistics import mean
import sys
import tempfile
from typing import NamedTuple

sys.path.insert(0,str(Path(__file__).resolve().parent))
from joining import acquire
from forecast import check_prefix
from wearers import register,refit
from repairs import tables,rebuild,run_world,key
from cutoff import independent
from bouts import transform
from may import load_may,assess,scores


class Record(NamedTuple):
    day: str
    group: tuple
    joined: int
    last: int
    y: int
    strict: bool
    gains: tuple


def penalize(p,role):
    return p/(2-p) if role else 2*p/(1+p)


def score(p,j,l,y):
    assert 0<p<1 and j in (0,1) and l in (0,1) and y in (0,1)
    q,r = penalize(p,j),penalize(p,l)
    def loss(t):
        return -log2(t if y else 1-t)
    g = loss(r)-loss(q)
    # Changing one class's odds multiplies its mass by 1/2 before normalization.
    def gain(c):
        return -int(c==y)-log2(1-(p if c else 1-p)/2)
    assert abs(g-(gain(j)-gain(l)))<1e-10
    assert (q==r)==(j==l)
    assert abs((r-y)**2-(q-y)**2-(r-q)*(r+q-2*y))<1e-12
    return g,loss(p)-loss(q),loss(p)-loss(r),(r-y)**2-(q-y)**2


def record(s,k,group,p):
    t = k.t+1
    prefix = [m for m in k.home.codas if m.t<=t]
    a,b = k.pair
    assert a in prefix and b in prefix and a.focal!=b.focal
    latest = prefix[-1]
    assert latest.focal is not None
    assert latest is max((m for m in k.home.codas if m.t<=t and m.focal is not None),
                         key=lambda m:(m.t,m.line))
    j,l = 1-b.focal,1-latest.focal
    assert j==int(k.cue>0)
    assert check_prefix(s,k)==(k.run,k.cue)
    if k.y is None:
        return Record(k.date,group,j,l,None,False,())
    after = [m for m in k.home.codas if t<m.t<=t+15]
    assert after[0] is k.next and 1-k.next.focal==k.y
    def tied(x,rows):
        return any(m.focal!=x.focal and abs(m.t-x.t)<=D('.010') for m in rows)
    copy = latest not in (a,b) and any(s.is_copy(latest,m,t) for m in (a,b))
    strict = not (copy or tied(latest,prefix) or tied(k.next,after)
                  or any(m.disputed for m in (a,b,latest,k.next)))
    return Record(k.date,group,j,l,k.y,strict,score(p,j,l,k.y))


def rebuild_panels(source,retag,may,root):
    up = acquire(source)
    groups = register(up)
    raw = transform(tables(retag,root)['both'])['both']
    s,study = rebuild(up,root,raw,'attached')
    ledger,_ = run_world(s,study,groups)
    controls = independent(ledger,ledger,groups,'A','B')
    assert len(ledger)==454 and len(controls)==6 and round(mean(controls.values()),8)==.02099181
    # Keep the unpooled voices in the S19A study.
    st,again = rebuild(up,root,raw,'attached')
    pooled = st.Study(again.codas,one_clock=True)
    predict,_ = refit(st,pooled,groups,set())
    parent,clips = load_may(up,root,may)
    entries = assess(parent,clips,predict)
    scored = [r for r in entries if r[2]['nominal']!=(None,)]
    assert len(entries)==76 and len(scored)==74 and round(scores(scored)[0],8)==.01539816
    primary = []
    for k in study.pairs_all:
        if k.date=='103':
            continue
        p = ledger[key(k)][1]['A'] if k.y is not None else None
        primary.append(record(s,k,tuple(sorted(groups[k.date])),p))
    ps = {(r[3],r[4]):r[1]['A'] for r in entries}
    transfer = []
    for clip,marks in sorted(clips.items()):
        rec = parent.Recording(marks)
        for k in parent.who_joined(rec,Counter()):
            transfer.append(record(parent,k,(k.date,),ps[clip,k.line]))
    assert sum(r.y is not None for r in primary)==454 and len(transfer)==76
    return primary,transfer


def metrics(rows):
    days = defaultdict(list)
    for r in rows:
        days[r.group,r.day].append(r.gains)
    blocks = defaultdict(list)
    for (g,d),v in days.items():
        blocks[g].append(tuple(map(mean,zip(*v))))
    assert blocks
    gains = [tuple(map(mean,zip(*x))) for x in blocks.values()]
    values = tuple(map(mean,zip(*gains)))
    assert abs(values[0]-values[1]+values[2])<1e-10
    return values


def show(name,rows):
    diff = [r for r in rows if r.last!=r.joined]
    n = sum(r.joined==0 for r in diff)
    print(name,len(rows),'different W C',n,len(diff)-n,'next joiner',sum(r.y==r.joined for r in diff),
          'gains',*('%.9f'%v for v in metrics(rows)))


def study(label,allrows):
    print(label,'eligible scored, disagree all scored')
    for day in sorted({r.day for r in allrows}):
        v = [r for r in allrows if r.day==day]
        u = [r for r in v if r.y is not None]
        print(day,len(v),len(u),sum(r.joined!=r.last for r in v),sum(r.joined!=r.last for r in u))
    print('gains in order, J vs L bits, J vs A bits, L vs A bits, J vs L Brier')
    for test in (False,True):
        rows = [r for r in allrows if r.y is not None and (not test or r.strict)]
        name = 'strict' if test else 'primary'
        show(name,rows)
        for d in sorted({r.day for r in rows}):
            show(d,[r for r in rows if r.day==d])
        diff = [i for i,r in enumerate(rows) if r.last!=r.joined]
        affected = {rows[i].group for i in diff}
        roles = {rows[i].joined for i in diff}
        allgroups = sorted({r.group for r in rows})
        deletions = [metrics([r for r in rows if r.group!=b])[0] for b in allgroups]
        support = len(affected)>=(3 if label=='S19A' else 2) and len(roles)==2
        passed = support and metrics(rows)[0]>=.005 and min(deletions)>0
        print('groups total contributing',len(allgroups),len(affected),'directions',len(roles),
              'support',support,'group deletion %.9f %.9f'%(min(deletions),max(deletions)),
              'passes',passed)
        if label=='S19A':
            show('drop 078',[r for r in rows if r.day!='078'])
        single = [metrics(rows[:i]+rows[i+1:])[0] for i in diff]
        if single:
            print('single removals',len(single),'%.9f %.9f'%(min(single),max(single)),
                  'nonpositive',sum(v<=0 for v in single),'remaining discordances',len(diff)-1)
        else:
            print('no discordance')


def main(source,retag,may,library):
    sys.path.append(str(library.resolve()))
    with tempfile.TemporaryDirectory(dir=retag.resolve().parent) as tmp, redirect_stdout(io.StringIO()):
        x,y = rebuild_panels(source,retag,may,Path(tmp))
    print('published A-B checks 454 and 74 passed')
    study('S19A',x)
    study('S04',y)
    print('prefix, direct and algebraic comparisons passed')


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
