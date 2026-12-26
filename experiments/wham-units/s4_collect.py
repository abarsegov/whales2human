"""S4 offline extractor, no acquisition or access to field audio.
python -I -B s4_collect.py development
"""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import os
import json
import hashlib
import time
import numpy as np
from s4_engine import Encoder, RATE, CUT, ADVANCE, band, require
from s4_source import record

CACHE=ROOT/"s4_cache"
TIMES=np.arange(12,109,4)*RATE
DIAG=np.array([2,12,22])
VIEWS=("clean","earlier","receiver","added","background","background_receiver")
DIGESTS={"s4_engine.py":"6d6a30befa22c766bb17c5b237e184f9ba25bcfeddbdde0682a900c677df0ade",
         "s4_source.py":"7bc1dfdc1fb1c928d248ba033fc1206f25885a0d147da597a30e5b6c5a01369e",
         "clock_check.py":"68d11d18a86570d69da068ea0da8b276a7b42adc2786cfb08c7f8a96b08d3dbe",
         "native.py":"cb22b8a4b6747c3040367c6e8b9de00517314dc44fdff4300817beb7935ba21f",
         "checked_weights.py":"8ec6519a50619093303af2a4e94059c04a1ff4b60389cb339a44408d8ea047bb",
         "synthetic.py":"d1448ab1a81026bb929b8fdef9d16ccf1c0b73ac2a1d031ee87e50ee9555671a"}
def sha(data):
    return hashlib.sha256(data).hexdigest()

def features(x):
    frames=x.reshape(-1,10,160)
    power=np.abs(np.fft.rfft(frames,axis=2))**2/160**2
    u=np.fft.rfftfreq(160,d=1/RATE)
    edges=np.linspace(2000,7500,5)
    bands=np.stack([power[:,:,(u>=lo)&(u<hi)].sum(axis=2)
                    for lo,hi in zip(edges[:-1],edges[1:])],axis=2)
    e=np.log(np.maximum(bands.sum(2),1e-12))
    return np.c_[np.log(np.maximum(bands.mean(1),1e-12)),e.mean(1),e.std(1),
                 e.max(1)-np.median(e,axis=1),np.abs(np.diff(e,axis=1)).mean(1)]

def target(x,start):
    y=x[start:start+RATE]
    require(len(y)==RATE,"incomplete target")
    return features(band(y))[:,:4].reshape(40)

def prefix(r,t,view):
    early=ADVANCE if view=="earlier" else 0
    start=t-CUT-early
    src={"receiver":"b","background":"bga","background_receiver":"bgb"}.get(view,"a")
    x=band(r[src][start:start+CUT])
    if view=="added":
        bg=band(r["bga"][start:start+CUT])
        x+=bg*np.sqrt(np.mean(x*x)/np.mean(bg*bg))*10**(-6/20)
    require(x.shape==(CUT,) and np.isfinite(x).all(),"input")
    return x

