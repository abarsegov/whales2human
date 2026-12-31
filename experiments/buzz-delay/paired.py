"""FL137. The same logged event, two non-overlapping recipient minutes."""
from bisect import bisect_right
from collections import Counter,defaultdict
from itertools import permutations
from math import isfinite, isclose
from pathlib import Path
from statistics import mean
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import match
import stream
import gate


def reserve(issues):
    starts = []
    chosen = []
    for key in issues:
        now,later = key[0],key[0]+120
        if all(abs(t-u)>=60 for t in [now,later] for u in starts):
            chosen.append(key)
            starts.extend([now,later])
    starts.sort()
    assert all(u>=t+60 for t,u in zip(starts,starts[1:]))
    return chosen


def predict(rows,features,cut):
    candidates = []
    for t,x,change in rows:
        if t+60>cut or not isfinite(change):
            continue
        score = sum(abs(q-r) for q,r in zip(features,x))
        candidates.append((score,-t,change))
    keep = sorted(candidates)[:5]
    if len(keep)<5:
        return None
    value = mean(x[-1] for x in keep)
    assert abs(stream.comparison(rows,cut,features)-value)<1e-8
    return value,[-x[1] for x in keep]


def confirmed(a,g):
    t = a.t[bisect_right(a.t,g-13):bisect_right(a.t,g-5)].tolist()
    return {e for e in stream.arrival.ends(t) if e>g-10 and e>=a.history(g-5)
            and stream.arrival.risk(t,e,g-5)=='none'}


def build(tag,who):
    b = tag[who]
    full = stream.build(tag,who)
    early = full['cert'][1]
    keys = reserve(early)
    needed = set(keys)|{(g+120,name) for g,name in keys}
    panel = {}
    for name,a in tag.items():
        if who==name:
            continue
        pools = defaultdict(list)
        for g in stream.grid(a,b):
            x = stream.candidate(a,b,g)
            if x is None:
                continue
            group,features = x
            pool = pools[group]
            y = b.depth(g+60)-features[0]
            if (g,name) in needed:
                now = predict(pool,features,g)
                frozen = predict(pool,features,g-120)
                if now:
                    panel[g,name] = (group,y,now,frozen)
            pool.append((g,features,y))
    return full,keys,panel


def delta(e,l):
    d = e-l
    other = (e**2-(e-2)**2-l**2+(l-2)**2)/4
    assert abs(d-other)<1e-7
    return d


def compare(tag,who):
    original,keys,available = build(tag,who)
    early = original['cert'][1]
    flow = {name+'>'+who[-1]:Counter() for name in tag if name!=who}
    for g,name in early:
        flow[name+'>'+who[-1]]['issued'] += 1
    records = []
    for g,name in keys:
        a = tag[name]
        d = name+'>'+who[-1]
        n = flow[d]
        n['reserved'] += 1
        group,y,(p,_),_ = available[g,name]
        e = confirmed(a,g)
        assert e
        if (g+120,name) not in available:
            continue
        n['supported'] += 1
        gp,z,(q,times),frozen = available[g+120,name]
        if group[:2]!=gp[:2]:
            continue
        n['histories'] += 1
        if group[2]!=gp[2]:
            continue
        n['order'] += 1
        later = {u for u in a.events if (g+120)-130<u<=(g+120)-125 and u>=gp[0]}
        assert e<=later
        if not (isfinite(y) and isfinite(z)):
            continue
        n['scored'] += 1
        side = group[2]
        first,third = (y-p)*side,(z-q)*side
        assert isclose(early[g,name].error,first,abs_tol=1e-8)
        move = (y-z)*side
        expected = (p-q)*side
        assert abs(delta(first,third)-(move-expected))<1e-8
        v = [d,(who,group[1]),first-third,move,expected]
        if frozen is not None:
            n['common'] += 1
            f,old = frozen
            assert all(t+60<=g for t in old)
            n['recent'] += int(any(t+60>g for t in times))
            n['overlap'] += int(any(t<g+60 and t+60>g for t in times))
            check = delta(first,(z-f)*side)
            alt = (p-f)*side
            assert abs(check-(move-alt))<1e-8
            v += [check,alt]
        records.append(v)
    return original,flow,records


FIELDS = 'issued reserved supported histories order scored common recent overlap'.split()


def values(rows,index):
    avg = mean(r[index] for r in rows)
    groups = sorted({r[1] for r in rows})
    if len(groups)<2:
        return [avg,float("nan"),float("nan")]
    omit = [mean(r[index] for r in rows if r[1]!=g) for g in groups]
    return [avg,min(omit),max(omit)]


def report(name,n,rows):
    common = [r for r in rows if len(r)==7]
    assert n['scored']==len(rows) and n['common']==len(common)
    print('flow',name,*(n[k] for k in FIELDS))
    for label,v in [('normal',rows),('both',common)]:
        if not v:
            print(label,name,'unsupported')
            continue
        groups = len({r[1] for r in v})
        nums = values(v,2)+[mean(r[j] for r in v) for j in (3,4)]
        if label=='both':
            nums.extend(values(v,5)+[mean(r[6] for r in v)])
        print(label,name,len(v),groups,*('%+.5f'%x for x in nums))


def main(path):
    orig = {}
    print('flow',*FIELDS)
    print('n histories normal, omit min max, motion, normal prediction,',
          'then frozen contrast, omit min max, frozen prediction')
    for tag in stream.read(path):
        allrows = []
        total = Counter()
        for who in tag:
            orig[who],flow,records = compare(tag,who)
            for name,c in flow.items():
                report(name,c,[r for r in records if r[0]==name])
                total.update(c)
            allrows.extend(records)
        report(next(iter(tag))[:3],total,allrows)
    stream.verify(orig)
    print('verified same ends, separate minutes, predictions, loss and motion identities')


if __name__=='__main__':
    main(Path(sys.argv[1]))
