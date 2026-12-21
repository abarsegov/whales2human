"""Conditional locally rotated onsets at fixed silence ages. See local-cue-plan.md."""
import hashlib
import runpy
import shutil
import sys
import tempfile
from bisect import bisect_right
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

import numpy as np

M = 200
DRAWS = 19999


def weights(points,actual,controls):
    # Accumulate signed weights for a binary lookup at each (unit,time).
    u,t = actual
    points[u][t] += 1
    for v,s in controls:
        points[v][s] -= 1/len(controls)


def risk(L,rows,dates,gate):
    by_unit = defaultdict(list)
    for r in rows:
        by_unit[r.unit].append(r)
    tags = {u:L.Tag(group) for u,group in by_unit.items()}
    ivs,_ = L.build_intervals(rows,dates)
    points = defaultdict(Counter)
    counts,groups = Counter(),defaultdict(list)
    for row in ivs:
        groups[row[5]].append(row)
    obs = expected = 0
    for tag,ivs_tag in groups.items():
        for u,origin,gap,event,*_ in ivs_tag:
            if not event:
                continue
            actual = u,origin+gap
            risk_set = [(x,y+gap) for x,y,z,*_ in ivs_tag if z>=gap]
            assert actual in risk_set
            one = lambda v,t: L.ind(tags[v].on,t,-1,0)
            obs += one(*actual)
            expected += sum(one(*c) for c in risk_set)/len(risk_set)
            weights(points,actual,risk_set)
            counts[u] += 1
    print("gate",len(ivs),sum(counts.values()),obs,expected,flush=True)
    assert (len(ivs),sum(counts.values()))==gate[:2]
    if len(gate)>2:
        assert obs==gate[2] and abs(expected-gate[3])<=.01
    on = {k:t.on for k,t in tags.items()}
    return (L.SEC,on,points,counts,{r.unit:dates[r.tag] for r in rows}),ivs


def datasets(folder,s19,s01,root,matched_code,probe):
    def pin(path,value):
        if hashlib.sha256(path.read_bytes()).hexdigest()!=value:
            raise ValueError("Wrong source bytes for "+path.name)
    pin(folder/"lead_placebo.py","a15873890d4d11588d5b2f38499c1ccecc32c08920fcf6fd76f5e1b656cb533c")
    pin(folder/"lead_placebo_may.py","cd6cf16cc94828861b08ef7ad83262b9a848a5bdcc0ba7dc2073e9fca93608b8")
    pin(folder/"inputs.sha256","1adef0b722b52b61235717c3a09cc25107e02c18f135b1fc55a821721643c78b")
    pin(folder/"sensor-shape.sha256","bf967176bb164c1a0a5417f8783483c2d13f7b7dca2a13dedde3c06201a6baac")
    pin(matched_code,"bb689ecbed9fb6cbc361120b2d709f4c92636fdf7a5a5dd72d74d158051ebba8")
    m = runpy.run_path(str(folder/"lead_placebo_may.py"))
    L = m["L"]
    with tempfile.TemporaryDirectory() as d:
        for src,rel in [(s19,"S19A/dswp-2014-2016-retagged-maor-2025.csv"),
                        (s01,"S01/DominicaCodas.csv")]:
            dest = Path(d)/rel
            dest.parent.mkdir()
            shutil.copyfile(src,dest)
        rows,date = L.load(d)
    L.flag_duplicates(rows,date)
    base,_ = risk(L,rows,date,(1002,959,262,135.90))
    for views,gate in [(False,(258,248,53,28.14)),(True,(244,234))]:
        rows = m["load"](root,views)
        L.flag_duplicates(rows,m["DATES"])
        subset = [r for r in rows if not r.unit.startswith("screen:")]
        values,ivs = risk(L,subset,m["DATES"],gate)
        if not views:
            may = values
            primary_ivs = ivs
        else:
            screened = values
    k = runpy.run_path(str(matched_code))
    api,use,pins = k["selected"](probe,root)
    points,count,dates,on = defaultdict(Counter),Counter(),{},{}
    for name,(path,calls) in sorted(use.items()):
        x = k["read_audio"](path,pins[path.name])
        other,own,bank,pulses = k["sites"](x,calls,api)
        on[name] = list(map(int,other))
        dates[name] = m["DATES"][name[:6]]
        group = [iv for iv in primary_ivs if iv[0]==name]
        by_time = defaultdict(list)
        for j,_,actual,control,_ in k["matched"](group,len(x),bank,L.SEC,Counter()):
            by_time[j,actual].append((name,control))
        for (_,t),controls in by_time.items():
            weights(points,(name,t),controls)
            count[name] += 1
    assert [sum(n for k,n in count.items() if dates[k].startswith(d)) for d in ("20","23")]==[87,64]
    return {"S19A":base,"May":may,"screen":screened,"matched":(60000,on,points,count,dates)}

