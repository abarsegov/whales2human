"""Matched pulse probes. See may-risk-audio-plan.md for the design."""
import hashlib
import runpy
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np


def pin(path,expected):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=expected:
        raise ValueError("Input mismatch for "+path.name)
    return raw


def selected(probe,root):
    # Run the pinned selection and detector. Defer audio hashing to the selected
    # files so replay requires only the 11 scored FLACs. FFmpeg decodes those.
    pins = probe.with_name("files.sha256")
    pin(pins,"eafbf73d631ded17b92aed2ff31c1438aa707f1bd9c700850bd39706a88de23c")
    source = pin(probe,"85780131648b048e02add2d45338b75693f612b9865e15d2e79d5a7ba3554f93").decode()
    part = source[:source.index("MODELS =")]
    part = part.replace("import soundfile as sf","")
    old = "if sha256(path.read_bytes()).hexdigest() != digest:"
    assert part.count(old)==1
    part = part.replace(old,'if path.suffix != ".flac" and sha256(path.read_bytes()).hexdigest() != digest:')
    api = {"__file__":str(probe),"__name__":"__main__"}
    exec(compile(part,"#908 score.py","exec"),api)
    use = api["read"](root)
    assert len(use)==11
    print("selected",sorted(use))
    return api,use,{Path(p).name:h for h,p in (s.split() for s in pins.read_text().splitlines())}


def data(may,root):
    pin(may,"cd6cf16cc94828861b08ef7ad83262b9a848a5bdcc0ba7dc2073e9fca93608b8")
    pin(may.with_name("lead_placebo.py"),"a15873890d4d11588d5b2f38499c1ccecc32c08920fcf6fd76f5e1b656cb533c")
    pin(may.with_name("inputs.sha256"),"1adef0b722b52b61235717c3a09cc25107e02c18f135b1fc55a821721643c78b")
    m = runpy.run_path(str(may))
    L = m["L"]
    rows = m["load"](root)
    L.flag_duplicates(rows,m["DATES"])
    ivs,_ = L.build_intervals(rows,m["DATES"])
    by_unit = defaultdict(list)
    for w in rows:
        by_unit[w.unit].append(w)
    units = {u:L.Tag(rs) for u,rs in by_unit.items()}
    sets = L.risk_sets(ivs,units,[(-1,0)])
    o,e = L.o_e(sets,0)
    print("interval gate",len(ivs),len(sets),o,e)
    assert (len(ivs),len(sets),o)==(258,248,53) and abs(e-28.14)<.01
    return ivs,L.SEC


def read_audio(path,expected):
    pin(path,expected)
    fmt = subprocess.check_output(["ffprobe","-v","error","-select_streams","a:0",
        "-show_entries","stream=codec_name,sample_rate,channels,bits_per_raw_sample",
        "-of","csv=p=0",str(path)],text=True).strip()
    assert fmt=="flac,60000,1,16",fmt
    raw = subprocess.check_output(["ffmpeg","-nostdin","-v","error","-i",str(path),
                                  "-f","s16le","-"])
    return np.frombuffer(raw,"<i2").astype(np.int32)

from fractions import Fraction
from statistics import mean

MS = 60
EDGE = 1100*MS
OFFSETS = np.arange(225,1000,50)*MS


def day(name):
    return 20 if name.startswith("sw140") else 23


def prepare(probe,may,root):
    api,use,pins = selected(probe,root)
    ivs,unit = data(may,root)
    chunks = {}
    totals = defaultdict(Counter)
    for name,(path,calls) in sorted(use.items()):
        x = read_audio(path,pins[path.name])
        a = [m for m in calls if m.role==0]
        b = [m for m in calls if m.role==1]
        result = api["assay"](x,calls,a,b,False)
        totals[day(name)].update(result["full"])
        chunks[name] = (x,calls,[r for r in ivs if r[0]==name])
    for d,expected in [(20,(99,33568,28927,21675)),(23,(74,13728,11407,9670))]:
        aggregate = tuple(totals[d][k] for k in ("centers","trials","pre","post"))
        print("baseline",d,aggregate,flush=True)
        assert aggregate==expected
    return api,chunks,unit


def brute(x,t,pulse):
    # Mix the complete window, including the noise band and surrounding peaks.
    def evidence(v):
        slope = np.abs(np.diff(v))
        peak = slope[50*MS:].argmax()
        cut = 12*max(1,np.median(slope[:50*MS]))
        return peak if abs(peak-25*MS)<=5*MS and slope[50*MS+peak]>=cut else None
    window = x[t-75*MS-1:t+25*MS+1].copy()
    if evidence(window) is not None:
        return False
    window[70*MS+1:80*MS+2] += pulse
    p = evidence(np.clip(window,-32768,32767))
    return p is not None and abs(p-(20*MS+1+np.argmax(abs(np.diff(pulse)))))<=MS


