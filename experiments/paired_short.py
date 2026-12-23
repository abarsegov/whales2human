"""PO-02 | python -IB paired_short.py S19A_CSV"""
from collections import defaultdict
from fractions import Fraction as F
from pathlib import Path
from statistics import mean
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from paired_offset import cohort,read,rows

SEEN = {'2014-119','2015-090','2015-091'}


def avg(values):
    return tuple(mean(z) for z in zip(*values))


def report(values):
    return ' '.join(f'{float(v):.6f}' for v in values)


def choices(x):
    return x,2*x,F(3),x+F(3,2)


def table(pools,mode):
    days = defaultdict(list)
    both = 0
    for links in pools.values():
        for pair in links:
            errors = []
            for k,p in enumerate(zip(*(c.pulses for c in pair)),1):
                if None in p or (mode!='all' and k%2!=int(mode=='odd')):
                    continue
                both += int(max(p)<2)
                for x,y in (p,p[::-1]):
                    if x<2:
                        errors.append(tuple(abs(y-z) for z in choices(x)))
            if errors:
                days[pair[0].date].append((len(errors),avg(errors)))
    return days,both


def summarize(days,other):
    block = {d:avg(v for n,v in a) for d,a in days.items() if not (other and d in SEEN)}
    label = 'other' if other else 'full'
    if not block:
        print('summary',label,'no affected links')
        return
    targets = sum(len(days[d]) for d in block)
    preds = sum(n for d in block for n,_ in days[d])
    loss = avg(block.values())
    print('summary',label,'dates links forecasts',len(block),targets,preds,'MAE',report(loss))
    reduced = []
    if len(block)>1:
        for day in sorted(block):
            z = avg(v for d,v in block.items() if d!=day)
            reduced.append(z)
        print('exclude one date',label,'min',report(map(min,zip(*reduced))),'max',report(map(max,zip(*reduced))))
    def advantage(q):
        return min(q[0],q[2],q[3])-q[1]
    ok = advantage(loss)>=F(1,20) and all(advantage(q)>0 for q in reduced)
    if other:
        print('decision','inconclusive' if targets<12 or len(block)<3 else 'pass' if ok else 'fail')


def run(tags):
    seen = set()
    print('check error columns unchanged double replace3 add1.50')
    for ms in [2,1]:
        selected,pools = cohort(tags,ms)
        assert sum(map(len,pools.values()))=={2:305,1:313}[ms]
        for _,test,(idx,lo,odd,even),base in selected:
            key = rows(test[idx])
            if key in seen:
                continue
            seen.add(key)
            def changed(x):
                return 2*x if x<2 else x
            error = mean(abs(changed(p[lo])-p[1-lo]) for p in even)
            print('case',*key,'trigger',sum(p[lo]<2 for p in even),'of',len(even),
                  'raw double selective',report([base[0],base[1],error]))
        for mode in ['even','all','odd']:
            days,both = table(pools,mode)
            print('tolerance',ms,mode,'both short indices',both)
            for d,seq in sorted(days.items()):
                print('day',d,'links',len(seq),'forecasts',sum(n for n,_ in seq),report(avg(v for _,v in seq)))
            summarize(days,False)
            summarize(days,True)


if __name__=='__main__':
    run(read(Path(sys.argv[1])))
