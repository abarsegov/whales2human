"""FL120. Individual worksheet witnesses with all other decisions held fixed."""
from dataclasses import replace
from decimal import Decimal as D
from itertools import islice
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import cdf
import later
import parts
from suffix import propose
from support import load_inputs
from witness import alternatives


def across(case,group):
    t = D(case.t)
    return min([D('.600')]+[v-t for r in group if r.role==1 for v in r.times if v>t])


def candidates(a,b,c):
    yield from alternatives(a,c.h)
    x,y = a.times[:c.h],b.times[:c.k]
    p,q = x[-2]-x[-3],x[-1]-x[-2]
    fixed = [x[-1]-p*p/q-p,x[-1]-p*p/q,x[-1]]
    for u,v in islice(propose(c,x,y,fixed),2000):
        yield {(r.line,i):t for r,seq in ((a,u),(b,v)) for i,t in enumerate(seq)}


def possible(s,group,linked,bad,index,original):
    c = original[index]
    a,b = [next(r for r in group if r.line==i) for i in (c.a,c.b)]
    for updates in candidates(a,b,c):
        def edit(r):
            ts = [updates.get((r.line,k),t) for k,t in enumerate(r.times)]
            return replace(r,times=ts)
        u,v = edit(a),edit(b)
        assert v.times[c.k-3:]==b.times[c.k-3:] and u.times[c.h-1:]==a.times[c.h-1:]
        if any(not D('.001')<=y-x<=3 for r in (u,v) for x,y in zip(r.times,r.times[1:])):
            continue
        if any(r.tag=='sw106a' and r.times[-1]>=s.TAG_OFF for r in (u,v)):
            continue
        if any(abs(x-y)<=s.MARK for x in u.times[:c.h] for y in v.times[:c.k]):
            continue
        if any(list(s.find_candidate(v,j,[u],D('.025'))) for j in range(2,c.k-1)):
            continue
        changed = [{u.line:u,v.line:v}.get(r.line,r) for r in group]
        rerun = s.opportunities([changed],linked,bad)
        if len(rerun)!=len(original):
            continue
        for k,(x,y) in enumerate(zip(original,rerun)):
            if replace(x,features=None)!=replace(y,features=None):
                break
            if (x.features is None)!=(y.features is None):
                break
            if x.features is not None:
                target = list(x.features)
                if k==index:
                    target[-1] *= -1
                if max(abs(l-r) for l,r in zip(target,y.features))>1e-10:
                    break
            if x.y is not None and across(x,group)!=across(y,changed):
                break
        else:
            return True
    return False


def check(s,groups,linked,bad,roster,source=None):
    data = []
    for group in groups:
        original = s.opportunities([group],linked,bad)
        for i,c in enumerate(original):
            if c.y is None:
                continue
            day = source[c.b].date if source else c.date
            r = roster[len(data)]
            assert (r.x,r.day,r.across)==(c.features,day,float(across(c,group)))
            got = None
            if r.inferred is None:
                got = possible(s,group,linked,bad,i,original)
            if source:
                name = (source[c.b].rec,source[c.b].line,source[c.a].line)
            else:
                name = (day,c.b,c.a)
            data.append((name,got,r))
    assert len(data)==len(roster)
    print('resolved, witness, not witnessed',*(sum(g is k for _,g,_ in data)
                                             for k in (None,True,False)))
    return data


