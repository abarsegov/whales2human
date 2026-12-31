"""FL151. Test a localized odds change on the unchanged class target."""
from collections import Counter,defaultdict
from contextlib import redirect_stdout
import io
from math import expm1,fsum,log2
from pathlib import Path
from statistics import mean
import sys
import tempfile
from typing import NamedTuple

sys.path.insert(0,str(Path(__file__).resolve().parent))
import recency
import integrate
from joining import acquire
from wearers import register,UNKNOWN
from repairs import tables,rebuild,run_world,key
from bouts import transform


def race(tracks,new):
    # Integrate successive constant-rate segments, retaining each cause.
    cuts = {0.,15.}
    for age,rates in tracks:
        assert len(rates)==121 and 0<=age<=30
        cuts.update(j/4-age for j in range(1,121) if 0<j/4-age<15)
    cuts = sorted(cuts)
    win = [0.]*(len(tracks)+1)
    surv = 1.
    for a,b in zip(cuts,cuts[1:]):
        t = (a+b)*.5
        lam = [r[min(120,int(4*(age+t)))] for age,r in tracks]+[new]
        total = fsum(lam)
        if not total:
            continue
        mass = -surv*expm1(-total*(b-a))
        surv -= mass
        for i,v in enumerate(lam):
            win[i] += mass*v/total
    p = fsum(win)
    if p<=0:
        raise ValueError('no probability to condition on')
    assert abs(p+surv-1)<1e-12
    return [x/p for x in win]


def check():
    integrate.self_test()
    flat = (0.,[.2]*121)
    zero = (1.,[0.]*121)
    assert race([flat,zero],0.)==[1.,0.,0.]
    assert race([flat,flat],0.)==[.5,.5,0.]
    assert race([zero],.1)==[0.,1.]
    try:
        race([zero],0.)
        raise AssertionError
    except ValueError:
        pass


class Item(NamedTuple):
    date: str
    group: tuple
    strict: bool
    kind: str
    join: int
    count: int
    y: int
    preds: dict


def predict(s,k,clock,a,group):
    t = k.t+1
    seq = [m for m in k.home.codas if m.t<=t]
    last = {}
    for m in seq:
        if m.focal is not None and m.t>=t-30:
            last[m.voice] = m
    assert 'W' in last and not any('None' in x for x in last)
    j,l = k.pair[1].voice,seq[-1].voice
    assert j in last and l in last
    roles = list(last)
    xs = [(1-m.focal,float(t-m.t),m.prev,m.recent) for m in last.values()]
    assert Counter(xs)==Counter(k.run)
    tracks = [(age,clock.curve(c,prev,recent)) for c,age,prev,recent in xs]
    raw = race(tracks,clock.newcomer)
    audit = integrate.allocation(tracks,clock.newcomer)
    assert len(audit)==len(raw) and max(abs(p-q) for p,q in zip(raw,audit))<1e-10
    weights = dict(zip(roles+[None],raw,strict=True))
    other = fsum(v for x,v in weights.items() if x!='W')
    assert 0<other<1 and abs(other-clock.race(k.run))<1e-11
    mass = {x:(1-a if x=='W' else a*v/other) for x,v in weights.items()}
    assert abs(fsum(mass.values())-1)<1e-12

    def shift(which):
        parts = {x:v*(.5 if x==which else 1.) for x,v in mass.items()}
        value = fsum(v for x,v in parts.items() if x!='W')/fsum(parts.values())
        formula = (a-(0 if which=='W' else mass[which]/2))/(1-mass[which]/2)
        assert abs(value-formula)<1e-12
        return formula

    x = recency.record(s,k,group,a)
    cj,cl = x.joined,x.last
    assert cj==int(j!='W') and cl==int(l!='W')
    q = recency.penalize(a,cj)
    r = recency.penalize(a,cl)
    v,w = shift(j),shift(l)
    if j=='W':
        assert abs(v-q)<1e-12
        v = q
    if l=='W':
        assert abs(w-r)<1e-12
        w = r
    u = mean(shift(z) for z in roles if z!='W') if cj else v
    if cj and len(roles)==2:
        assert u==v
    kind = 'same voice' if j==l else 'same class only' if cj==cl else 'opposite classes'
    return Item(k.date,group,x.strict,kind,cj,len(roles)-1,k.y,
                dict(A=a,J=q,L=r,V=v,R=w,U=u))


