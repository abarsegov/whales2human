"""FL94. Validate a start-only forecasting rule on four dates held out together."""
from collections import Counter
from copy import copy
from hashlib import sha256
import importlib.util
from itertools import product
from math import fsum, isfinite
from pathlib import Path
from statistics import mean
import sys
import tempfile

sys.path.insert(0,str(Path(__file__).resolve().parent))
from joining import data_for, load_dataset

HELD = frozenset(('119','078','090','091'))


def inputs(up, path):
    # load_dataset has already verified each of the git objects used here.
    buf = path.read_bytes()
    assert sha256(buf).hexdigest()=='17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
    with tempfile.TemporaryDirectory(dir=path.resolve().parent) as scratch:
        root = Path(scratch)
        for name in ('score.py','duration-risk.py','inputs.sha256'):
            (root/name).write_bytes(up.pinned('experiments/after-overlap/'+name))
        spec = importlib.util.spec_from_file_location('risk',root/'duration-risk.py')
        risk = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(risk)
        s = risk.score
        def source(path,name):
            assert name=='retagged.csv'
            return buf
        s.checked = source
        s.censor(True)
        codas,_ = s.read_s19a(root)
        s.mark_disputed(codas)
        first = risk.deduplicate([c for c in codas if c.tag in risk.VIEWS])
    return s,first


def check_prefix(s,k):
    now = k.t+1
    prefix = []
    for mark in k.home.codas:
        if mark.t>now:
            continue
        clicks = [x for x in mark.clicks if x<=now]
        m = s.Coda(mark.line,mark.date,mark.tag,mark.rec,mark.focal,mark.voice,
                   mark.t,clicks)
        m.disputed = mark.disputed  # offline QC retained, no recalculation
        prefix.append(m)
    rec = s.Recording(prefix)
    only = [x for x in s.who_joined(rec,Counter()) if x.line==k.line]
    assert len(only)==1
    issue = only[0]
    assert issue.y is None and issue.next is None
    assert (issue.run,issue.cue,issue.pair[1].line)==(k.run,k.cue,k.pair[1].line)
    return issue.run,issue.cue


def intercept(s,rows):
    # Solve the one-dimensional likelihood equation for an offset model.
    lo,hi = -64.,64.
    assert {r[1] for r in rows}=={0,1}
    for _ in range(90):
        mid = (lo+hi)/2
        if fsum(y-s.expit(mid+o) for w,y,x,o in rows)>0:
            lo = mid
        else:
            hi = mid
    return (lo+hi)/2


def train(s,study,excluded=HELD):
    allowed = set(study.dates)-excluded
    codas = [copy(m) for m in study.codas if m.date in allowed]
    small = s.Study(codas)
    assert set(small.dates)==allowed
    assert {k.line for k in small.pairs}=={k.line for k in study.pairs if k.date in allowed}
    clock = small.clocks()
    also = study.clocks(*excluded)
    assert (clock.rate,clock.median,clock.newcomer)==(also.rate,also.median,also.newcomer)
    # Each training offset excludes both the outer test set and its own date.
    rows = []
    for k in small.pairs:
        assert k.date in allowed
        offset = s.logit(small.clocks(k.date).race(k.run))
        assert offset==s.logit(k.p)
        rows.append((1,k.y,k.cue,offset))
    split = {c:[r for r in rows if r[2]==c] for c in (-.5,.5)}
    rates = {c:mean(r[1] for r in v) for c,v in split.items()}
    overall = mean(r[1] for r in rows)
    a = intercept(s,rows)
    b,g = s.fit(rows)
    assert all(isfinite(x) for x in (a,b,g))
    for c,part in split.items():
        assert abs(b+c*g-intercept(s,part))<1.e-10
    print('training dates',len(allowed),'eligible',len(small.pairs_all),'scored',len(rows),
          'A intercept %.8f B intercept %.8f join coefficient %.8f'%(a,b,g))
    print('training rate %.8f wearer joined %.8f companion joined %.8f'%
          (overall,rates[-.5],rates[.5]))
    def predict(run,cue):
        o = s.logit(clock.race(run))
        return dict(A=s.expit(o+a),B=s.expit(o+b+g*cue),order=rates[cue],rate=overall)
    return predict,g


def endpoint(up,data,c):
    _,_,links,shared = data
    anchor,ref,orig,kept,_ = data_for(up,c,data)
    strict = up.window(kept,anchor,ref,links,shared,up.GUARD)
    return dict(ref=(int(c['y']),),nominal=tuple(sorted(c['nominal']['values'])),
                listed=tuple(sorted(c['guarded']['values'])),
                strict=tuple(sorted(strict['values'])))


