"""All #4784 issues. B's next measurable depth is the binary endpoint."""
import hashlib
import sys
from pathlib import Path
from typing import NamedTuple
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from hidden_inputs import HERE, features, sample, digest, support, read, tables, assemble


class Panel(NamedTuple):
    x: np.ndarray
    y: np.ndarray
    files: np.ndarray
    block: np.ndarray
    rec: np.ndarray
    lag: np.ndarray
    status: np.ndarray


def design(data,rows):
    h,cold=features(data,rows)
    want={(r["rec"],r["file"],r["b"],r["m"]-j) for r in rows for j in (0,1)}
    marks={}
    for rec in sorted({r["rec"] for r in rows}):
        for z in read(data,"minutes/"+rec):
            key=rec,z["recording"],int(z["whale"]),int(z["minute"])
            if key in want:
                marks[key]=int(z["height"]),int(bool(z["depth"])),int(z["depth"] or 0)
    assert marks.keys()==want
    extra,labels=[],[]
    for r,never in zip(rows,cold,strict=True):
        a,b=[marks[r["rec"],r["file"],r["b"],r["m"]-j] for j in (1,0)]
        assert (r["x"] is not None)==bool(b[1])
        assert not (never and (a[1] or b[1]))
        extra.append((a[0],b[0],a[1],b[1],a[2],b[2],int(never)))
        labels.append("current" if b[1] else "never" if never else "earlier-only")
    return np.column_stack([h[:,:9],extra,h[:,-1]]),np.array(labels)


def panels(challenge=False):
    data=tables()
    rows,counts=assemble(data,checks=challenge)
    roster=(HERE/"roster.txt").read_text().splitlines()
    byside=[sample(rows,i,False,False) for i in (0,1)]
    both=byside[0]+byside[1]
    x,status=design(data,both)
    assert x.shape==(5617,17) and np.isfinite(x).all()
    if challenge:
        deleted=[dict(r,y=None) for r in both]
        x0,s0=design(data,deleted)
        assert np.array_equal(x,x0) and np.array_equal(status,s0)
        print("prefix checks",sum(g["prefix"] for g in counts),"deleted targets",len(both))
    result=[]
    for side,rr in enumerate(byside):
        assert " ".join(map(str,("issued",*support(rr),digest(rr)))) in roster
        start=0 if side==0 else len(byside[0])
        ii=slice(start,start+len(rr))
        panel=Panel(x[ii],np.array([float(r["y"] is not None) for r in rr]),
                    np.array([r["rec"]+"/"+r["file"] for r in rr]),
                    np.array([r["block"] for r in rr]),np.array([r["rec"] for r in rr]),
                    np.array([r["lag"][1] if r["lag"] else np.nan for r in rr]),
                    status[ii])
        assert len(rr)==(2034,3583)[side] and sum(panel.y)==(1115,2085)[side]
        assert all(not r["lag"] or r["lag"][0]<=r["m"]-2 for r in rr)
        result.append(panel)
    return tuple(result)


def signature(panel):
    out=hashlib.sha256()
    for row,f,y,l in zip(panel.x,panel.files,panel.y,panel.lag,strict=True):
        out.update((f+"|"+" ".join(f"{u:.8f}" for u in (*row,y,l))+"\n").encode())
    return out.hexdigest()


def locked():
    items=panels()
    text=(HERE/"available_inputs.txt").read_text().splitlines()
    for side,p in enumerate(items):
        assert f"signature {side} "+signature(p) in text
    return items


if __name__=="__main__":
    for i,p in enumerate(panels(True)):
        print("signature",i,signature(p))
        print("rows measured files blocks past mean",len(p.x),int(p.y.sum()),len(set(p.files)),
              len(set(p.block)),int(np.isfinite(p.lag).sum()))
        for label in sorted(set(p.status)):
            mask=p.status==label
            print(label,int(mask.sum()),int(p.y[mask].sum()))
