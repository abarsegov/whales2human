"""Rebuild decisions after releasing every test-date label at a fixed click."""
from collections import Counter, defaultdict
from decimal import Decimal as D
from hashlib import sha256
from math import fsum, log
from pathlib import Path
import runpy
import sys

if not __debug__:
    raise RuntimeError('Enable assertions')
stage, replay, score, data = sys.argv[1:]
assert stage in ('baseline','primary','stress','all')
assert sha256(Path(replay).read_bytes()).hexdigest() == '57b19eba7a79428d03ab1591bfb3b1926d88c4ce86ed2241ea1eebb71bd69f1b'
r = runpy.run_path(replay)
api,days = r['dates'](data,score)
tags = r['ORDER'][3:]
step = r['step']


def releases(codas,click,delay):
    by_rec = defaultdict(list)
    for c in codas:
        by_rec[c.rec].append(c)
    for rec,items in sorted(by_rec.items()):
        rows = sorted(items,key=lambda x:(x.t,x.line))
        for w in rows:
            if w.focal != 1:
                continue
            now = w.t+1
            if w.clicks[click-1]+delay > now:
                continue
            released = [u for u in rows if u.clicks[click-1]+delay <= now]
            others = [u for u in released if u.focal==0]
            if not any(api.MS10 <= w.t-u.t <= 15 for u in others):
                continue
            if any(abs(w.t-u.t)<api.MS10 for u in others):
                continue
            incoming = [u for u in others if u.t >= w.t+api.MS10]
            join = any(not api.is_copy(u,w,now) for u in incoming)
            if incoming and not join:
                continue
            # The last released C onset is an equivalent definition here.
            assert join == (now-others[-1].t<1)
            history = defaultdict(list)
            for u in released:
                history[u.voice].append(u)
            tracks = []
            for seq in history.values():
                v = seq[-1]
                if now-v.t <= 30:
                    prev = float(v.t-seq[-2].t) if len(seq)>1 else None
                    tracks.append((1-v.focal,now-v.t,prev))
            # Only now look up the outcome. It remains indexed by first click.
            nxt = next((u for u in rows if now<u.t<=now+15),None)
            m = r['Mark'](w.tag,rec,w.line,nxt.line if nxt else None,int(join),
                          1-nxt.focal if nxt else None,True,False,
                          nxt.t-now if nxt else None,tuple(tracks))
            yield w.t,m


def schedules(click,delay=D(0)):
    return {t:list(releases(days[t][0],click,delay)) for t in tags}


def forecasts(events,omit=None,check=None):
    pred = {}
    previous,keys = [],[]
    for tag in r['ORDER']:
        if tag==omit:
            continue
        rows,train,_,_ = days[tag]
        if tag in tags:
            clock = api.Clocks(previous,keys)
            if check:
                third = check(rows,clock,*events[1])
            keep = {}
            for t,m in events[0][tag]:
                pair = (m.anchor,m.line)
                if m.line is None:
                    if check:
                        assert third.pop(pair)==(m.join,None,None)
                    continue
                a,b = r['raw_rates'](m,clock,m.elapsed)
                p = (b+.01)/(a+b+.02)
                if check:
                    cue,y,v = third.pop(pair)
                    assert (cue,y)==(m.join,m.y) and abs(v-p)<1e-8
                if m.line not in keep or (t,m.anchor)>keep[m.line][0]:
                    keep[m.line] = ((t,m.anchor),m,p)
            if check:
                assert not third
            for _,m,p in keep.values():
                assert m.line not in pred
                pred[m.line] = (m,p)
        previous.extend(rows)
        keys.extend(train)
    return pred


def run(click,delay=D(0),check=None):
    events = (schedules(click,delay),(click,delay))
    pred = forecasts(events,check=check)
    return events,pred


def reference(screen=None):
    records,_ = r['detail'](r['train'](api,days),screen=screen)
    return {m.line:(m,p) for m,p in records}


def select(pred,arm,dates=tags):
    return {k:(m,p) for k,(m,p) in pred.items() if m.join==arm and m.tag in dates}


def gain(pred):
    return fsum(step(m.y,p) for m,p in pred.values())


def summary(name,pred):
    print(name,len(pred),sum(m.y for m,p in pred.values()),
          f'{fsum(p for m,p in pred.values()):.6f}',f'{gain(pred):.6f}')


def baseline():
    base,filtered = reference(),reference('three')
    _,ours = run(1)
    assert base.keys()==ours.keys()
    for k,(m,p) in base.items():
        a,q = ours[k]
        assert (m.tag,m.anchor,m.line,m.join,m.y)==(a.tag,a.anchor,a.line,a.join,a.y)
        assert abs(p-q)<1e-8
    print('TP-01 onset release matches every selected anchor, outcome, cue and rate')
    print('arm n observed_C sum_p log_gain')
    for name,pred,n,v in [('parent',base,(518,249),(-19.246372,18.219954)),
                          ('screen',filtered,(514,142),(-19.211341,5.106835))]:
        for j in (1,0):
            sub = select(pred,j)
            assert len(sub)==n[j] and abs(gain(sub)-v[j])<1e-5
            summary(name+str(j),sub)
    return base,filtered


