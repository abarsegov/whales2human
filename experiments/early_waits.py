"""Sensitivity of #1000's fixed early-return forecast to optional terminal waits."""
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
from itertools import product
from math import isclose
from pathlib import Path
import sys

import numpy as np
from scipy.special import expit

PIN = {
    "join_pulse.py": "e63748b27bf05b81ef3b3866bbf073892ae6e39255e891cc27c92557289def90",
    "join_views.py": "6511d44773b800a5b06062a9b2b55a2e7059e725316b9ed7cbccd50aaa532a7e",
    "join_audio.py": "6d1d317bfb2953fa5f98679ce204298923d6f27eb786bf60987a3f51a8f3d0e8",
    "join_may.py": "9c502281d85704f18084e630750bbf4828aae0dcd11a15b56029d4c1cb0feca5",
    "inputs.sha256": "1adef0b722b52b61235717c3a09cc25107e02c18f135b1fc55a821721643c78b",
    "recipient/inputs.sha256": "454734a2ae3158736cf0f6f172de14ea88ebc7372c93f43f6d2084cd3d039e54",
    "join_advance.py": "6d6f08beda2c40bad93661bdf95ba71265561963ab62586950f139d1b900cd59",
    "sensor-shape.sha256": "bf967176bb164c1a0a5417f8783483c2d13f7b7dca2a13dedde3c06201a6baac"
}
ORIGINAL = {
    "dev": [("106a",18,.02785), ("114b",19,-.00531), ("119b",14,-.00081),
            ("061b",323,.01611), ("078a",57,-.00386), ("085a",147,-.00182),
            ("090b",19,.01211)],
    "later": [("091b",7,-.05260), ("097a",9,.06230), ("100b",42,.00437),
              ("115b",5,-.00864), ("133a",12,0), ("134a",13,.12572), ("103a",23,0)],
    "may": [("140",77,.06436), ("143",55,.00442)]
}
# pauses, steps, hits, cued pauses, cued steps, cued hits, terminal opportunities
TOTAL = {"dev":[597,5905,207,126,332,32,73],
         "later":[111,1256,39,15,31,5,34],
         "may":[132,1537,53,44,104,14,16]}


class Inputs:
    def __init__(self, retag, may, *sensors):
        self.retag, self.may, self.sensors = retag, may, sensors

    def __truediv__(self, key):
        if key == "retag.csv":
            return self.retag
        if key == "S04":
            return self.may
        assert key.startswith("S06/")
        return next(p/Path(key).name for p in self.sensors if (p/Path(key).name).exists())


