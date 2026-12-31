"""FL98. Transfer a prefit correction to the two binary-role May dates."""
from collections import Counter,defaultdict
from decimal import Decimal as D
import importlib.util
from math import fsum
from pathlib import Path
from statistics import mean,median
import sys
import tempfile

sys.path.insert(0,str(Path(__file__).resolve().parent))
from joining import acquire
from forecast import bounds, check_prefix, fmt, weights
from repairs import rebuild, tables
from wearers import register, refit

DAYS = ('140','143')


def fit_before_may(up,retag,root):
    graph = register(up)
    raw = tables(retag,root)['both']
    s,orig = rebuild(up,root,raw,'attached')
    # Rebuild all training runs after merging non-wearer voices.
    train = s.Study(orig.codas,one_clock=True)
    assert not set(DAYS)&set(train.dates)
    assert all(c.voice==('W' if c.focal==1 else '0') for c in train.codas if c.focal is not None)
    assert all(check_prefix(s,k)==(k.run,k.cue) for k in train.pairs_all)
    return refit(s,train,graph,set())


def load_may(up,root,may):
    import xlrd
    assert xlrd.__version__=='2.0.2'
    pin = up.pinned('experiments/after-overlap/inputs.sha256')
    assert pin.decode().count('S04/')==20
    (root/'inputs.sha256').write_bytes(pin)
    spec = importlib.util.spec_from_file_location('may_score',root/'score.py')
    s = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(s)
    s.censor(True)
    rows = s.read_s04(may)
    clips = defaultdict(list)
    for c in rows:
        assert c.focal in (0,1)
        clips[c.rec].append(c)
    assert len(clips)==17 and {c.date for c in rows}==set(DAYS)
    assert not set(clips)&s.SCREEN_ONLY
    print('verified 20 worksheets, 17 scoring clips, rows',len(rows),
          'disputed wearer credits',sum(c.disputed and c.focal==1 for c in rows))
    return s,clips


def duplicate(a,b,t):
    x,y = [[v for v in mark.clicks if v<=t] for mark in (a,b)]
    if sum(min(abs(p-q) for q in y)<=D('0.002') for p in x)>=2:
        return True
    return len(x)==len(y) and len(x)>=3 and all(
        abs((j-i)-(v-u))<=D('0.002') for i,j,u,v in zip(x,x[1:],y,y[1:]))


def independent(clip):
    # No parent window, copy or runner code here. Binary roles only.
    out = {}
    for a in clip:
        t = a.t+1
        seen = [r for r in clip if r.t<=t]
        if a.focal and a.disputed:
            continue
        if any(r.line!=a.line and a.t-1<=r.t<=a.t for r in seen):
            continue
        other = [r for r in seen if r.focal!=a.focal]
        if any(abs(r.t-a.t)<D('0.010') for r in other):
            continue
        if not any(a.t-15<=r.t<=a.t-D('0.010') for r in other):
            continue
        joined = [r for r in other if r.t>=a.t+D('0.010') and
                  not (r.focal and r.disputed) and not duplicate(r,a,t)]
        if not joined:
            continue
        b = min(joined,key=lambda r:(r.t,r.line))
        runners = []
        for fc in (1,0):
            ts = sorted(r.t for r in seen if r.focal==fc)
            gaps = [float(v-u) for u,v in zip(ts,ts[1:])][::-1]
            recent = []
            for interval in gaps[:3]:
                if interval>15:
                    break
                recent.append(interval)
            runners.append((1-fc,float(t-ts[-1]),gaps[0] if gaps else None,
                            median(recent) if recent else None))
        out[a.line] = b.line,.5 if b.focal==0 else -.5,runners
    return out


def assess(s,clips,predict):
    panel = []
    for clip,marks in sorted(clips.items()):
        rec = s.Recording(marks)
        cases = s.who_joined(rec,Counter())
        issued = independent(marks)
        assert len(cases)==len(issued) and set(issued)=={k.line for k in cases}
        for k in cases:
            b,cue,run = issued[k.line]
            assert b==k.pair[1].line and (run,cue)==check_prefix(s,k)
            ps = predict(run,cue)
            deadline = k.t+16
            options = sorted((r for r in marks if k.t+1<r.t<=deadline),
                             key=lambda r:(r.t,r.line))
            assert (k.next is None)==(not options)
            assert not options or options[0].line==k.next.line
            ties = sorted({1-r.focal for r in options if r.t-options[0].t<=D('.010')})
            assert (not ties and k.y is None) or (ties and k.y==1-options[0].focal)
            clear = bool(options) and not any(x.disputed for x in (*k.pair,k.next))
            labels = dict(nominal=(k.y,),tied=tuple(ties),
                          missing=(0,1) if not options else (k.y,))
            panel.append((k.date,ps,labels,clip,k.line,cue,clear))
    assert len(panel)==len({(r[3],r[4]) for r in panel})
    print('independent prefix census, histories and next keys agree')
    return panel