def gains(train,items):
    prior = [r.x[-1]>0 for r in train if r.inferred is None]
    prob = (1+sum(prior))/(2+len(prior))
    rows = [r for _,_,r in items]
    extend = [replace(r,x=(*r.x[:-1],v*r.x[-1])) for v in (-1,0) for r in rows]
    edges,p = parts.predict(train,rows+extend,'S')
    edges2,d = parts.predict(train,rows,'D')
    assert np.array_equal(edges,edges2)
    out = []
    for j,(key,ok,r) in enumerate(items):
        f,g,z = p[j::len(rows)]
        def loss(v):
            return 1000*parts.crps(edges,v,r.across)
        orig = loss(f)
        ds = loss(d[j])-orig
        if ok is not True:
            out.append((key,ok,r,ds,None))
            continue
        best,other = (f,g) if r.x[-1]>0 else (g,f)
        spread = float(1000*np.diff(edges)@(best-other)**2)
        low,high = loss(other)-orig,loss(best)-orig
        def mixture(w):
            val = loss(w*best+(1-w)*other)-orig
            assert abs(val-(w*high+(1-w)*low-w*(1-w)*spread))<1e-6
            return val
        scores = (mixture(.5),mixture(prob),loss(g)-orig,loss(z)-orig,ds,
                  low,high-low-spread,spread)
        out.append((key,ok,r,ds,scores))
    return out


def report(label,items):
    roster = [v for v in items if v[1] is not None]
    keep = [v for v in items if v[1]]
    if not keep:
        print(label,'no witnessed cases',len(roster))
        return
    def metric(j):
        return cdf.aggregate([(r,v[j]) for _,_,r,_,v in keep])
    a,b,c = [metric(j) for j in (5,6,7)]
    vertex = min(1.,max(0.,-b/(2*c))) if c else 0.
    points = [a+b*q+c*q*q for q in (0.,vertex,1.)]
    def bound(j,sign):
        return cdf.aggregate([(r,v[j] if v is not None else 600.*sign) for _,_,r,_,v in roster])
    values = [metric(j) for j in range(5)]+[min(points),max(points)]
    assert min(points)-1e-6<=values[0]<=max(points)+1e-6
    print(label,'witnessed/of/dates',len(keep),len(roster),len({v[2].day for v in keep}),
          'gains',*('%+.8f'%v for v in values))
    print('full bounds equal then prior',*('%+.8f'%bound(j,sign) for j in (0,1) for sign in (-1,1)))


def main(args):
    if len(args)==6:
        sys.path.insert(0,args[5])
    s,_,(groups,linked,bad) = load_inputs(args[:3])
    train = cdf.panel(args[:3])
    data = check(s,groups,linked,bad,train)
    rows = later.sheets(Path(args[3]),Path(args[4]))
    clips,disputed = later.convert(s,rows)
    may = [v for _,_,v in later.build(s,clips,disputed,True)]
    test = check(s,[clips[n] for n in sorted(clips)],set(),disputed,may,rows)
    print('columns ms equal, prior, reversed, zero, D-S, min and max common weight')
    for remove in (False,True):
        eligible = [v for v in data if not remove or v[2].block!='061']
        full = [v[2] for v in eligible]
        held = []
        for block in sorted({r.block for r in full}):
            held += gains([r for r in full if r.block!=block],
                          [v for v in eligible if v[2].block==block])
        print('training roster',len(full))
        report('S01',held)
        output = gains(full,test)
        report('May 20', [v for v in output if v[2].day=='140'])
        assert all(v[1] is None or v[2].day=='140' for v in output)
        for name in sorted({v[0][0] for v in output}):
            report('omit '+name,[v for v in output if v[0][0]!=name])
        if not remove:
            def gain(z):
                return cdf.aggregate([(r,g) for _,_,r,g,_ in z])
            assert abs(gain(output)+7.13622823)<1e-6
            assert abs(gain([v for v in held if v[1] is not None])-1.52189308)<1e-6
            d = [v for v in output if v[2].day=='140']
            for i,(key,ok,_,loss,_) in enumerate(d):
                leave = gain(d[:i]+d[i+1:])
                if leave>=0:
                    print('May 20 reversal clip, incumbent and entrant Excel rows',key,
                          'witness',ok,'D-S individual and after deletion ms','%.8f'%loss,'%.8f'%leave)
    print('individual replays and mixture identities passed')


if __name__=='__main__':
    main(sys.argv[1:])
