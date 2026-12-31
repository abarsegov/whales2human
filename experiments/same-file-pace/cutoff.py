"""FL179. Keep original targets and identify what depends on a printed train end."""
from collections import Counter,defaultdict
from decimal import Decimal as D
from pathlib import Path
from statistics import fmean
import math,random,sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from bench import read,fits,align,git,alternate
from compare import report


def integrity():
    detect = git('experiments/pace-hours-canada/rock250.py','2b24e6049099bf7e1b123fcc4e7d3a74410ec46e')
    export = git('experiments/pace-hours-canada/score.py','f5b473c032705d0298e1c0e4404f7141b755866a4')
    assert b'FS=250000' in detect and b't[c[0]],t[c[-1]]' in detect and b'q*125/FS' in detect
    assert b'f"{r[1]:.1f}"' in export


def fmt(values):
    return [f'{x:.6f}' for x in values]


def gains(p,rows):
    return [100*x for x in p.effects(p.total(rows))]


def show(p,name,rows):
    if not rows:
        print(name,0)
        return
    g = gains(p,rows)
    mae = [1000*fmean(abs(math.exp(r[k])-math.exp(r['y'])) for r in rows) for k in p.NAMES]
    print(name,len(rows),len({r['B'] for r in rows}),*fmt(g+mae))
    return g


def bounds(p,rows,width):
    which = defaultdict(list)
    for r in rows:
        which[r['week']//width].append(r)
    blocks = [p.total(which[n]) for n in sorted(which)]
    rng = random.Random(4020)
    draws = [p.effects([sum(col) for col in zip(*rng.choices(blocks,k=len(blocks)))]) for _ in range(20000)]
    limits = [[100*line[k] for k in (499,19499)] for line in map(sorted,zip(*draws))]
    print('intervals days and blocks',width*7,len(blocks),*fmt(limits[0]+limits[1]))
    return all(pair[0]>0 for pair in limits)


def score(p,rows,train):
    out = [dict(r) for r in rows]
    for j,name in enumerate(p.NAMES):
        intercept,beta = p.fit(train,j)
        for r in out:
            r[name] = intercept+p.dot(beta,r['x'][j])
        np.testing.assert_allclose([r[name] for r in out],alternate(train,out,j),rtol=0,atol=1e-10)
    return out


def main():
    integrity()
    raw,p,roster = read()
    q = fits(p,roster)
    matched = align(raw,roster,q)
    for part in ('fit','test'):
        rows = roster[part]
        for r in rows:
            r['last'] = D(raw[r['A']]['end'])
        for label,group in [('issued',rows),('measured',[r for r in rows if r['B']])]:
            c = Counter('before' if r['last']<64 else 'at' if r['last']==64 else 'after' for r in group)
            print(part,label,'before at after',c['before'],c['at'],c['after'])
    train,test = ([r for r in roster[part] if r['B']] for part in ('fit','test'))
    print('all trains end +0.05 <65',all(D(x['end'])+D('.05')<65 for x in raw.values()))
    print('minimum seconds to B from 65, train and test',*(min(r['lag'] for r in items)-65 for items in (train,test)))
    print('panel n unique_B H-P R-Q percent, MAE ms H P R Q')
    for name,rule in [('strict',lambda t:t<64),('inclusive',lambda t:t<=64)]:
        newtrain = [r for r in train if rule(r['last'])]
        subset = [r for r in test if rule(r['last'])]
        print('measured fit',name,len(newtrain))
        show(p,name+' frozen',subset)
        show(p,name+' excluded frozen',[r for r in test if not rule(r['last'])])
        out = score(p,subset,newtrain)
        g = show(p,name+' refit',out)
        if name=='strict':
            ci = [bounds(p,out,w) for w in (1,4)]
            first = {}
            for r in sorted(out,key=lambda r:r['issue']):
                first.setdefault(r['B'],r)
            one = show(p,'strict first',list(first.values()))
            omitted = [gains(p,[r for r in out if r['station']!=station]) for station in p.STATIONS]
            floor = [min(col) for col in zip(*omitted)]
            print('omit one station minima',*fmt(floor))
            print('strict decision survives',min(g)>=1 and all(ci) and min(one+floor)>0)
    print('same-file strict as in compare.txt')
    report('both_before_64',[r for r in matched if r['last']<64 and D(raw[r['C']]['end'])<64])
    print('extractor pins and both refits verified')


if __name__=='__main__':
    main()