def sites(x,calls,api):
    a = [m.t for m in calls if m.role==0]
    b = np.array([t for m in calls if m.role==1 for t in m.times])
    times = np.array([t for m in calls for t in m.times])
    isolated = [t for t in a if 75*MS<=t<=len(x)-75*MS and
                (np.abs(times-t)<=25*MS).sum()==1]
    waveforms = [api["pulse"](x,t) for t in isolated]
    return np.array(a),b,np.array(isolated),np.array(waveforms)


def matched(ivs,length,bank,unit,flow):
    def frame(t):
        return round(Fraction(t*60000,unit))
    for j,(_,origin,gap,event,*_) in enumerate(ivs):
        if not event:
            continue
        flow["events"] += 1
        actual = frame(origin+gap)
        if not EDGE<=actual<=length-EDGE:
            flow["edge_target"] += 1
            continue
        count = 0
        for k,(_,base,duration,*_) in enumerate(ivs):
            if j==k or duration<=gap:
                continue
            flow["possible"] += 1
            control = frame(base+gap)
            if not EDGE<=control<=length-EDGE:
                flow["edge_comparison"] += 1
                continue
            use = (abs(bank-actual)>EDGE) & (abs(bank-control)>EDGE)
            if not use.any():
                flow["no_common_donor"] += 1
                continue
            count += 1
            flow["matched_pairs"] += 1
            flow["donor_pairs"] += int(use.sum())
            yield j,k,actual,control,use
        flow["matched_events" if count else "no_control"] += 1


def scores(x,calls,ivs,unit,api):
    other,own,bank,pulses = sites(x,calls,api)
    flow = Counter()
    measures = defaultdict(list)
    sample = np.array([-1,1])*OFFSETS[:,None]
    gains = [np.rint(pulses*g).astype(np.int32) for g in (1,.5)]
    for j,k,actual,control,use in matched(ivs,len(x),bank,unit,flow):
        centers = np.array([actual,control])
        # Axes are offset, actual/control, before/after.
        coords = sample[:,None,:]+centers[None,:,None]
        clear = np.min(abs(coords[...,None]-own),axis=(1,2,3))>25*MS
        flow["clear_offsets"] += int(clear.sum())
        flow["no_clear_pair"] += int(not clear.any())
        dist = (other[None,None,:]-centers[:,None,None])*np.array([-1,1])[None,:,None]
        marked = ((dist>=200*MS)&(dist<1000*MS)).any(axis=2)
        measures["marks"].append((j,k,marked.astype(float)))
        for label,all_donors in zip(("full","half"),gains):
            donors = all_donors[use]
            hits = np.zeros(coords.shape,dtype=float)
            for pos,t in np.ndenumerate(coords):
                result = api["insert"](x,t,donors)[0]
                if flow["matched_pairs"]%37==1 and pos[0] in (0,7,15):
                    index = (j+k+int(t))%len(donors)
                    assert result[index]==brute(x,t,donors[index])
                    flow["spot_checks"] += 1
                hits[pos] = result.mean()
            measures[label].append((j,k,hits.mean(axis=0)))
            if label=="full" and clear.any():
                measures["clear"].append((j,k,hits[clear].mean(axis=0)))
    return flow,measures


def aggregate(rows):
    groups = defaultdict(list)
    for name,j,k,values in rows:
        groups[name,j].append(values)
    avg = np.mean([np.mean(v,axis=0) for v in groups.values()],axis=0)
    # Independent calculation giving each comparison inverse multiplicity weight.
    counts = Counter((n,j) for n,j,k,v in rows)
    for r,c in np.ndindex(2,2):
        weighted = sum(v[r,c]/counts[n,j] for n,j,k,v in rows)/len(counts)
        assert abs(weighted-avg[r,c]) < 1e-12
    b,a = avg[0]-avg[1]
    return len(groups),avg,np.array([b,a,b-a])


def report(by_day):
    for d,stats in sorted(by_day.items()):
        for label,rows in stats.items():
            names = sorted({n for n,j,k,v in rows})
            n,avg,delta = aggregate(rows)
            print(d,label,"events clips pairs",n,len(names),len(rows),
                  "actual before after / control before after",np.round(avg.ravel(),6),
                  "B A B-A",np.round(delta,6))
            if len(names)>1:
                removed = []
                for name in names:
                    sub = [r for r in rows if r[0]!=name]
                    removed.append(aggregate(sub)[2])
                print("omit ranges",np.round(np.min(removed,axis=0),6),
                      np.round(np.max(removed,axis=0),6))
                if label=="full":
                    for name,v in zip(names,removed):
                        print("omit",name,np.round(v,6))


def run(probe,may,root):
    if not __debug__:
        raise RuntimeError("Assertions required")
    api,chunks,unit = prepare(probe,may,root)
    by_day = defaultdict(lambda:defaultdict(list))
    totals = defaultdict(Counter)
    for name,(x,calls,ivs) in chunks.items():
        flow,measures = scores(x,calls,ivs,unit,api)
        print(name,dict(flow),flush=True)
        totals[day(name)].update(flow)
        for key,rows in measures.items():
            by_day[day(name)][key].extend((name,*r) for r in rows)
    for d,total in totals.items():
        print("flow",d,dict(total))
    report(by_day)


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
