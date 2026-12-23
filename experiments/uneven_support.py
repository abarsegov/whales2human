"""UR-02 | python -IB uneven_support.py S01_CSV"""
from collections import Counter,defaultdict
from pathlib import Path
from statistics import mean
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from uneven_context import TAGS,avg,data,rebuild


def fmt(*values):
    return ' '.join(f'{float(v):+.9f}' for v in values)


def calculate(t):
    rec = defaultdict(list)
    roles = defaultdict(list)
    def key(x):
        return (x.a.rec,x.a.role,x.b.role)
    for r in t:
        rec[r.a.rec].append(r)
        roles[key(r)].append(r)
    def donor(r,pool):
        full = [r.loss(q.a.u) for q in pool]
        rest = [r.loss(q.a.u) for q in pool if q.a.line!=r.a.line]
        assert len(rest)==len(pool)-1
        return mean(full),mean(rest) if rest else None
    results = {}
    terms = {}
    for r in t:
        observed = r.loss(r.a.u)
        wide,other = donor(r,rec[r.a.rec])
        narrow,distinct = donor(r,roles[key(r)])
        results[r] = (observed,r.loss(r.history),wide,narrow,other,distinct)
        if distinct is None:
            assert observed==narrow
            terms[r] = (wide-narrow,0,0)
        else:
            # Exact difference with no self-donation plus the change in how
            # frequently each control substitutes the observation for itself.
            contrast = other-distinct
            self_term = (observed-other)/len(rec[r.a.rec])-(observed-distinct)/len(roles[key(r)])
            terms[r] = (0,contrast,self_term)
        assert sum(terms[r])==wide-narrow
    wide,narrow = [avg(t,lambda r:results[r][j]) for j in [2,3]]
    assert [round(float(v),8) for v in [wide,narrow]]==[.02833672,.02623942]
    sep = [avg(t,lambda r:terms[r][j]) for j in range(3)]
    assert sum(sep)==wide-narrow
    print('check full mean REC roles gap',fmt(wide,narrow,wide-narrow))
    print('summary loss of support, different donors excluding self, self-weight',fmt(*sep))
    print('decision loss of support at least half',sep[0]*2>=wide-narrow,'share',fmt(sep[0]/(wide-narrow)))
    for d in TAGS:
        sub = [r for r in t if r.tag==d]
        contrib = [mean(terms[r][j] for r in sub)/len(TAGS) for j in range(3)]
        print('part',d,fmt(*contrib),'total',fmt(sum(contrib)))
    return {r:v for r,v in results.items() if v[-1] is not None}


def paired(m):
    by_day = defaultdict(list)
    for r,v in m.items():
        by_day[r.tag].append(v)
    def average(v):
        return tuple(mean(col) for col in zip(*v))
    per_day = {d:average(rows) for d,rows in by_day.items()}
    print('check columns actual history recording roles nonself_recording nonself_roles')
    for d,v in per_day.items():
        print('day',d,len(by_day[d]),fmt(*v))
    overall = average(per_day.values())
    print('summary balanced',len(m),len(by_day),fmt(*overall))
    print('summary pooled',fmt(*average(m.values())))
    wins = []
    for k in [1,5]:
        omitted = [mean(v[k]-v[0] for d,v in per_day.items() if d!=drop) for drop in per_day]
        delta = 1-overall[0]/overall[k]
        print('check benefit vs',k,'percent, minimum and maximum gain on deletion',fmt(100*delta,min(omitted),max(omitted)))
        wins.append(20*overall[0]<=19*overall[k] and min(omitted)>0)
    print('decision common subset','inconclusive' if len(m)<30 or len(by_day)<4 else 'pass' if all(wins) else 'fail')


if __name__=='__main__':
    paired(calculate(rebuild(data(Path(sys.argv[1])))))