def flags(times,left,lo,hi,step):
    """Bit j is one if phase j produces any onset in (lo,hi]."""
    mask = 0
    for t in times:
        start,residue = divmod(t-left,step)
        first = max(0,(lo-left-residue)//step+1)
        last = min(M-1,(hi-left-residue)//step)
        if first>last:
            continue
        run = (1<<(last-first+1))-1
        bits = run<<((first-start)%M)
        mask |= (bits | (bits>>M)) & ((1<<M)-1)
    return mask


def vectors(masks):
    return np.unpackbits(np.frombuffer(b"".join(v.to_bytes(25,"little") for v in masks),
                                       dtype=np.uint8).reshape(-1,25),
                         axis=1,bitorder="little").astype(float)


def direct(events,points,ticks):
    # Independent direct lookup at all weighted moments on this unit.
    e = sorted(events)
    return sum(w for t,w in points.items() if
               bisect_right(e,t*100-ticks)<bisect_right(e,t*100-ticks//5))


def one(unit,onsets,points,sec,offset,rng):
    # Hundredfold integer rescaling makes both 10 and 200 ms exact, even on
    # the May worksheets' power-of-two clock.
    ticks = sec*100
    step,span,origin = sec,2*ticks,offset*ticks
    blocks = defaultdict(list)
    for t in onsets:
        t *= 100
        blocks[(t-origin)//span].append(t)
    terms = defaultdict(Counter)
    total = 0.
    for t,w in points.items():
        if not w:
            continue
        lo,hi = 100*t-ticks,100*t-ticks//5
        idx = (lo-origin)//span
        left = origin+idx*span
        a = flags(blocks.get(idx,()),left,lo,hi,step)
        b = flags(blocks.get(idx+1,()),left+span,lo,hi,step)
        if not (a or b):
            continue
        p,q = a.bit_count()/M,b.bit_count()/M
        total += w*(p+q-p*q)
        # Use the *same* rotation for every appearance of every onset.
        if not a:
            terms[idx+1][b,0] += w
        else:
            terms[idx][a,b] += w
    # Simulate the sum by evaluating each adjacent-block contribution at its
    # two shared phase indices. Column zero is the observed rotation.
    sim = np.zeros(DRAWS+1)
    direct_events = [[] for _ in range(4)]
    prior = None
    def phases(k):
        z = rng.integers(0,M,DRAWS+1,dtype=np.int32)
        z[0] = 0
        left = origin+k*span
        for a in blocks.get(k,()):
            for j in range(len(direct_events)):
                direct_events[j].append(left+(a-left+step*int(z[j]))%span)
        return z
    # Include occupied blocks that contribute no active terms in direct checks.
    for k in sorted(set(terms)|set(blocks)):
        if prior!=k:
            first = phases(k)
        else:
            first = second
        second = phases(k+1)
        prior = k+1
        if k not in terms:
            continue
        vals = terms[k]
        a = vectors([x for x,y in vals])
        w = np.array(list(vals.values()))
        single = w @ a
        sim += single[first]
        if any(y for x,y in vals):
            b = vectors([y for x,y in vals])
            # Pairs of phase indices. Only add the later hit when the earlier missed.
            extra = (w[:,None]*(1-a)).T @ b
            sim += extra[first,second]
    for j,e in enumerate(direct_events):
        assert len(e)==len(onsets)
        truth = direct(e,points,ticks)
        assert abs(truth-sim[j])<1e-8,(unit,j,truth,sim[j])
    return total,sim


def show(label,data,output,units,details=True):
    sec,on,points,counts,dates = data
    n = sum(counts[u] for u in units)
    if not n:
        return
    ex = 100*sum(output[u][0] for u in units)/n
    values = 100*sum(output[u][1] for u in units)/n
    obs,draws = values[0],values[1:]
    sd = draws.std()
    assert abs(draws.mean()-ex)<6*sd/np.sqrt(DRAWS)+1e-8
    residual = obs-ex
    tail = (1+np.sum(draws>=obs-1e-9))/(1+DRAWS)
    low,high = np.quantile(draws,[.025,.975],method="higher")
    if details:
        print(label,n,"obs expected residual",np.round([obs,ex,residual],6),
              "range",np.round([low,high],6),"tail",round(tail,6),
              "sim",round(draws.mean(),6),"pass",int(obs>high+1e-9),flush=True)
    return residual


def run(args):
    ds = datasets(*args)
    for offset in (0,1):
        rng = np.random.default_rng(21902+offset)
        for name,data in ds.items():
            print(name,"grid",offset)
            sec,on,points,counts,dates = data
            # Include any control-only units in their own tag/date.
            units = sorted(points)
            output = {u:one(u,on[u],points[u],sec,offset,rng) for u in units}
            show(name,data,output,units)
            if name=="S19A":
                show("omit sw061b",data,output,[u for u in units if u!="sw061b"])
            residuals = {}
            for date in sorted(set(dates[u] for u in units)):
                sub = [u for u in units if dates[u]==date]
                residuals[date] = show(date,data,output,sub,name!="S19A")
            if name=="S19A":
                print("date residuals",[(d,round(r,4)) for d,r in residuals.items() if r is not None])


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    run(list(map(Path,sys.argv[1:])))
