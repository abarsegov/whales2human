"""Directional recovery of rapid pulse trains. Python 3.12, NumPy and pandas."""
import hashlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd

SHA = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
SHIFTS = (-50,-40,-30,-20,-10,10,20,30,40,50)


def read(path,names):
    with path.open("rb") as stream:
        if hashlib.file_digest(stream,"sha256").hexdigest()!=SHA:
            raise ValueError("Check clall.txt")
    valid = []
    for chunk in pd.read_csv(path,sep=" ",names=["row","sss","tag","z"],skiprows=1,
                             usecols=["sss","tag","z"],chunksize=200000):
        valid.append(chunk.loc[chunk.tag.isin(["sw19_"+n for n in names])
                               & np.isfinite(chunk.sss)])
    df = pd.concat(valid,ignore_index=True)
    out = {}
    for n in names:
        g = df[df.tag=="sw19_"+n]
        out[n] = np.unique(g.sss[np.isfinite(g.z)]),np.unique(g.sss)
        print(n,"with depth / total",*(len(t) for t in out[n]))
    return out


def runs(t,rapid=True):
    width = 20 if rapid else 9
    if len(t)<width:
        return np.empty((0,width))
    x = np.lib.stride_tricks.sliding_window_view(t,width)
    d = np.diff(x,axis=1)
    eligible = d.max(axis=1)<=.100000001 if rapid else (
        (d.min(axis=1)>.2+1e-9) & (d.max(axis=1)<=2+1e-9))
    return x[eligible]


def compare(x,y,shift=0,rev=False,rapid=True):
    # Ordered 2D windows. Always keep the receiver's original start on reversal.
    limit = 5.002001 if rapid else 5.0
    near = False
    grid = y[:,0]
    lo = grid.searchsorted(x[:,0]+shift-limit)
    hi = grid.searchsorted(x[:,0]+shift+limit,"right")
    for i in np.flatnonzero(hi>lo):
        near = True
        v = y[lo[i]:hi[i]]
        if rev:
            v = v[:,:1]+v[:,-1:]-v[:,::-1]
        d = v-x[i]-shift
        ok = ((np.abs(np.diff(d,axis=1)).max(axis=1)
               <= (.002001 if rapid else .002000001))
              & (np.abs(d).max(axis=1)<=limit))
        if rapid:
            ok &= np.ptp(d,axis=1)<=.004001
        if ok.any():
            return True,True
    return near,False


def probe(x,y):
    near,hit = compare(x,y)
    return [len(x)>0,near,hit,compare(x,y,rev=True)[1],
            *(compare(x,y,s)[1] for s in SHIFTS)]


def tests():
    t = np.r_[0,np.cumsum(np.tile([.011,.017,.026,.034,.041],4))][:20]
    x = runs(t)
    assert x.shape==(1,20) and compare(x,x)[1]
    assert not compare(x,runs(np.delete(t,10)))[1]
    assert compare(x,runs(t+4.9))[1] and not compare(x,runs(t+5.1))[0]
    assert not compare(x,x,rev=True)[1]
    assert compare(x,runs(t[-1]-t[::-1]),rev=True)[1]
    assert not compare(x,runs(t+np.arange(len(t))*.0003))[1]


def cells(a,b,start,end):
    t = np.arange(int((end-start)//60))*60+start
    print("cells",len(t))
    for rapid in [False,True]:
        X,Y = runs(a,rapid),runs(b,rapid)
        for x,y,s,tag in [(X,Y,6586-2940,"a>b"),(Y,X,2940-6586,"b>a")]:
            rows = []
            for u in t:
                z = x[slice(*x[:,0].searchsorted([u,u+60]))]
                if rapid:
                    assert not len(z) or compare(z,z)[1]
                    rows.append(probe(z,y))
                else:
                    rows.append([len(z)>0,compare(z,y,rapid=False)[1],
                                 compare(z,y,s,rapid=False)[1]])
            z = np.asarray(rows,dtype=bool)
            counts = z.sum(axis=0)
            hours = len(set(np.flatnonzero(z[:,0 if rapid else 1])//60))
            if rapid:
                src,near,hits,*controls = counts
                print(tag,"rapid source near hits reverse displaced",*counts,
                      "source hours",hours,"support",src>=10 and hours>=3,
                      "recovery",2*hits>=src and hits>2*max(controls))
            else:
                src,hits,naive = counts
                print(tag,"regular source hits naive",*counts,
                      "hit hours",hours,"pass",hits>=30 and hours>=3 and hits>=5*naive)


def main(path):
    tests()
    d = read(path,["248a","248b"])
    for mode in (0,1):
        a,b = d["248a"][mode],d["248b"][mode]+6586
        if mode==1 and all(np.array_equal(t,r) for t,r in d.values()):
            print("no change removing depth filter")
            break
        print("finite depth" if mode==0 else "any depth")
        cells(a,b,max(a[0],b[0])+60,min(a[-1],b[-1])-60)


if __name__=="__main__":
    main(Path(sys.argv[1]))
