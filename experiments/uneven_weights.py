"""UR-04 | python -IB uneven_weights.py S01_CSV"""
from collections import Counter,defaultdict
from fractions import Fraction as Q
from pathlib import Path
from statistics import mean,median
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from uneven_prior import data,rebuild,prior_rows,losses,fmt


def sample(recs):
    results = {}
    for r in rebuild(recs):
        prior = prior_rows(recs,r.a)
        if not prior:
            continue
        seq = recs[r.a.rec]
        counts = Counter(z.t for z in seq)
        pool = [z for z in seq if z.role>0 and z.third is not None and z.third<r.a.t and counts[z.t]==1]
        assert set(prior).issubset(pool) and r.b0 in pool and r.b1 in pool
        now,hist,_,last,typical = losses(r,prior)
        results[r] = (now,typical,r.loss(median(z.u for z in pool)),last,hist)
    assert len(results)==75
    return results


def combine(obs,kind='day',cap=1):
    def average(z):
        return tuple(mean(x) for x in zip(*z))
    days = defaultdict(list)
    groups = defaultdict(list)
    for r,row in obs.items():
        tag = r.tag if kind!='pooled' else 'all'
        key = r.a.rec if kind=='rec' else 'any'
        groups[tag,key].append(tuple(min(z,cap) for z in row))
    for (d,_),g in groups.items():
        days[d].append(average(g))
    return average(average(v) for v in days.values())


def contrasts(scores):
    return scores[0]-scores[1],scores[2]-scores[1]


def run(results):
    counts = Counter(r.tag for r in results)
    many = {r:v for r,v in results.items() if counts[r.tag]>1}
    assert len(many)==72 and len({r.tag for r in many})==4
    outcomes = []
    def test(label,g,kind='day',cap=1):
        z = combine(g,kind,cap)
        diff = contrasts(z)
        outcomes.append(min(diff)>0)
        print('summary',label,fmt(z),'advantages',fmt(diff))
        return diff
    print('check columns actual priorMedianA priorMedianAll latestA history')
    base = test('equal-day',results)
    test('pooled',results,'pooled')
    test('within-day-recording',results,'rec')
    large = test('multiple-only',many)
    single = sum(v[0]-v[1] for r,v in results.items() if counts[r.tag]==1)/7
    assert base[0]==single+4*large[0]/7
    print('check singleton contribution share',fmt((single,single/base[0])))
    for d in sorted({r.tag for r in many}):
        test('multiple-omit-'+d,{r:v for r,v in many.items() if r.tag!=d})
    for cap in (Q(1,20),Q(1,40)):
        test('cap-'+str(float(cap)),results,cap=cap)
        test('multiple-cap-'+str(float(cap)),many,cap=cap)
    paired = [v[0]-v[1] for v in results.values()]
    changes = [contrasts(combine({r:v for r,v in results.items() if r!=omit}))[0] for omit in results]
    print('check paired median, omit-return min max',fmt([median(paired),min(changes),max(changes)]),
          'nonpositive deletions',sum(z<=0 for z in changes))
    print('decision all required contrasts positive',all(outcomes))


if __name__=='__main__':
    run(sample(data(Path(sys.argv[1]))))
