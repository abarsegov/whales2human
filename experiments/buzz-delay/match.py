"""FL136. Match delayed vs unmarked opportunities before opening their scores."""
from collections import defaultdict
from dataclasses import dataclass
from itertools import permutations
from math import isfinite,isclose,inf
from pathlib import Path
from statistics import mean,median
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'hunt-transfer'))
import gate
import stream


@dataclass(frozen=True)
class Tick:
    g: float
    name: str
    stratum: tuple
    features: tuple
    late: bool

    @property
    def key(self):
        return self.g,self.name

    @property
    def h(self):
        return self.stratum[1]


def design(tag,who,reference):
    b = tag[who]
    index = {x.row.key:x for x in reference}
    assert len(index)==len(reference)
    records = []
    for name,a in tag.items():
        if who==name:
            continue
        history = defaultdict(list)
        for g in stream.grid(a,b):
            x = stream.candidate(a,b,g)
            if x is None:
                continue
            group,features = x
            previous = history[group]
            usable = [(u,f,b.depth(u+60)-f[0]) for u,f in previous if u+60<=g]
            previous.append((g,features))
            if (g,name) not in index:
                assert sum(isfinite(y) for u,f,y in usable)<5
                continue
            r = index[g,name]
            prediction = stream.comparison(usable,g,features)
            assert prediction is not None and r.row.h==group[1]
            stratum = (*group,int((g-group[1])//300),r.immediate)
            records.append(Tick(g,name,stratum,(*features,prediction),r.late))
    assert {x.key for x in records}==set(index)
    return sorted(records,key=lambda x:x.key)


def select(ticks):
    chosen = []
    for x in ticks:
        if x.late and (not chosen or x.g-chosen[-1].g>=60):
            chosen.append(x)
    return chosen


def metric(x,y):
    return sum(abs(a-b) for a,b in zip(x.features,y.features))


def match(ticks,chosen):
    pools = defaultdict(list)
    for x in ticks:
        if not x.late:
            pools[x.name,x.stratum].append(x)
    used = [x.g for x in chosen]
    entries = []
    for x in chosen:
        group = pools[x.name,x.stratum]
        clean = [y for y in group if all(abs(y.g-u.g)>=60 for u in chosen)]
        available = [y for y in clean if all(abs(y.g-t)>=60 for t in used)]
        y = min(available,key=lambda y:(metric(x,y),abs(y.g-x.g),y.g),default=None)
        entries.append((x,y,bool(group),bool(clean),len(available)))
        if y:
            used.append(y.g)
    return entries


def check(tag,who,ticks,entries,official):
    # Compare independently against interval intersections, direct features
    # and the original delayed alarm ledger.
    assert [x.key for x,*_ in entries]==list(official)
    ordered = sorted([x.g for x,*_ in entries]+[y.g for x,y,*_ in entries if y])
    assert all(a+60<=b for a,b in zip(ordered,ordered[1:]))
    b = tag[who]
    for x,y,*_ in entries:
        assert x.late
        if not y:
            continue
        assert x.name==y.name and not y.late
        a = tag[x.name]
        for v in (x,y):
            g = v.g
            assert v.stratum[:2]==(a.history(g-5),b.history(g))
            assert v.stratum[2]==(1 if a.depth(g-5)>b.depth(g) else -1)
            assert v.stratum[3]==b.active(g)
            assert v.stratum[4]==int((g-b.history(g))//300)
            assert v.stratum[5]==bool(stream.prefix_rule(a,g)[1])
            assert v.late==any(g-130<e<=g-125 and e>=v.stratum[0] for e in a.events)
        assert x.stratum==y.stratum


def score(b,index,v):
    if v is None:
        return None
    moved = b.depth(v.g+60)-v.features[0]
    error = (moved-v.features[-1])*v.stratum[2]
    old = index[v.key]
    if not isfinite(error):
        assert not isfinite(old)
        return None
    assert isclose(error,old,abs_tol=1e-8)
    return error


def calculate(tag,who):
    reference = list(gate.all_times(tag,who))
    original = stream.build(tag,who)
    gate.confirm(reference,original)
    ticks = design(tag,who,reference)
    chosen = select(ticks)
    entries = match(ticks,chosen)
    check(tag,who,ticks,entries,original['late'][1])
    index = {x.row.key:x.row.error for x in reference}
    scores = []
    for x,y,exact,clean,n in entries:
        a,b = score(tag[who],index,x),score(tag[who],index,y)
        diff = None
        if a is not None and b is not None:
            diff = a-b
            other = ((a*a-(a-2)**2)-(b*b-(b-2)**2))/4
            assert abs(diff-other)<1e-8
        scores.append((x.name+'>'+who[-1],(who,x.h),exact,clean,n,
                       None if y is None else metric(x,y),a,b,diff))
    return original,scores


def show(label,scores):
    dist = [s[5] for s in scores if s[5] is not None]
    obs = [(s[1],s[-1]) for s in scores if s[-1] is not None]
    groups = sorted({h for h,v in obs})
    values = [v for h,v in obs]
    print('flow',label,len(scores),sum(s[2] for s in scores),sum(s[3] for s in scores),
          len(dist),sum(s[6] is not None for s in scores if s[5] is not None),
          len(values),len(groups),
          'median/max L1',*(('%.3f'%x for x in (median(dist),max(dist))) if dist else ['NA']))
    if not obs:
        print('effect',label,'unsupported')
        return
    leave = [mean(v for k,v in obs if k!=h) for h in groups] if len(groups)>1 else []
    print('effect',label,sum(x<0 for x in values),sum(x==0 for x in values),sum(x>0 for x in values),
          'mean median','%+.6f'%mean(values),'%+.6f'%median(values),'omit',
          *(('%+.6f'%x for x in (min(leave),max(leave))) if leave else ['NA']),
          'pass',bool(leave) and mean(values)<0,'robust',bool(leave) and max(leave)<0)


def main(path):
    originals = {}
    print('issues exact clear_of_all_issues paired paired_with_case_depth complete histories')
    for tag in stream.read(path):
        all_scores = []
        for who in tag:
            originals[who],scores = calculate(tag,who)
            all_scores.extend(scores)
        for a,b in permutations(tag,2):
            label = a+'>'+b[-1]
            show(label,[s for s in all_scores if s[0]==label])
        show(next(iter(tag))[:3],all_scores)
    stream.verify(originals)
    print('confirmed schedules and matching constraints, projected and squared contrasts agree')


if __name__=='__main__':
    main(Path(sys.argv[1]))
