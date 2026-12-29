"""Rebuild T-4784 H and P on the authenticated all-issue roster."""
import hashlib
import math
import sys
from datetime import datetime
from pathlib import Path
from typing import NamedTuple
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from roster import HERE, assemble, tables, read, sample, support, digest


class Panel(NamedTuple):
    h: np.ndarray
    p: np.ndarray
    y: np.ndarray
    file: np.ndarray
    cold: np.ndarray
    block: np.ndarray
    names: list


def weights(labels):
    _,index,n=np.unique(labels,return_inverse=True,return_counts=True)
    return 1./(len(n)*n[index])


def features(data,rows):
    request={(r["rec"],r["file"],r["m"]-a,r["b"]) for r in rows for a in (0,1)}
    first,marks={},{}
    for rec in sorted({r["rec"] for r in rows}):
        for z in read(data,"minutes/"+rec):
            file,m,b=z["recording"],int(z["minute"]),int(z["whale"])
            key=(rec,file,b)
            if z["depth"] and m<first.get(key,math.inf):
                first[key]=m
            if (rec,file,m,b) in request:
                marks[rec,file,m,b]=[float(z[col]) for col in ("interval","clicks","loud")]
    assert request==marks.keys()
    x,cold=[],[]
    for r in rows:
        rec,file,m,b=r["rec"],r["file"],r["m"],r["b"]
        c=datetime.strptime(file,"%Y%m%dT%H%M%SZ")
        t=(3600*c.hour+60*c.minute+c.second+60*(m+1))%86400
        phi=math.tau*t/86400
        a,bnow=[marks[rec,file,m-i,b] for i in (1,0)]
        x.append([v for pair in zip(a,bnow) for v in pair]+
                 [len(r["peers"]),math.sin(phi),math.cos(phi),r["a"]])
        cold.append(first.get((rec,file,b),math.inf)>m)
    return np.array(x),np.array(cold)


def ridge(x,y,w,xt):
    mean=w @ x
    center=w @ y
    sd=np.sqrt(w @ (x-mean)**2)
    sd[np.ptp(x,axis=0)==0]=1.
    design=(x-mean)/sd
    n=design.shape[1]
    matrix=design.T @ (design*w[:,None])+np.eye(n)
    beta=np.linalg.solve(matrix,design.T @ (w*(y-center)))
    pred=center+((xt-mean)/sd) @ beta
    # Check via augmented weighted least squares including an unpenalized intercept.
    zs=np.column_stack([np.ones(len(y)),x])
    aug=np.vstack([zs*np.sqrt(w[:,None]),np.diag(np.r_[0.,sd])[1:]])
    target=np.r_[y*np.sqrt(w),np.zeros(n)]
    coef=np.linalg.lstsq(aug,target,rcond=None)[0]
    assert np.max(abs(pred-(coef[0]+xt @ coef[1:])))<1e-7
    return pred


def limits(d):
    w=weights(d.file)
    a,b=[np.where(np.isnan(d.y),z,d.y) for z in (0.,1500.)]
    delta=[(z-d.h)**2-(z-d.p)**2 for z in (a,b)]
    return tuple(w @ fn(*delta) for fn in (np.minimum,np.maximum))


def load():
    data=tables()
    rows,_=assemble(data)
    ref=(HERE/"roster.txt").read_text().splitlines()
    for side in (0,1):
        for tag,known in (("issued",False),("parent-scored",True)):
            group=sample(rows,side,False,known)
            assert " ".join(map(str,(tag,*support(group),digest(group)))) in ref
    train=sample(rows,0,False,True)
    later=sample(rows,1,False,False)
    assert len(train)==1115 and len(later)==3583
    x,cold=features(data,train+later)
    labels=[r["rec"]+"/"+r["file"] for r in train+later]
    n=len(train)
    w=weights(labels[:n])
    y=np.array([r["y"] for r in train],dtype=float)
    h,p=[ridge(x[:n,:j],y,w,x[n:,:j]) for j in (9,10)]
    names,ids=np.unique(labels[n:],return_inverse=True)
    y=np.array([np.nan if r["y"] is None else r["y"] for r in later],dtype=float)
    block=np.array([r["block"] for r in later])
    d=Panel(h,p,y,ids,cold[n:],block,list(names))
    k=np.isfinite(y)
    assert (k.sum(),len(set(ids[k])),len(set(ids)),len(set(block[k])),len(set(block)))==(2085,334,470,23,27)
    assert (sum(d.cold),sum(d.cold & k))==(748,43)
    return d


def check(d):
    k=np.isfinite(d.y)
    h,p=[weights(d.file[k]) @ (d.y[k]-pred[k])**2 for pred in (d.h,d.p)]
    assert (round(math.sqrt(h),3),round(math.sqrt(p),3),round(1-p/h,6))==(178.270,155.767,0.236527)
    low,high=limits(d)
    assert (round(low),round(high))==(-41122,29413)
    return math.sqrt(h),math.sqrt(p),1-p/h,low,high


def fingerprint(d):
    seq="".join(f"{d.names[j]} {a:.6f} {b:.6f} {y} {int(k)} {z}\n"
                for a,b,y,j,k,z in zip(*d[:6],strict=True))
    return hashlib.sha256(seq.encode()).hexdigest()


def locked():
    d=load()
    check(d)
    assert "forecast hash "+fingerprint(d) in (HERE/"hidden_inputs.txt").read_text().splitlines()
    return d


if __name__=="__main__":
    d=load()
    print("issued 3583 (470 files, 27 blocks), measured 2085 (334 files, 23 blocks)")
    print("cold 748 measured 43")
    print("H P saving absolute-low absolute-high",*(f"{n:.8f}" for n in check(d)))
    print("forecast hash",fingerprint(d))
