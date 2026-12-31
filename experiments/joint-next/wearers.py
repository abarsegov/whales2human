"""FL95. Hold out all dates connected by registered tag wearers, including transitively."""
from collections import defaultdict
from math import fsum
from pathlib import Path
from statistics import mean
import sys
import types

sys.path.insert(0,str(Path(__file__).resolve().parent))
from joining import blob, load_dataset
from forecast import (HELD, bounds, check_prefix, endpoint, enumerate_check, fmt,
                      inputs, intercept, report, weights)

UNKNOWN = {'103'}


def register(up):
    code = up.pinned('tools/wearer-splits/splits.py')
    assert blob(code)=='b41b367382dd860cba856e12314a72dfa4bb2652'
    masks = types.ModuleType('split_checker')
    exec(compile(code,'splits.py','exec'),masks.__dict__)
    assert masks.REV=='3fcfdcb75210e1d5fd1cd55ac50d1471906e92b9'
    dates,names,scopes = masks.inventory(masks.snapshot())
    tags = scopes['register']
    result = masks.partitions(tags,names,dates)
    assert len(dates)==14 and len(tags)==27 and result['preserving']==126
    bydate = {d:frozenset(group) for group in result['blocks'] for d in group}
    edges = defaultdict(set)
    for wearer,deployments in names.items():
        here = {t[:3] for t in deployments}
        assert deployments<=tags
        for day in here:
            edges[day].update(here)
    for d in dates:
        reached,queue = {d},[d]
        while queue:
            for key in sorted(edges[queue.pop()]-reached):
                reached.add(key)
                queue.append(key)
        assert bydate[d]==reached
    assert bydate['103']==UNKNOWN
    print('14 registered days, 27 deployments, 7 blocks, traversal agrees')
    return bydate


def label(group):
    return '+'.join(sorted(group))


def refit(s,study,bydate,test):
    skip = UNKNOWN.union(*(bydate[d] for d in test))
    allowed = set(study.dates)-skip
    cases = [k for k in study.pairs if k.date in allowed]
    assert len({bydate[k.date] for k in cases})>=2
    assert allowed.isdisjoint(skip)
    # pass complete exclusion keys to Study.clocks even for unscored days
    out = study.clocks(*sorted(skip))
    offsets = []
    for k in cases:
        more = skip.union(bydate[k.date])
        assert k.date in more
        fitted = study.clocks(*sorted(more))
        offsets.append((1,k.y,k.cue,s.logit(fitted.race(k.run))))
    for excluded in study.cache:
        if not skip<=excluded:
            continue
        assert not any((bydate[d]-excluded)&set(study.dates) for d in excluded)
    a = intercept(s,offsets)
    b,g = s.fit(offsets)
    order = {}
    for c in (-.5,.5):
        arm = [r for r in offsets if r[2]==c]
        assert abs(b+g*c-intercept(s,arm))<1e-10
        order[c] = mean(r[1] for r in arm)
    rate = mean(r[1] for r in offsets)
    def predict(run,cue):
        o = s.logit(out.race(run))
        return dict(A=s.expit(o+a),B=s.expit(o+b+g*cue),order=order[cue],rate=rate)
    print('hold',label(test),'omit',label(skip),'train days',len(allowed),
          'scored',len(cases),'order coefficient %+.8f'%g)
    return predict,g


def primary(up,s,study,panel,data,bydate,features):
    predict,g = refit(s,study,bydate,HELD)
    byline = {k.line:k for k in study.pairs}
    rows = []
    for c in panel:
        k = byline[c['line']]
        assert k.date in HELD and (k.date,k.y,k.cue,k.next.line)==(
            c['date'],c['y'],c['cue'],c['reference_next'])
        rows.append((k.date,predict(*features[k.line]),endpoint(up,data,c)))
    enumerate_check(rows)
    report('paired',rows)
    lows = []
    blocks = sorted({bydate[d] for d in HELD},key=label)
    for days in blocks:
        part = [r for r in rows if r[0] in days]
        strict = bounds(part,'strict')
        lows.append(strict[0])
        print('paired part',label(days),'n',len(part),'ref %+.8f'%bounds(part,'ref')[0],
              'strict',fmt(strict))
    print('paired test blocks',len(blocks),'pass',
          g<0 and bounds(rows,'strict')[0]>=.005 and min(lows)>0)


def secondary(s,study,bydate,features):
    groups = sorted(set(bydate.values())-{frozenset(UNKNOWN)},key=label)
    allrows,seen,stats = [],set(),[]
    for block in groups:
        cases = [k for k in study.pairs if k.date in block]
        if not cases:
            print('no scored cases',label(block))
            continue
        predict,g = refit(s,study,bydate,block)
        rows = []
        for k in cases:
            assert k.line not in seen
            seen.add(k.line)
            rows.append((k.date,predict(*features[k.line]),dict(ref=(k.y,))))
        allrows.extend(rows)
        w = weights(rows)
        losses = {m:fsum(v*(p[m]-y['ref'][0])**2 for v,(d,p,y) in zip(w,rows))
                  for m in ('rate','order','A','B')}
        gain = losses['A']-losses['B']
        assert abs(gain-bounds(rows,'ref')[0])<1e-12
        stats.append(losses)
        print('block',label(block),'scored dates',len({r[0] for r in rows}),
              'n',len(rows),*(m+' %.8f'%l for m,l in losses.items()),'gain %+.8f'%gain)
    assert seen=={k.line for k in study.pairs if k.date not in UNKNOWN}
    assert len(stats)>=2
    gains = [r['A']-r['B'] for r in stats]
    deleted = [mean(gains[:i]+gains[i+1:]) for i in range(len(stats))]
    positives = sum(g>0 for g in gains)
    print('known scored',len(allrows),'unknown scored',len(study.pairs)-len(allrows))
    print('mean losses',*(m+' %.8f'%mean(t[m] for t in stats) for m in stats[0]))
    print('equal block gain %+.8f'%mean(gains),'pooled %+.8f'%bounds(allrows,'ref',pooled=True)[0],
          'positive',positives,'of',len(stats),'deletion range',fmt((min(deleted),max(deleted))))
    print('reference descriptive criterion',
          mean(gains)>=.005 and min(deleted)>0 and 4*positives>=3*len(stats))


def main(source,retag):
    up,panel,data = load_dataset((source,retag))
    bydate = register(up)
    s,first = inputs(up,Path(retag))
    study = s.Study(first)
    assert len(study.pairs_all)==498 and set(study.dates)<=set(bydate)
    features = {k.line:check_prefix(s,k) for k in study.pairs_all}
    assert len(features)==498
    primary(up,s,study,panel,data,bydate,features)
    secondary(s,study,bydate,features)


if __name__=='__main__':
    main(*sys.argv[1:])