if stage in ('all','baseline'):
    base,filtered = baseline()
else:
    base,filtered = reference(),reference('three')
if stage=='baseline':
    sys.exit()

def membership(pred):
    return {(m.anchor,k):(m,p) for k,(m,p) in pred.items()}


def migration(before,after):
    left,right = membership(before),membership(after)
    a,b = set(left),set(right)
    for x in (1,0,None):
        for y in (1,0,None):
            shared = sorted(k for k in a|b if (left[k][0].join if k in a else None)==x
                            and (right[k][0].join if k in b else None)==y)
            if shared:
                changed = sum(abs(left[k][1]-right[k][1])>1e-8
                              for k in shared if k in a&b)
                g1,g2 = [gain({k:p[k] for k in shared if k in p}) for p in (left,right)]
                print(x,y,len(shared),changed,f'{g1:.6f}',f'{g2:.6f}')


def counts(events,pred):
    raw = [m for t in tags for at,m in events[0][t]]
    for j in (1,0):
        group = [m for m in raw if m.join==j]
        missing = sum(m.line is None for m in group)
        n = len(select(pred,j))
        print('arm, decisions, no outcome, duplicate, scored',
              j,len(group),missing,len(group)-missing-n,n)


def scorecard(pred,verbose=True):
    joined = select(pred,1)
    plain = select(pred,0)
    summary('joined',joined)
    summary('plain',plain)
    won = 0
    for tag in tags:
        s = select(joined,1,[tag])
        if verbose:
            summary(tag,s)
        won += gain(s)>0
    for yr,subset in [('2015',tags[:7]),('2016',tags[7:])]:
        summary(yr,select(joined,1,subset))
    passed = gain(joined)>=log(20) and won>=6 and gain(plain)<log(20)
    print('positive dates',won,'parent criterion',passed)
    return passed


events,third = run(3)
if stage in ('primary','all'):
    print('TP-02 release every annotation at third click')
    counts(events,third)
    print('subset n observed_C sum_p log_gain')
    scorecard(third)
    print('onset to rebuilt: old_arm new_arm count changed_p old_log new_log')
    migration(base,third)
    print('three-click filter to rebuilt: same columns')
    migration(filtered,third)
if stage=='primary':
    sys.exit()

def fixtures(check):
    def c(i,side,times):
        ts = list(map(D,times.split()))
        return api.Coda(i,'000','mock','x',side,str(side),ts[0],ts)

    class Constant:
        newcomer = 0.
        def curve(self,side,gap,_):
            return [1.]*121

    past = c(1,0,'-5 -4.8 -4.6')
    w = c(2,1,'0 .1 .3')
    late = c(3,0,'.65 .85 1.01')
    exact = c(4,0,'.65 .85 1')
    call = c(5,0,'1.1 1.2 1.4')
    slow = c(6,1,'0 .1 1.01')
    for xs,answer in [([past,w,late,call],0),([past,w,exact,call],1),
                      ([past,slow,late,call],None),([late,w,call],None)]:
        table = check(xs,Constant(),3,D(0))
        main = list(releases(xs,3,D(0)))
        if answer is None:
            assert not table and not main
        else:
            assert len(main)==1 and table=={(2,5):(answer,1,.5)}
            m = main[0][1]
            assert (m.anchor,m.line,m.join,m.y)==(2,5,answer,1)
    print('four boundary and pending-onset fixtures passed')


def stress():
    check = runpy.run_path(str(Path(__file__).with_name('third_check.py')))['check']
    print('TP-03 checks and processing delay')
    fixtures(check)
    for k,delay in [(1,D(0)),(3,D(0)),(3,D('.100'))]:
        e,pred = run(k,delay,check)
        print('stream agrees at click, delay, decisions',k,delay,
              sum(len(a) for a in e[0].values()))
        if delay:
            counts(e,pred)
            scorecard(pred,False)
        elif k==3:
            assert pred==third
        else:
            assert pred.keys()==base.keys()
            for key,(m,p) in pred.items():
                ref,v = base[key]
                assert (m.anchor,m.join,m.y)==(ref.anchor,ref.join,ref.y) and abs(p-v)<1e-8
    print('omit scored day, n, C, sum_p, joined log_gain')
    results = []
    for drop in tags:
        subset = select(forecasts(events,omit=drop),1)
        summary(drop,subset)
        results.append(gain(subset))
    print('positive after every refit',min(results)>0)


if stage in ('all','stress'):
    stress()
