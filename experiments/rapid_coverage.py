"""Timing availability and feeding labels. Usage: python -I rapid_coverage.py D"""
from pathlib import Path
import hashlib
import runpy
import sys

import numpy as np
import pandas as pd
import rdata

rc = runpy.run_path(str(Path(__file__).with_name("rapid_control.py")))
runs,compare = rc["runs"],rc["compare"]
NAMES = ["248a","248b"]
START = [16434,23020]
R_SHA = "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"


def block(x,left,right):
    return x[slice(*x[:,0].searchsorted([left,right]))]


def audit(a,b):
    x,y = runs(b),runs(a)
    bx,ay = runs(b,False),runs(a,False)
    first,stop = max(a[0],b[0])+60,min(a[-1],b[-1])-60
    misses = []
    for u in first+np.arange(int((stop-first)//60))*60:
        source = block(x,u,u+60)
        if not len(source):
            continue
        near,hit = compare(source,y)
        if hit:
            continue
        t,r = source[0,[0,-1]]
        left = block(bx,t-60,t)
        right = block(bx,r,r+60)
        pre = compare(left[left[:,-1]<t],ay,rapid=False)[1]
        post = compare(right[right[:,-1]<r+60],ay,rapid=False)[1]
        any_a = a.searchsorted(u)<a.searchsorted(u+60)
        match = compare(block(bx,u,u+60),ay,rapid=False)[1]
        bracket = any_a and pre and post
        misses.append([1,any_a,match,bracket,bracket and not near,match and any_a])
    print("miss, a listed, regular, bracket, bracket no candidate, regular and a listed",
          *np.sum(misses,axis=0))
    assert len(misses)==237-14


def minute_rows(path):
    assert hashlib.sha256(path.read_bytes()).hexdigest()==R_SHA
    m = rdata.read_rda(path)["mtab"]
    records = []
    for name in NAMES:
        g = m[m.ind=="sw19_"+name].sort_values("datetime")
        t = np.rint(g.datetime.to_numpy()*1000).astype(np.int64)
        assert np.all(np.diff(t)==60000)
        z = g.depth_first.to_numpy(dtype=float,na_value=np.nan)
        flag = g.BUZZ_pres.to_numpy(dtype=float,na_value=np.nan)
        records.append((t,z,flag,np.isfinite(z)&np.isin(flag,[0,1])))
    (at,az,af,av),(bt,bz,bf,bv) = records
    assert bt[0]-at[0]==2940000
    common,ia,ib = np.intersect1d(at,bt,return_indices=True)
    keep = (ib>=1)&(ia>=2)&bv[ib]&bv[ib-1]&av[ia]&av[ia-1]&av[ia-2]
    t,f = common[keep],bf[ib[keep]]
    assert len(t)==558 and f.sum()==230 and np.array_equal(f,af[ia[keep]])
    print("aligned, positive, disagreement",len(t),int(f.sum()),0)
    return t/1000-at[0]//86400000*86400,f.astype(bool),[az[ia[keep]],bz[ib[keep]]]


def depths(path,t,zs):
    parts = []
    for d in pd.read_csv(path,sep=" ",names=["row","sss","tag","z"],skiprows=1,
                         chunksize=200000,usecols=["sss","tag","z"]):
        parts.append(d[d.tag.isin(["sw19_"+n for n in NAMES])].dropna())
    data = pd.concat(parts,ignore_index=True)
    good = True
    for name,start,z in zip(NAMES,START,zs):
        g = data[data.tag=="sw19_"+name].sort_values("sss")
        x = g.sss.to_numpy()+start
        j = x.searchsorted(t).clip(1,len(x)-1)
        j -= t-x[j-1]<=x[j]-t
        ok = abs(x[j]-t)<=1
        if not ok.any():
            print(name,"no support")
            good = False
            continue
        med,p90 = np.percentile(abs(g.z.to_numpy()[j[ok]]-z[ok]),[50,90])
        print(name,"within 1 s, median, p90",ok.sum(),round(med,4),round(p90,4))
        good &= ok.sum()>=30 and med<=5 and p90<=15
    return good


def labels(t,f,a,b):
    x,y = runs(b),runs(a)
    bx,ay = runs(b,False),runs(a,False)
    for shift in (0,2):
        rows = []
        for u in t-shift:
            A = bool(len(block(y,u,u+60)))
            B = bool(len(block(x,u,u+60)))
            only = B and not A
            reg = compare(block(bx,u,u+60),ay,rapid=False)[1]
            wide = not len(block(y,u-5,u+65))
            rows.append([1,A,B,A and B,only,only and reg,only and wide])
        for use in (f,~f):
            print("shift",shift,"flag",int(f[use][0]),"n a b both b-only reg wide",
                  *np.sum(np.array(rows)[use],axis=0))


def main(folder):
    data = rc["read"](folder/"clall.txt",NAMES)
    a,b = [data[k][0]+s for k,s in zip(NAMES,START)]
    audit(a,b)
    t,f,zs = minute_rows(folder/"Supplementary_data.Rdata")
    if depths(folder/"clall.txt",t,zs):
        labels(t,f,a,b)
    else:
        print("clock failed, withhold cross-table counts")


if __name__=="__main__":
    main(Path(sys.argv[1]))
