"""FL171. Optimize annotation-compatible tail extensions without estimating their prevalence."""
from bisect import bisect_right
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha1
from pathlib import Path
from types import ModuleType
import csv, io, sys


def setup(file,src):
    code = file.read_bytes().replace(b'\r\n',b'\n')
    assert sha1(b'blob '+str(len(code)).encode()+b'\0'+code).hexdigest()=='bd720bf91213bdd10351fc85f8fb8d4e1d60c317'
    p = ModuleType('checked')
    sys.modules[p.__name__] = p
    p.__file__ = __file__
    exec(compile(code,'check.py','exec'),p.__dict__)
    p.synthetic()
    cases,calls,wear,linked,gain = p.capture(src.resolve())
    assert p.fmt(gain)=='-1.18374'
    register = csv.DictReader(io.StringIO(p.pinned_file('tools/encounters.csv').decode()))
    views = [[u.split(':')[1] for u in r['views'].split() if u.startswith('S19A:')] for r in register]
    single = {tags[0] for tags in views if len(tags)==1}
    screened = [c for c in cases if c.tag!='061b' and not(c.tag=='106a' and c.reference+550>=30625000)
                and c.a not in linked and c.b not in linked]
    panels = {'all':cases,'screened':screened}
    for v,(n,k,obs) in zip(panels.values(),[(197,146,'-0.61587'),(92,66,'+1.72982')],strict=True):
        assert len(v)==n and Counter(c.status for c in v)=={'scored':k,'declared_end':n-k}
        assert p.fmt(p.tally(v)[0])==obs
    return p,panels,(calls,wear,linked,single)


def grid(p,cases,calls,wear,linked,single):
    pending = [c for c in cases if c.status=='declared_end']
    counts = Counter(c.b for c in pending)
    by_tag,marks = defaultdict(dict),defaultdict(list)
    for b,(scene,_,kind,t) in calls.items():
        marks[scene[0]].extend(t)
        if kind=='B':
            by_tag[scene[0]][b] = t
    for m in marks.values():
        m.sort()
    choices = {}
    for c in pending:
        if c.tag not in single or c.b in linked or counts[c.b]!=1:
            continue
        ref,who = c.reference,c.tag
        assert by_tag[who][c.b][-1]==ref
        other = [v for b,v in by_tag[who].items() if b!=c.b]
        if any(v[0]<=ref<=v[-1] for v in other):
            continue
        limit = min((t for v in other for t in v if t>ref),default=ref+553)
        times = marks[who]
        row = []
        for g in range(1,551):
            t = ref+g
            if (t+2>=limit or t<wear[who][0] or t>wear[who][1]
                    or (who=='106a' and t>=30625000)):
                continue
            i = bisect_right(times,t+2)
            if i and times[i-1]>=t-2:
                continue
            assert c.difference(g)==c.alternate_difference(g)
            row.append(g)
        if row:
            for g in (row[0],row[-1]):
                assert p.permitted(c,calls,wear,linked,single,counts,g)
            choices[c] = row
    # A later extension cannot collide with any earlier choice because the
    # later anchor is itself a listed wearer mark, hence an enforced stop.
    for a,ga in choices.items():
        for b in choices:
            if a.tag==b.tag and a!=b:
                assert a.b!=b.b and a.reference!=b.reference
                if a.reference<b.reference:
                    assert a.reference+max(ga)+2<b.reference
    return choices


def nested(cases,assignment):
    def avg(v):
        return sum(v,F(0))/len(v)
    groups = defaultdict(lambda:defaultdict(list))
    for c in cases:
        gap = assignment.get(c,c.gap)
        groups[c.group][c.b].append(F(c.alternate_difference(gap)) if gap is not None else F(0))
    return avg([avg([avg(v) for v in group.values()]) for group in groups.values()])


def extreme(p,cases,choices,sense):
    w = p.weights(cases)
    best = []
    for c,gs in choices.items():
        score,g = max(((sense*F(c.difference(g))*w[c],g) for g in gs),key=lambda x:(x[0],-x[1]))
        if score>0:
            best.append((score,c,g))
    return sorted(best,key=lambda item:(-item[0],item[1].b,item[1].j))


def show(p,label,cases,args):
    calls,wear,linked,single = args
    options = grid(p,cases,*args)
    start,lo,hi = p.tally(cases)
    assert start==nested(cases,{})
    print(label,'issued scored groups, admissible tails and grid gaps',len(cases),
          sum(c.status=='scored' for c in cases),len(set(c.group for c in cases)),
          len(options),sum(map(len,options.values())))
    print('observed and outer',p.fmt(start),p.fmt(lo),p.fmt(hi))
    for sense in (-1,1):
        bags = extreme(p,cases,options,sense)
        if sense==1:
            assert bags==p.ranked_completion(cases,*args)
        def result(bag):
            val = start+sense*sum((v[0] for v in bag),F(0))
            assert val==nested(cases,{c:g for _,c,g in bag})
            return val
        p.verify_completion(bags,calls,wear)
        endpoint = result(bags)
        assert lo<=endpoint<=hi
        print('minimum' if sense<0 else 'maximum',p.fmt(endpoint),'additions',len(bags))
        if sense*start>=0:
            continue
        k = next((k for k in range(1,len(bags)+1) if sense*result(bags[:k])>0),None)
        if k:
            p.verify_completion(bags[:k],calls,wear)
            print('strict reversal needs',k,'previous then attained',p.fmt(result(bags[:k-1])),
                  p.fmt(result(bags[:k])),'groups',*sorted(Counter(c.group for _,c,_ in bags[:k]).items()))
            if label=='all':
                assert k==3 and p.fmt(result(bags[:k]))=='+0.06424'
        else:
            print('strict reversal impossible')
        winners,necessary,one = [],[],[]
        for group in sorted(set(c.group for c in cases)):
            local = [a for a in bags if a[1].group==group]
            rest = [a for a in bags if a[1].group!=group]
            if sense*result(local)>0:
                winners.append(group)
            if sense*endpoint>0 and sense*result(rest)<=0:
                necessary.append(group)
            print('allow additions only here / everywhere else',group,p.fmt(result(local)),p.fmt(result(rest)))
            one.extend(local[:1])
        print('sufficient alone',winners,'necessary',necessary,'one per group',p.fmt(result(one)))
    print('independent weighted sums, joint endpoints and upper witness checked')


if __name__=='__main__':
    p,panels,args = setup(*map(Path,sys.argv[1:]))
    for name,cases in panels.items():
        show(p,name,cases,args)