def case(r,t,view,f):
    x=prefix(r,t,view)
    j=5*RATE+(ADVANCE if view=="earlier" else 0)
    acoustic=features(x)
    interior=features(x[j:j+4*RATE])
    if view!="earlier":
        require(np.array_equal(acoustic[50:90],interior),"acoustic indexing")
    dst={"receiver":"a","background":"bgb","background_receiver":"bga"}.get(view,"b")
    start=t+RATE//4
    info=dict(A=acoustic,I=interior,y=target(r[dst],start))
    if view=="clean":
        centers=(t-5*RATE)+np.arange(40)*(RATE//10)+RATE//20
        p=r["period"]
        info["truth"]=(((centers+r["offset"])%p)*8//p if f==0 else np.full(40,-1))
        previous=[k for k in range(start-p,t-CUT-1,-p) if k+RATE<=t]
        require(len(previous)>=2 and min(previous)>=t-CUT,"oracle time")
        info["oracle"]=np.mean([target(r["a"],s) for s in previous],axis=0)
    return x,info

def collect(enc,r,view,indices,f,verify=False):
    cases=[case(r,int(TIMES[j]),view,f) for j in indices]
    result={key:np.stack([info[key] for _,info in cases]) for key in cases[0][1]}
    if view=="clean":
        result["ratio"]=np.array(np.sqrt(np.mean(band(r["a"])**2)/np.mean(band(r["bga"])**2)))
    x=[q[0] for q in cases]
    early=view=="earlier"
    if verify:
        t=12*RATE
        alt={**r,"a":r["a"].copy()}
        alt["a"][t:]=np.random.default_rng(26122662).normal(size=len(alt["a"])-t)
        replaced,info=case(alt,t,view,f)
        require(np.array_equal(x[0],replaced) and
                all(np.array_equal(result[key][0],info[key]) for key in ("A","I","oracle")),
                "cutoff feature leak")
    out=[]
    for k in range(0,len(x),2):
        pair=[x[k],x[min(k+1,len(x)-1)]]
        parts=enc.encode(pair,early)
        if verify and k==0:
            repeated=enc.encode([replaced,pair[1]],early)
            require(all(np.array_equal(parts[h],repeated[h]) for h in parts),"cutoff model leak")
        out.append(parts)
    for key,d in (("H",1280),("D",32)):
        result[key]=np.concatenate([p[key] for p in out])[:len(x)]
        require(result[key].shape==(len(x),40,d),"pooled output")
    require(all(np.isfinite(y).all() for y in result.values()),"array")
    result["positions"]=np.asarray(indices)
    return result

def check_source(r):
    for key in ("a","b","bga","bgb"):
        y=r[key]
        require(y.shape==(120*RATE,) and np.isfinite(y).all() and np.abs(y).max()<1,"source")
    return sha(r["centers"].tobytes()+r["bga"].tobytes()+r["bgb"].tobytes()+
               np.array([r["period"],r["offset"]]).tobytes())

def write(path,data,stamp):
    require(not path.exists(),"would overwrite cache")
    tmp=path.with_suffix(".tmp")
    with tmp.open("wb") as stream:
        np.savez(stream,**data)
    tmp.replace(path)
    path.with_suffix(".json").write_text(json.dumps(dict(**stamp,digest=sha(path.read_bytes()))))

def read(path,stamp):
    meta=json.loads(path.with_suffix(".json").read_text())
    require(all(meta[k]==v for k,v in stamp.items()) and sha(path.read_bytes())==meta["digest"],"cache")
    with np.load(path,allow_pickle=False) as saved:
        return dict(saved)

def main(stage,families):
    require(stage in ("development","extended","new"),"mode")
    for name,d in DIGESTS.items():
        require(sha((ROOT/name).read_text(encoding="utf8").encode())==d,name)
    src=sha(Path(__file__).read_text(encoding="utf8").encode())
    CACHE.mkdir(exist_ok=True)
    start=time.monotonic()
    enc=Encoder("cuda")
    ids=range(16) if stage!="new" else range(16,40)
    for f in families:
        require(f in (0,1,2),"family")
        if stage!="development":
            file=ROOT/("s4-dev-"+str(f)+".json" if stage=="extended" else "s4-full-"+str(f)+".json")
            require(json.loads(file.read_text())["advanced"],"no eligible contrast")
        for i in ids:
            r=record(f,i)
            nuisance=check_source(r)
            stamp={"implementation":src,"matched":nuisance,"f":f,"i":i}
            if f:
                companion=CACHE/f"f0-i{i:02d}-clean.json"
                if companion.exists():
                    require(json.loads(companion.read_text())["matched"]==nuisance,"unmatched draws")
            for view in (VIEWS[:4] if stage=="development" else VIEWS):
                diagnostic=stage=="development" and view!="clean"
                suffix="-full" if stage=="extended" and view in VIEWS[1:4] else ""
                path=CACHE/f"f{f}-i{i:02d}-{view}{suffix}.npz"
                st=dict(**stamp,view=view)
                if path.exists():
                    read(path,st)
                    continue
                if suffix:
                    prior=read(CACHE/f"f{f}-i{i:02d}-{view}.npz",st)
                    idx=np.setdiff1d(np.arange(25),DIAG)
                    more=collect(enc,r,view,idx,f)
                    order=np.argsort(np.r_[prior["positions"],more["positions"]])
                    data={k:np.concatenate((prior[k],more[k]))[order] for k in prior}
                else:
                    data=collect(enc,r,view,DIAG if diagnostic else np.arange(25),f,
                                 verify=(i==0 and view=="clean"))
                write(path,data,st)
            elapsed=time.monotonic()-start
            size=sum(p.stat().st_size for p in CACHE.glob("*.npz"))
            require(elapsed<8*3600 and size<5*2**30,"resource ceiling")
            print(stage,"family",f,"component",i,"seconds",round(elapsed,1),"MiB",size//2**20,flush=True)
    print("complete",stage,flush=True)

if __name__=="__main__":
    main(sys.argv[1],[int(k) for k in sys.argv[2:]] or [0,1,2])