def assemble(up,s,first,panel,data):
    study = s.Study(first)
    assert len(study.dates)==13 and len(study.pairs_all)==498
    assert {c['date'] for c in panel}==HELD
    paired = {c['line']:c for c in panel}
    assert len(paired)==52
    features = {k.line:check_prefix(s,k) for k in study.pairs_all}
    assert len(features)==498
    live = [k for k in study.pairs_all if k.date in HELD]
    scored = {k.line:k for k in live if k.y is not None}
    assert paired.keys()<=scored.keys()
    for line,c in paired.items():
        k = scored[line]
        assert (k.date,k.cue,k.y,k.pair[1].line,k.next.line)==(
            c['date'],c['cue'],c['y'],c['joiner_line'],c['reference_next'])
    print('all 498 prefixes and all 52 reference keys and outcomes agree')
    print('held dates',len(HELD),'eligible',len(live),'scored',len(scored),
          'unknown',len(live)-len(scored))
    predict,g = train(s,study)
    forecasts = {k.line:predict(*features[k.line]) for k in live}
    all_ref = [(k.date,forecasts[k.line],dict(ref=(k.y,))) for k in scored.values()]
    subset = [(c['date'],forecasts[c['line']],endpoint(up,data,c)) for c in panel]
    return g,all_ref,subset


def weights(rows,pooled=False):
    n = Counter(day for day,_,_ in rows)
    return [1/len(rows) if pooled else 1/(n[d]*len(n)) for d,p,y in rows]


def bounds(rows,kind,left='A',right='B',pooled=False):
    w = weights(rows,pooled)
    # Brier difference is affine in the binary unknown.
    losses = [[v*(p[left]-p[right])*(p[left]+p[right]-2*y) for y in opts[kind]]
              for (day,p,opts),v in zip(rows,w)]
    return fsum(map(min,losses)),fsum(map(max,losses))


def enumerate_check(rows):
    opts = [o['strict'] for d,p,o in rows]
    w = weights(rows)
    tests = [('A','B'),('order','B'),('rate','A')]
    values = {pair:[] for pair in tests}
    for labels in product(*opts):
        errors = {key:fsum(t*(p[key]-y)**2 for (_,p,_),y,t in zip(rows,labels,w))
                  for key in ('A','B','order','rate')}
        for i,j in tests:
            values[i,j].append(errors[i]-errors[j])
    for pair,arr in values.items():
        assert len(arr)==8192
        lo,hi = bounds(rows,'strict',*pair)
        assert max(abs(min(arr)-lo),abs(max(arr)-hi))<1e-12
    print('direct enumeration and three sets of analytic bounds agree for 8192 outcomes')


def fmt(r):
    return '%+.8f to %+.8f'%r


def report(label,rows):
    print(label,'n',len(rows),'dates',len({d for d,p,o in rows}))
    w = weights(rows)
    for m in ('rate','order','A','B'):
        r = fsum(v*(p[m]-o['ref'][0])**2 for v,(_,p,o) in zip(w,rows))
        print(m,'reference loss %.8f'%r)
    for field in rows[0][2]:
        print(field,'A-B',fmt(bounds(rows,field)),
              'pooled',fmt(bounds(rows,field,pooled=True)),
              'order-B',fmt(bounds(rows,field,'order','B')),
              'rate-A',fmt(bounds(rows,field,'rate','A')))


def main(source,retag):
    up,panel,data = load_dataset((source,retag))
    s,first = inputs(up,Path(retag))
    g,all_ref,rows = assemble(up,s,first,panel,data)
    enumerate_check(rows)
    report('all held scored',all_ref)
    report('paired',rows)
    lows = []
    for d in sorted(HELD):
        part = [r for r in rows if r[0]==d]
        rem = [r for r in rows if r[0]!=d]
        omitted = bounds(rem,'strict')
        lows.append(omitted[0])
        print('date',d,len(part),'ref %+.8f'%bounds(part,'ref')[0],
              'strict',fmt(bounds(part,'strict')),'without',fmt(omitted))
    lo,hi = bounds(rows,'strict')
    print('primary gain threshold',lo>=.005,'negative correction',g<0,
          'each deletion positive',min(lows)>0)
    print('stable transfer',lo>=.005 and g<0 and min(lows)>0,
          'gain impossible',hi<=0,'extra clock over order',bounds(rows,'strict','order','B')[0]>0)


if __name__=='__main__':
    main(*sys.argv[1:])
