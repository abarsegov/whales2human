"""UR-03 | python -IB uneven_prior.py S01_CSV"""
from collections import Counter,defaultdict
from pathlib import Path
from statistics import mean,median
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from uneven_context import TAGS,data,forecasts,rebuild

BASES = ('history','recentB','latestA','medianA')


def fmt(seq):
    return ' '.join(f'{float(v):.8f}' for v in seq)


def prior_rows(recs,opening):
    seq = recs[opening.rec]
    counts = Counter(a.t for a in seq)
    return [a for a in seq if a.role==opening.role and a.third is not None and
            a.third<opening.t and counts[a.t]==1]


def losses(x,past):
    fallback = x.history
    v = [a.u for a in past]
    return tuple(x.loss(u) for u in (x.a.u,x.history,x.b1.u,
                                     v[-1] if v else fallback,median(v) if v else fallback))


def table(rows,label,show_days=False):
    if not rows:
        print('summary',label,'empty')
        return
    by = defaultdict(list)
    for tag,loss in rows:
        by[tag].append(loss)
    def reduce(seq):
        return tuple(mean(z) for z in zip(*seq))
    daily = {d:reduce(a) for d,a in by.items()}
    balanced = reduce(daily.values())
    print('summary',label,'rows days',len(rows),len(by),'current history recentB latestA medianA',fmt(balanced))
    if show_days:
        for d in TAGS:
            if d in daily:
                print('day',d,len(by[d]),fmt(daily[d]))
    if len(daily)<2:
        print('decision',label,'insufficient')
        return
    omit = []
    for d in daily:
        z = reduce(v for day,v in daily.items() if day!=d)
        omit.append(tuple(k-z[0] for k in z[1:]))
        print('omit',label,d,'absolute advantages',fmt(omit[-1]))
    passes = []
    for j,name in enumerate(BASES,1):
        wins = sum(v[0]<v[j] for _,v in rows)
        ties = sum(v[0]==v[j] for _,v in rows)
        pct = 100*(1-balanced[0]/balanced[j]) if balanced[j] else 0
        low = min(z[j-1] for z in omit)
        print('check',label,name,'wins ties',wins,ties,'gain% min_abs_deletion',fmt([pct,low]))
        passes.append(pct>=5 and low>0)
    print('decision',label,'insufficient' if len(rows)<30 or len(by)<4 else 'pass' if all(passes) else 'fail')


def run(recs):
    rebuild(recs)
    # No target is passed to the donor function when selecting earlier openings.
    pool = [(r,prior_rows(recs,r.a)) for r in forecasts(recs)]
    with_prior = []
    none = []
    for t,p in pool:
        if any(a.third>=t.a.t or a.role!=t.a.role or a.rec!=t.a.rec for a in p):
            raise ValueError('invalid previous A')
        if t.b is not None:
            (with_prior if p else none).append((t.tag,losses(t,p)))
    assert len(pool)==140 and len(with_prior)+len(none)==90
    print('support prior before outcome',sum(bool(p) for _,p in pool),'of 140')
    for d in TAGS:
        r = [(t,p) for t,p in pool if t.tag==d]
        print('coverage',d,'all prior returned-with-prior',len(r),sum(bool(p) for _,p in r),
              sum(bool(p) and t.b is not None for t,p in r))
    table(with_prior,'primary',True)
    table(with_prior+none,'fallback')
    table(none,'no-prior')


if __name__=='__main__':
    run(data(Path(sys.argv[1])))