def scores(rows,field='nominal',left='A',right='B'):
    part = [r[:3] for r in rows]
    low,high = bounds(part,field,left,right)
    terms = [[w*((p[left]-v)**2-(p[right]-v)**2) for v in o[field]]
             for w,(day,p,o) in zip(weights(part),part)]
    assert max(abs(low-fsum(map(min,terms))),abs(high-fsum(map(max,terms))))<1.e-12
    return low,high


def comparison(name,rows,field='nominal'):
    if {r[0] for r in rows}!=set(DAYS):
        print(name,'n',len(rows),'missing date, abstain')
        return
    print(name,'n',len(rows),'A-B',fmt(scores(rows,field)),
          'order-B',fmt(scores(rows,field,'order','B')))


def primary(name,rows):
    if not rows:
        print(name,'n=0')
        return
    counts = Counter(r[5] for r in rows)
    print(name,'n',len(rows),'clips',len({r[3] for r in rows}),
          'wearer joined',counts[-.5],'companion joined',counts[.5])
    w = weights([r[:3] for r in rows])
    losses = {m:fsum(t*(r[1][m]-r[2]['nominal'][0])**2 for r,t in zip(rows,w))
              for m in ('rate','order','A','B')}
    print('loss',*(m+' %.8f'%l for m,l in losses.items()),
          'A-B %+.8f'%scores(rows)[0],'order-B %+.8f'%scores(rows,'nominal','order','B')[0])
    for cue in (-.5,.5):
        part = [r for r in rows if r[5]==cue]
        if part:
            print('cue',cue,'nonwearer next',sum(r[2]['nominal'][0] for r in part),
                  'of',len(part),'A-B %+.8f'%scores(part)[0])
        else:
            print('cue',cue,'no scored cases')


def report(panel,g):
    scored = [r for r in panel if r[2]['nominal'][0] is not None]
    print('eligible',len(panel),'scored',len(scored),'unscored',len(panel)-len(scored))
    support = True
    date_gain,order_gain = [],[]
    for d in DAYS:
        part = [r for r in scored if r[0]==d]
        print('date',d,'abstentions',sum(r[0]==d for r in panel)-len(part))
        primary(d,part)
        support &= all(sum(r[5]==c for r in part)>=5 for c in (-.5,.5))
        if part:
            date_gain.append(scores(part)[0])
            order_gain.append(scores(part,'nominal','order','B')[0])
    comparison('unknown labels stress',panel,'missing')
    if len(date_gain)<2:
        print('missing date, no transfer result')
        return
    primary('equal dates',scored)
    print('pooled A-B %+.8f'%bounds([r[:3] for r in scored],'nominal',pooled=True)[0])
    comparison('tie assignments',scored,'tied')
    comparison('no disputed rows',[r for r in scored if r[6]])
    comparison('no opposite ties',[r for r in scored if len(r[2]['tied'])==1])
    comparison('both filters',[r for r in scored if r[6] and len(r[2]['tied'])==1])
    omitted = []
    for clip in sorted({r[3] for r in scored}):
        part = [r for r in scored if r[3]!=clip]
        if {r[0] for r in part}!=set(DAYS):
            print('deletion loses date, abstain')
            return
        omitted.append(scores(part)[0])
    print('clip deletions',len(omitted),fmt((min(omitted),max(omitted))))
    assert abs(mean(date_gain)-scores(scored)[0])<1.e-12
    print('coverage',support,'training correction negative',g<0,
          'gain threshold',mean(date_gain)>=.005,'positive both',min(date_gain)>0,
          'all deletions positive',min(omitted)>0,'beats order on both',min(order_gain)>0)
    print('support insufficient' if not support else
          'transfer criterion '+str(g<0 and mean(date_gain)>=.005 and
                                    min(date_gain)>0 and min(omitted)>0))


def main(source,retag,may,library=None):
    if library:
        sys.path.append(str(Path(library).resolve()))
    up = acquire(Path(source))
    path = Path(retag).resolve()
    with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
        root = Path(tmp)
        predict,g = fit_before_may(up,path,root)
        s,clips = load_may(up,root,Path(may))
        panel = assess(s,clips,predict)
        report(panel,g)


if __name__=='__main__':
    main(*sys.argv[1:])
