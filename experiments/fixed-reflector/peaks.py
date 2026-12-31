"""Independent pressure-peak lookup at 36 prespecified times and four displacements."""
import csv
import hashlib
from pathlib import Path
import sys

import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import plane
import rates
import timing

OFFSETS = (0,-4000,-2000,2000,4000)
PAIRS = {"230":("B6101735","A911000"),"446":("B7992945","A2758737")}


def find(f,target):
    # Local int64 sums: 12 * 4 * (2**24-1)**2 < 2**54.
    n = 512
    f.seek(target-n-7)
    x = f.read(2*n+13,dtype="int32",always_2d=True)
    assert x.shape==(2*n+13,4) and (x%256==0).all()
    z = x.astype(np.int64)//256
    rails = int(np.count_nonzero((z==-(2**23)) | (z==2**23-1)))
    power = (np.diff(z,axis=0)**2).sum(axis=1)
    energy = np.convolve(power,np.ones(12,dtype=np.int64),"valid")
    assert len(energy)==2*n+1
    j = int(energy.argmax())
    top = int(energy[j])
    med = int(np.partition(energy,n)[n])
    assert med>0 and top>0
    db = 10*np.log10(top/med)
    ties = int((energy==top).sum())
    local = (energy>=np.r_[-1,energy[:-1]]) & (energy>=np.r_[energy[1:],-1])
    alt = local & (abs(np.arange(2*n+1)-j)>64)
    other = int(np.max(energy[alt],initial=0))
    rival = other*10**.3>=top
    hit = abs(j-n)<=64 and top>=100*med and rails==0 and ties==1
    return (target+j-n,hit,bool(hit and not rival),db,rails,ties,int(rival))


def extract(folder,events):
    results = {}
    with (HERE/"audio.tsv").open(encoding="ascii") as f:
        roster = list(csv.DictReader(f,delimiter="\t"))
    assert len(roster)==4
    for rec in roster:
        g,s = rec["file"],rec["station"]
        filename = rec["name"]
        path = Path(folder)/filename
        group = [r for r in events if r["file"]==g]
        assert {(r["name"],r["sha256"],r["day"]) for r in group if r["station"]==s}=={
            (filename,rec["sha256"],rec["day"])}
        with path.open("rb") as raw:
            assert hashlib.file_digest(raw,"sha256").hexdigest()==rec["sha256"]
        with sf.SoundFile(path) as f:
            assert (f.samplerate,f.channels,f.subtype,f.format)==(16000,4,"PCM_24","FLAC")
            print("source",filename,path.stat().st_size,len(f))
            for r in group:
                local = s==r["station"]
                start = 0 if s=="A" else 2
                t = timing.times(r,True)[start:start+2]
                for i in range(1 if local else 2):
                    k = (g,r["id"],s,i)
                    assert k not in results
                    results[k] = recs = {}
                    for offset in OFFSETS:
                        peak,ok,strict,db,rail,ties,rival = find(f,t[i]+offset)
                        recs[offset] = (peak,ok,strict)
                        if offset==0:
                            print("target",g,r["id"],s,"merged" if local else i+1,
                                  t[i],peak,peak-t[i],f"{db:.2f}",rail,ties,rival,int(ok),int(strict))
    assert len(results)==36
    return results


def measure(group,results):
    group.sort(key=lambda r:timing.times(r,False)[0])
    ids = [r["id"] for r in group]
    g = group[0]["file"]
    for label,subset in (("file",ids),("pair",PAIRS[g])):
        ticks = [[results[g,i,s,0][0] for s in "AB"] for i in subset]
        obs = [(a[0],b[0]) for a,b in ticks]
        recovered = all(x[1] for pair in ticks for x in pair)
        strict = all(x[2] for pair in ticks for x in pair)
        for ms in (4,8):
            env = rates.envelope(obs,ms*16)
            print(label,g,ms,"all recovered",recovered,"strict",strict,"m/s free + bounded",
                  rates.floorbound(env,False),rates.floorbound(env,True),
                  "verified >20",*(recovered and not rates.passes(env,20000,b) for b in (False,True)))
            for k,(_,_,i,j,x,y) in zip("LU",env,strict=True):
                print("constraint",g,label,ms,k,subset[i],subset[j],x,y)


def main(folder):
    assert __debug__
    events,_ = plane.inputs(folder)
    out = extract(folder,events)
    print("target columns: file id receiver role nominal observed shift dB rails ties rival recovered strict")
    for offset in OFFSETS:
        print("offset",offset,"of",len(out),"hit strict",*(sum(v[offset][k] for v in out.values()) for k in (1,2)))
    for g in PAIRS:
        measure([r for r in events if r["file"]==g],out)


if __name__=="__main__":
    main(*sys.argv[1:])