def trajectories(m, rows, unsafe, sensor, why):
    S, B = m.S, m.BIN
    danger = [r for r in rows if r.line in unsafe]
    by_time = sorted(rows, key=lambda r:(r.rec, r.start, r.line))
    groups = []
    for r in by_time:
        if not groups or groups[-1][-1].rec != r.rec or r.start-groups[-1][-1].start > 30*S:
            groups.append([])
        groups[-1].append(r)
    for part in groups:
        own = [r for r in part if r.focal == "1.0"]
        if len(own)<2:
            continue
        a, b = own[-2:]
        why["two"] += 1
        pace = b.start - a.start
        if pace>30*S or a.end>=b.start:
            why["gap"] += 1
            continue
        if not a.complete or not b.complete or a.line in unsafe or b.line in unsafe:
            why["prior"] += 1
            continue
        prior = [r.start for r in own if r.line not in unsafe]
        others = [r for r in part if r.focal=="0.0" and r.line not in unsafe]
        starts = [r.start for r in others]
        # rows is the whole tag in S19A, one workbook in May.
        foreign = [r.start for r in rows if r.focal=="1.0" and r.rec!=b.rec
                   and b.start <= r.start]
        release = (m.RELEASE.get(b.tag,10**12)-30)*S
        left = (b.end+S-b.start+B-1)//B
        times = [b.start+k*B for k in range(left,(pace-2*B)//B+1)]
        check = [t for t in range(b.start+B,b.start+pace,B)
                 if t>=b.end+S and t+B<=b.start+pace-B]
        assert check == times
        path = []
        stop = "deadline" if times else "no_step"
        for t in times:
            if t+B >= release:
                stop = "guard"
                break
            if any(r.end>=a.start and r.start<=t+B for r in danger):
                stop = "unsafe"
                break
            if any(x<=t+B for x in foreign):
                stop = "other_record"
                break
            ans = m.forecast(a,b,t,others,starts,prior,sensor,{},None)
            if ans is None:
                stop = "motion"
                break
            history, cues, _, _ = ans
            assert cues==[r for r in others if B<=t-r.start<=4*B]
            path.append((history, bool(cues), t+B<=part[-1].start))
        why[("stop_" if path else "skip_")+stop] += 1
        if path:
            yield (b.rec,a.line,b.line), path


def inputs(m, may, root):
    matches = []
    raw = m.read(root)
    rows, unsafe = m.inventory(raw,matches)
    unsafe = unsafe - m.counterparts(matches).keys()
    blocks, ends, why = defaultdict(list),defaultdict(list),defaultdict(Counter)

    def add(day, src, bad, sensor, refs, data):
        blocks[day].extend(m.windows(src,bad,sensor,refs,data))
        ends[day].extend(trajectories(m,src,bad,sensor,why[day]))

    for day in m.DEV + m.LATER:
        src = [r for r in rows if r.tag==day]
        add(day,src,unsafe,m.motion(root,day),m.pulse_medians(raw,src,unsafe),raw)
    books, blocked, _ = may.sheets(root)
    assert len(books)==13
    for name, src in books.items():
        add(name[2:5],src,blocked[name],lambda t: (),{},None)
    assert set(blocks)=={d for dates in ORIGINAL.values() for d,_,_ in dates}
    return blocks, ends, why


def extrema(gain,n,values,lower):
    # Fix number included first. Each included wait contributes one denominator unit.
    ordered = sorted(values,reverse=not lower)
    candidates = [(gain+sum(ordered[:k]))/(n+k) for k in range(len(values)+1)]
    x = (min if lower else max)(candidates)
    # A ratio r at the optimum has zero optimal numerator minus r*denominator.
    choose = min if lower else max
    assert abs(gain-n*x+sum(choose(0,v-x) for v in values))<1e-10
    return x,candidates.index(x)


def range_check():
    # Explicit omission, first-bin and later hits, truncation and no-hit options.
    paths = [[-.03,.12,-.05,.10], [0], [-.1,.05], [-.09,.14]]
    for gain in (-.15,0,.2):
        candidates = [(gain+sum(v for v in c if v is not None))/(3+sum(v is not None for v in c))
                      for c in product(*[[None]+p for p in paths])]
        for low, op in [(True,min),(False,max)]:
            x,k = extrema(gain,3,[op(p) for p in paths],low)
            assert isclose(x,op(candidates),abs_tol=1e-12)


def gain_rows(mean,sd,beta,boost,history,flag,hit):
    z = beta[0]+((np.array(history)[:,:len(mean)]-mean)/sd) @ beta[1:]
    delta = boost*np.array(flag)
    y = np.asarray(hit)
    g = np.logaddexp(0,z)-np.logaddexp(0,z+delta)+y*delta
    sign = 2*y-1
    np.testing.assert_allclose(g,np.log(expit(sign*(z+delta))/expit(sign*z)),atol=1e-12)
    return g


def panel(m, name, blocks, ends, why):
    size = 10 if name=="may" else 13
    total = np.zeros(7,dtype=int)
    stops, counts = Counter(),Counter()
    scores = []
    print(name,"day old_n eligible flagged short_n short_flag kmin kmax old short full lower upper")
    for day,n,expected in ORIGINAL[name]:
        training = [s for d in m.DEV if d!=day for s in m.flatten(blocks[d])]
        fit = m.train(training,size)
        assert fit[3]>=0
        known = m.predict(blocks[day],fit,None,False)
        assert known["pauses"]==n and abs(known["cue_gain"]-expected)<.0000051, (day,known)
        total += [known[k] for k in ("pauses","steps","hits","cue","cue_steps","cue_hits")]+[why[day]["two"]]
        stops.update(why[day])
        obs = m.flatten(blocks[day])
        old = gain_rows(*fit,[s.history for s in obs],[bool(s.cues) for s in obs],[s.event for s in obs]).sum()
        assert abs(old/n-known["cue_gain"])<1e-10
        lows, highs, short = [],[],[]
        new = Counter()
        for key,path in ends[day]:
            history,flags,seen = zip(*path)
            assert tuple(sorted(seen,reverse=True))==seen
            miss = gain_rows(*fit,history,flags,np.zeros(len(path)))
            hit = gain_rows(*fit,history,flags,np.ones(len(path)))
            assert max(miss)<=1e-12 and min(hit)>=-1e-12
            running = miss.cumsum()
            stop_hit = running-miss+hit
            all_paths = np.r_[running,stop_hit]
            assert abs(all_paths.min()-running[-1])<1e-10
            lows.append(float(all_paths.min()))
            highs.append(float(all_paths.max()))
            m0 = sum(seen)
            if m0:
                short.append(float(running[m0-1]))
            new.update({"steps":len(path),"cued":int(any(flags)),"flags":sum(flags),
                        "short_steps":m0,"short_cued":int(any(flags[:m0])),
                        "short_flags":sum(flags[:m0]),"included":1,"short_n":int(m0>0)})
        counts.update(new)
        lo,klo = extrema(old,n,lows,True)
        hi,khi = extrema(old,n,highs,False)
        full = (old+sum(lows))/(n+len(lows))
        brief = (old+sum(short))/(n+len(short))
        row = [old/n,brief,full,lo,hi]
        assert min(row)>=lo-1e-10 and max(row)<=hi+1e-10
        scores.append(row)
        print(day,n,len(lows),new["cued"],len(short),new["short_cued"],klo,khi,
              *(f"{x:+.8f}" for x in row))
    assert total.tolist()==TOTAL[name],total
    assert sum(v for k,v in stops.items() if k!="two")==stops["two"]
    print("checked",total.tolist(),"stops",dict(stops))
    print("added",dict(counts))
    scores = np.array(scores)
    omitted = [(scores[:,3].sum()-x)/(len(scores)-1) for x in scores[:,3]]
    print(name,"mean old short full lower upper min_drop max_drop",
          *(f"{x:+.8f}" for x in [*scores.mean(0),min(omitted),max(omitted)]),flush=True)


def run(source,*args):
    for name,h in PIN.items():
        if sha256((source/name).read_bytes()).hexdigest()!=h:
            raise ValueError(name)
    sys.path.insert(0,str(source.resolve()))
    import join_advance as m
    import join_may as may
    range_check()
    with redirect_stdout(StringIO()):
        data = inputs(m,may,Inputs(*args))
    for name in ORIGINAL:
        panel(m,name,*data)


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
