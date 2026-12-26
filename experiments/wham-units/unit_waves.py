"""Peleng S2. Private W v1.1 layout. Run python -I -B unit_waves.py."""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import json
from importlib.metadata import version
import numpy as np
import torch
from sklearn.metrics import adjusted_rand_score
from threadpoolctl import threadpool_limits

import clock_check as wc
from unit_checks import (check, metadata, save, FAMILIES, VIEWS, states, stability,
                         component, boundaries, fit_codes)
from native import load_model
FS = wc.FS
CUTOFF = 12*FS
ADVANCE = 19294
N = 10*FS
TYPES = ("H","D","A")

def signal_record(f,i):
    rng = np.random.default_rng([26122652,f,i])
    t = np.arange(13*FS)/FS
    z = None
    if f==0:
        z = states(rng,130)
        freq = np.repeat(2500.+580*z,FS//10)
    if f==1:
        freq = 4530+2030*np.sin(2*np.pi*.23*t+rng.uniform(0,2*np.pi))
    if f<2:
        phase = rng.uniform(0,2*np.pi)+2*np.pi*np.r_[0,np.cumsum(freq[:-1])]/FS
        src = np.sqrt(2)*np.sin(phase)
    else:
        src = rng.normal(size=len(t))
    a = .06*src+.01*rng.normal(size=len(t))
    b = .06*src+.01*rng.normal(size=len(t))
    bg = .01*rng.normal(size=len(t))
    return a,b,bg,z[70:110] if z is not None else None

def acoustics(x):
    # Four whole bands and four modulation features from the W v1.0 prescription.
    v = x.reshape(40,10,160)
    power = abs(np.fft.rfft(v,axis=-1))**2/160**2
    hz = np.fft.rfftfreq(160,1/16000)
    edges = np.linspace(2000,7500,5)
    bands = np.stack([power[:,:,(hz>=a)&(hz<b)].sum(2)
                      for a,b in zip(edges,edges[1:])],axis=-1)
    total = np.log(np.maximum(1e-12,bands.sum(-1)))
    return np.c_[np.log(np.maximum(1e-12,bands.mean(1))),total.mean(1),total.std(1),
                 total.max(1)-np.median(total,axis=1),np.abs(np.diff(total,axis=1)).mean(1)]

def inputs(a,b,bg,view):
    delta = ADVANCE if view=="earlier" else 0
    start = CUTOFF-N-delta
    x = wc.canonical((b if view=="receiver" else a)[start:])
    if view=="added":
        noise = wc.canonical(bg[start:])
        x += noise*(np.linalg.norm(x)/np.linalg.norm(noise))*10**(-6/20)
    # Half ties down. The original interior remains at the same absolute time.
    begin = 5*16000+(2*delta*16000+FS-1)//(2*FS)
    return x,acoustics(x[begin:begin+64000]),delta

@torch.inference_mode()
def extract(codec,coarse,adapter,a,b,bg,view):
    x,A,delta = inputs(a,b,bg,view)
    y = torch.from_numpy(adapter.codec_input(x)).reshape(1,1,N)
    codes = codec.encode(y,FS)["codes"][:,:4]
    lat = coarse.embedding.from_codes(codes,codec)
    _,stack = coarse(lat,return_activations=True)
    check(list(stack.shape)==[20,1,575,1280] and torch.isfinite(stack).all(),"readout")
    H,D = stack[9,0],lat[0].T
    bins,_ = wc.clock(H.shape[0],codec.sample_rate,int(codec.hop_length),delta)
    def pool(t):
        return torch.stack([t[ids].mean(0) for ids in bins]).numpy().astype(float)
    return {"A":A,"D":pool(D),"H":pool(H)}

def diagnose(rows,truth):
    reports={}
    for kind in TYPES:
        training = np.stack([v["clean"][kind] for v in rows[:3]])
        codes = fit_codes(training)
        labels = {view:codes.labels(np.stack([v[view][kind] for v in rows[3:]]))
                  for view in ("clean",*VIEWS)}
        clean = labels["clean"]
        counts = [len(boundaries(x)) for x in clean]
        st = {k:stability([component(x[None],y[None]) for x,y in zip(clean,labels[k])])
              for k in VIEWS}
        ok = all(r["pass"] for r in st.values())
        out = dict(cuts=counts,median_cuts=float(np.median(counts)),views=st,stable=ok)
        if truth:
            expected = np.stack(truth)
            scores=[component(x[None],y[None]) for x,y in zip(clean,expected)]
            ari=float(adjusted_rand_score(expected.ravel(),clean.ravel()))
            f1=float(np.median([k["f1"] for k in scores]))
            out.update(ari=ari,truth_f1=f1,recovery=ok and ari>=.50 and f1>=.60,
                       true_changes=[r["nalt"] for r in scores])
            alt = codes.labels(rows[3]["tail"][kind][None])
            check(np.array_equal(alt[0],clean[0]),"cutoff labels")
        reports[kind]=out
    return reports

def main():
    check(json.loads((ROOT/"unit-checks.json").read_text(encoding="utf8"))["controls"]["rank_rejected"],
          "S1 required")
    for f,sha in wc.SOURCES.items():
        check(wc.digest((ROOT/f).read_text(encoding="utf8").encode())==sha,f)
    check(wc.digest((ROOT/"clock_check.py").read_text(encoding="utf8").encode())==
          "68d11d18a86570d69da068ea0da8b276a7b42adc2786cfb08c7f8a96b08d3dbe","W1.1")
    check({p:version(p) for p in wc.ENV}==wc.ENV,"W3 build")
    torch.manual_seed(260126)
    torch.set_num_threads(4)
    torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True)
    adapter=wc.adapter()
    codec,coarse,weights=load_model(ROOT)
    check(weights["coarse"]["adapters"]==weights["coarse"]["effective_adapters"]==100,"LoRA")
    report=dict(metadata=metadata("unit_waves.py"),families={})
    used=0
    for f,name in enumerate(FAMILIES):
        rows,truth=[],[]
        for i in range(6):
            a,b,bg,z=signal_record(f,i)
            views=("clean",) if i<3 else ("clean",*VIEWS)
            row={view:extract(codec,coarse,adapter,a,b,bg,view) for view in views}
            used+=len(views)
            if i>=3 and z is not None:
                truth.append(z)
            if f==0 and i==3:
                tail=a.copy()
                tail[CUTOFF:]=np.random.default_rng(26122655).normal(size=FS)
                row["tail"]=extract(codec,coarse,adapter,tail,b,bg,"clean")
                used+=1
                for k in TYPES:
                    check(row["tail"][k].tobytes()==row["clean"][k].tobytes(),"future leak")
            rows.append(row)
            print(name,i+1,"inputs",used,flush=True)
        with threadpool_limits(1):
            report["families"][name]=diagnose(rows,truth)
        save("unit-waves-progress.json",report)
    check(used==46,"pass count")
    r=report["families"]
    report.update(inputs=used,cutoff=True,separated=bool(
        r["discrete"]["H"]["recovery"] and not r["continuous"]["H"]["stable"]
        and not r["noise"]["H"]["stable"]))
    save("unit-waves.json",report)
    print("S2 complete. Diagnostic separation:",report["separated"],flush=True)

if __name__=="__main__":
    main()
