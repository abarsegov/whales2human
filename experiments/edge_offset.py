"""Estimate the relative recorder times with within-coda fingerprints."""
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from statistics import median
import csv
import runpy
import sys

check = runpy.run_path(str(Path(__file__).with_name("edge_views.py")))
TOL = Fraction(1,10)


def align(X,Y,target):
    valid = {}
    for i,(x,a) in enumerate(X):
        for j,(y,b) in enumerate(Y):
            if abs(y-x-target)>1:
                continue
            if len(a)==len(b) and all(abs(s-t)<Fraction(1,500) for s,t in zip(a,b)):
                valid[i,j] = y-x
    def count(offset):
        i=j=n=0
        while i<len(X) and j<len(Y):
            d = Y[j][0]-X[i][0]-offset
            if d>TOL:
                i += 1
            elif d<-TOL:
                j += 1
            else:
                i,j,n = i+1,j+1,n+1
        prev = [(0,0,0)]*(len(Y)+1)
        for i,(x,a) in enumerate(X):
            cur = [(0,0,0)]
            for j,(y,b) in enumerate(Y):
                best = max(prev[j+1],cur[j])
                diff = abs(y-x-offset)
                if diff<=TOL:
                    z,g,neg = prev[j]
                    same = len(a)==len(b) and all(abs(s-t)<Fraction(1,500) for s,t in zip(a,b))
                    best = max(best,(z+1,g+int(same),neg-diff))
                cur.append(best)
            prev = cur
        assert n==prev[-1][0]
        return prev[-1][:2]
    local = median(list(valid.values())) if len(valid)>=4 else None
    return len(valid),count(target),local,count(local) if local is not None else (0,0)


def detect(api,file,selected):
    records = {k:[] for k in selected}
    with file.open(encoding="utf8",newline="") as f:
        for row in csv.DictReader(f):
            if row["REC"] in records:
                n = int(float(row["nClicks"]))
                gaps = tuple(Fraction(row[f"ICI{i}"]) for i in range(1,n))
                records[row["REC"]].append((Fraction(row["TsTo"]),gaps))
    for key,v in records.items():
        v.sort(key=lambda x:x[0])
        assert len(v)==len(selected[key][1])
    accepted = []
    for prefix,offset in [("sw119",Fraction("-1870.16")),("sw090",Fraction("-1449.7"))]:
        for k in sorted(key for key in records if key.startswith(prefix+"a")):
            for l in sorted(key for key in records if key.startswith(prefix+"b")):
                X,Y = records[k],records[l]
                if Y[0][0]-X[-1][0]-offset>1 or Y[-1][0]-X[0][0]-offset<-1:
                    continue
                n,old,local,new = align(X,Y,offset)
                ok = (n>=4 and 10*new[0]>=9*max(len(X),len(Y))
                      and 2*new[1]>=min(len(X),len(Y)))
                print(k,l,len(X),len(Y),"candidates",n,"old",old,
                      "offset",float(local) if local is not None else None,"new",new,"accepted",ok)
                if ok:
                    accepted.append((k,l))
    print("groups",len(accepted),flush=True)
    assert len(accepted)==4 and len(set(sum(accepted,())))==8
    return accepted


if __name__=="__main__":
    check["run"](*map(Path,sys.argv[1:]),detector=detect)
