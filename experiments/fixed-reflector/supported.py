"""Do verified pressure peaks alone still admit a 20 m/s timing track?"""
import csv
from itertools import product
from pathlib import Path
import sys

import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import peaks
import plane
import rates
import timing


def powers(folder,out):
    energy = {}
    with (HERE/"audio.tsv").open(encoding="ascii") as f:
        for rec in csv.DictReader(f,delimiter="\t"):
            with sf.SoundFile(Path(folder)/rec["name"]) as flac:
                for key,r in out.items():
                    if (key[0],key[2])!=(rec["file"],rec["station"]):
                        continue
                    f = r[0][0]
                    flac.seek(f-7)
                    x = flac.read(13,dtype="int32",always_2d=True).astype(np.int64)//256
                    energy[key] = int((np.diff(x,axis=0)**2).sum())
    assert set(out)==set(energy)
    return energy


def code(bits):
    return "".join(map(str,bits))


def compare(name,group,data,energy,strict):
    ids = [r["id"] for r in group]
    file = group[0]["file"]
    menus = []
    unsupported = []
    for label in ids:
        local = label[0]
        other = "B" if local=="A" else "A"
        m,ok,tight = data[file,label,local,0][0]
        menu = {}
        if (tight if strict else ok):
            for bit in (0,1):
                key = file,label,other,bit
                t,ok,tight = data[key][0]
                if (tight if strict else ok):
                    menu[bit] = ((m,t) if local=="A" else (t,m),energy[key])
        if not menu:
            unsupported.append(label)
        menus.append(menu)
    print("panel",file,name,"strict",int(strict),*ids)
    if unsupported:
        print("unscored",*unsupported)
        return
    early = tuple(min(m) for m in menus)
    loud = tuple(max(m,key=lambda i:(m[i][1],-i)) for m in menus)
    keep = []
    tested = passed = 0
    for bits in product(*menus):
        obs = [m[i][0] for i,m in zip(bits,menus,strict=True)]
        env = rates.envelope(obs,64)
        necessary = rates.passes(env,20000)
        ok = timing.feasible(obs,64,20)
        assert not ok or necessary
        tested += 1
        passed += int(necessary)
        if ok:
            keep.append(bits)
        for policy,choice in (("early",early),("loud",loud)):
            if choice==bits:
                print(policy,code(bits),rates.floorbound(env,True),"LP20",ok)
    print("totals tried ratio LP",tested,passed,len(keep))
    if keep:
        chosen = min(keep,key=lambda b:(sum(b),b))
        arr = [m[i][0] for i,m in zip(chosen,menus,strict=True)]
        print("example",code(chosen),"lower",rates.floorbound(rates.envelope(arr,64),True),
              "later",*(k for k,j in zip(ids,chosen,strict=True) if j))
        for i in range(1,len(arr)):
            print("step",ids[i-1],ids[i],*(x-y for x,y in zip(arr[i],arr[i-1],strict=True)))


def main(folder):
    assert __debug__
    rows,_ = plane.inputs(folder)
    data = peaks.extract(folder,rows)
    energy = powers(folder,data)
    for file,pair in peaks.PAIRS.items():
        group = sorted([r for r in rows if r["file"]==file],key=lambda r:timing.times(r,True)[0])
        for strict in (False,True):
            compare("all",group,data,energy,strict)
            compare("pair",[r for r in group if r["id"] in pair],data,energy,strict)


if __name__=="__main__":
    main(*sys.argv[1:])
