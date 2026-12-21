"""Label-free conflict check for inferred own calls, using #1056's estimator."""
from collections import Counter,defaultdict
from hashlib import sha256
from itertools import combinations,pairwise
from pathlib import Path
from statistics import median
import subprocess
import sys

import numpy as np
import soundfile as sf

sys.path.insert(0,str(Path(__file__).resolve().parent))
import pulse_listeners as prior

SCORER = "6ebd0ee5aa34e883220f21708a5fb6c9b1c3f464f3d26236dfc87cc9a7e323a3"


def resolve(own,times,trim):
    runs = sorted((times[r][-1]-trim,times[r][0]+trim,r) for r in own
                  if times[r][-1]-times[r][0]>2*trim)
    selected = []
    for end,start,r in runs:
        if not selected or start>=selected[-1]:
            selected.append(end)
    # Longest path on the interval order, versus earliest available finish.
    length = {}
    for end,start,r in runs:
        length[r] = 1+max((length[k] for e,_,k in runs if e<=start),default=0)
    assert len(selected)==max(length.values(),default=0)
    pairs = {(min(i,j),max(i,j)) for (a,b,i),(c,d,j) in combinations(runs,2)
             if max(b,d)<min(a,c)}
    width = max((sum(d<=start<c for c,d,_ in runs) for _,start,_ in runs),default=0)
    return pairs,len(runs)-len(selected),width


def support(power,base,marks,shift):
    peaks = []
    for t in marks:
        i = round((t+shift)*prior.RATE)
        if i<120 or i+120>=len(power):
            return False
        best = i-120+int(power[i-120:i+121].argmax())
        verify = max(range(i-120,i+121),key=power.__getitem__)
        assert best==verify
        peaks.append(power[best])
    return min(peaks)>=100*base


def inspect(info,groups,times,signal):
    power = signal**2
    base = np.median(power)
    assert base>0
    results = Counter()
    examples = []
    for slot,g in enumerate(groups):
        pairs,drop,width = resolve(g.own,times,0.)
        robust,cost,peak = resolve(g.own,times,.05)
        assert robust<=pairs
        assert robust=={(i,j) for i,j in pairs if min(times[i][-1],times[j][-1])-
                        max(times[i][0],times[j][0])>.1}
        results.update(dict(overlap=len(pairs),omit=drop,trimmed=len(robust),omit_trim=cost,
                            positive=int(bool(pairs)),persistent=int(bool(robust))))
        results["width"] = max(results["width"],width)
        print("check",info,slot,"pairs/drop/width",len(pairs),drop,width,len(robust),cost,peak)
        for i,j in sorted(pairs):
            u,v = times[i],times[j]
            shared = (max(u[0],v[0]),min(u[-1],v[-1]))
            inside = min(sum(shared[0]<=t<=shared[1] for t in h) for h in (u,v))
            sep = min(abs(x-y) for x in u for y in v)
            gap = min(y-x for h in (u,v) for x,y in pairwise(h))
            similar = len(u)==len(v) and max(abs(x-y) for x,y in zip(np.diff(u),np.diff(v)))<=.002
            eligible = (i,j) in robust and inside>=2 and min(sep,gap)>.015 and not similar
            success = [eligible and support(power,base,u+v,k) for k in (0.,.025,-.025)]
            results.update(dict(geometry=int(eligible),power=int(success[0]),
                                plus=int(success[1]),minus=int(success[2])))
            examples.append((i,j,success,(i,j) in robust))
            if eligible:
                print("train",info,i,j,"overlap_ms distance_ms",round(1000*(shared[1]-shared[0]),4),
                      round(1000*sep,4),inside,"power",*[int(z) for z in success])
    return results,examples


def assign(api,codas,strict):
    rule = api.STRICT if strict else api.PRIMARY
    selected = []
    for mu,_ in api.listeners(list(codas.values()),rule):
        roles = {r:api.role(v,mu,rule[-1]) for r,v in codas.items()}
        selected.append(prior.Listener(mu,{r for r in roles if roles[r]=="own"},
                                      {r for r in roles if roles[r]=="cue"}))
    other = prior.listeners({r:v["ipi"] for r,v in codas.items() if v["reliable"]},strict)
    assert selected==other
    return selected


def run(folder,source):
    pins = prior.sources(folder)
    if sha256((folder/"remote_shortage.py").read_bytes()).hexdigest()!=SCORER:
        raise ValueError("unexpected #1056 scorer")
    sys.path.insert(0,str(folder.resolve()))
    import remote_shortage as api
    assert api.S04_CLIPS==[("sw"+k,v) for k in prior.CLIPS for v in prior.CLIPS[k]]
    counts,errors = defaultdict(list),defaultdict(list)
    for tag,no in api.S04_CLIPS:
        name = f"{tag}_Coda_{no}"
        signal,times,sheet = prior.read(source,pins,name)
        path = source/(name+".flac")
        pcm,rate = sf.read(path,dtype="int16")
        alt = subprocess.check_output(["ffmpeg","-nostdin","-v","error","-i",str(path),"-f","s16le","-"])
        assert np.array_equal(pcm,np.frombuffer(alt,"<i2")) and rate==prior.RATE
        y,hz = api.prep(path)
        np.testing.assert_allclose(y,signal/32768,atol=1e-10,rtol=0)
        codas = {r:api.coda(y,hz,t) for r,t in times.items()}
        assigned = {}
        for strict in [False,True]:
            groups = assign(api,codas,strict)
            results,examples = inspect(name+" "+str(strict),groups,times,y)
            assigned[strict] = groups,results,examples
        # Consult the annotation labels only after forming the overlap statistics.
        labels = {r:sheet.cell_value(r-1,1) for r in times}
        stable = [v["halves"] for v in codas.values() if v["halves"] and None not in v["halves"]]
        errors[tag[2:5]].extend(abs(a-b) for a,b in stable)
        for strict,(groups,results,examples) in assigned.items():
            info = name+" "+str(strict)
            total = prior.audit(groups,labels,times,info)
            total["reliable"] = sum(c["reliable"] for c in codas.values())
            total.update(results)
            for i,j,passing,robust in examples:
                both = labels[i]==labels[j]==1
                total["wearer_pair"] += both
                total["wearer_trim"] += robust and both
                if passing[0]:
                    print("power_labels",info,i,j,int(labels[i]),int(labels[j]),
                          *[round(codas[k]["ipi"],6) for k in (i,j)])
                total["strong"] += passing==[True,False,False] and not both
            counts[strict,tag[2:5]].append(total)
    for strict in (False,True):
        for day in ["140","143","all"]:
            rows = [c for (k,d),values in counts.items() if k==strict and day in ("all",d) for c in values]
            diff = [x for d,items in errors.items() if day in ("all",d) for x in items]
            total = Counter()
            for row in rows:
                total.update(row)
            total["width"] = max(row["width"] for row in rows)
            print("total",strict,day,"precision",len(diff),median(diff) if diff else None,dict(total))


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