def panel(source,retag,root):
    up = acquire(source)
    groups = register(up)
    raw = transform(tables(retag,root)['both'])['both']
    s,study = rebuild(up,root,raw,'attached')
    ledger,_ = run_world(s,study,groups)
    out = []
    for k in study.pairs:
        if k.date in UNKNOWN:
            continue
        g = groups[k.date]
        clock = study.clocks(*sorted(g|UNKNOWN))
        prob = ledger[key(k)][1]['A']
        out.append(predict(s,k,clock,prob,tuple(sorted(g))))
    assert len(out)==454
    return out


def gain(r,target,bench):
    p,q = (r.preds[name] for name in (target,bench))
    assert 0<p<1 and 0<q<1
    prob = lambda t:t if r.y else 1-t
    bits = log2(prob(p))-log2(prob(q))
    assert abs(log2(prob(p)/prob(q))-bits)<1e-12
    return bits,(q-r.y)**2-(p-r.y)**2


def weights(rows):
    dates = Counter(r.date for r in rows)
    blocks = defaultdict(set)
    for r in rows:
        blocks[r.group].add(r.date)
    w = [1/(len(blocks)*len(blocks[r.group])*dates[r.date]) for r in rows]
    assert abs(fsum(w)-1)<1e-12
    return w


def evaluate(rows):
    ws = weights(rows)
    groups = sorted({r.group for r in rows})
    print('scored',len(rows),'groups',len(groups),'cases with >1 active C',sum(r.count>1 for r in rows))
    parts = ('same voice','same class only','opposite classes')
    for kind in parts:
        take = [r for r in rows if r.kind==kind]
        print(kind,'n',len(take),'days',sorted(Counter(r.date for r in take).items()),
              'W C join',sum(not r.join for r in take),sum(r.join for r in take))
    ok = True
    for bench in 'AJRUL':
        val = [gain(r,'V',bench) for r in rows]
        bits,brier = [fsum(w*x for w,x in zip(ws,col)) for col in zip(*val)]
        by = {g:fsum(w*x[0] for r,w,x in zip(rows,ws,val) if r.group==g)*len(groups)
              for g in groups}
        assert abs(mean(by.values())-bits)<1e-12
        omits = [mean(v for d,v in by.items() if d!=g) for g in groups]
        changed = [r for r in rows if abs(r.preds['V']-r.preds[bench])>1e-12]
        support = len({r.group for r in changed})
        if bench!='L':
            ok &= bits>=.005 and support>=3 and min(omits)>0
        vec = [fsum(w*x[0] for r,w,x in zip(rows,ws,val) if r.kind==part) for part in parts]
        assert abs(fsum(vec)-bits)<1e-12
        print('V vs',bench,'changed',len(changed),support,'bits Brier %.10f %.10f'%(bits,brier),
              'delete %.10f %.10f'%(min(omits),max(omits)),'parts',*('%.10f'%v for v in vec))
    contrast = [gain(r,'R','L')[0] for r in rows]
    print('R vs L bits %.10f'%fsum(w*z for w,z in zip(ws,contrast)))
    return ok


def main(source,retag):
    check()
    with tempfile.TemporaryDirectory(dir=retag.resolve().parent) as tmp, redirect_stdout(io.StringIO()):
        data = panel(source,retag,Path(tmp))
    for n in [454,449]:
        rows = data if n==454 else [r for r in data if r.strict]
        assert len(rows)==n
        for bench,target,known in [('L','J',(.003636183,.003144554)),('A','J',(.096728962,.116285110)),
                                   ('A','L',(.093092780,.113140556))]:
            result = fsum(w*gain(r,target,bench)[0] for r,w in zip(rows,weights(rows)))
            assert round(result,9)==known[n==449],(n,bench,target,result)
        print('FL148 calibrated baseline, order and recency scores verified',n)
    print('parts are same voice, same class different voice, opposite classes')
    passed = evaluate(data)
    evaluate(rows)
    sign = all(fsum(w*gain(r,'V',b)[0] for r,w in zip(rows,weights(rows)))>0 for b in 'AJRU')
    print('full criteria, strict positive, overall',passed,sign,passed and sign)
    print('local race, class aggregation, score arithmetic and synthetic checks passed')


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
