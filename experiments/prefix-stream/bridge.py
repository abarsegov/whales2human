"""Post-score diagnostic. Hold first and second marks fixed and vary the endpoint."""
from collections import Counter, defaultdict
import csv
from hashlib import sha1
from math import isfinite, log, fsum
from pathlib import Path
import sys

import numpy as np

from build import M, read_tracks, ref, collapse, collect
from score import design, predict, report


def source(paths, dates):
    pairfile = Path(__file__).resolve().parents[2]/"tools"/"coda-pairs.csv"
    data = pairfile.read_bytes().replace(b"\r\n",b"\n")
    assert sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest() == (
        "e53c56648399f475e24362a5442157bb6596e90f")
    flags = set()
    for row in csv.DictReader(data.decode("utf-8-sig").splitlines()):
        if row["table"] == "S19A":
            flags.add(int(row["click_twice"] or max(int(row["line"]),int(row["other_line"]))))
    assert len(flags) == 454
    out = {"F":{}, "A":{}}
    for i,r in enumerate(ref.read(paths[0],ref.DIGESTS[0]),2):
        tag = r["Tag"]
        n = int(r["nClicks"])
        if i in flags or not 4 <= n <= 10 or (tag == "sw106a" and float(r["TsTo"]) >= 30625):
            continue
        gaps = [float(r[f"ICI{j}"] or "nan") for j in range(1,n)]
        if not all(isfinite(g) and g >= .015 for g in gaps):
            continue
        dur = float(r["Duration"])
        if not (dur > 0 and abs(sum(gaps)-dur) <= .010):
            continue
        if r["Focal"] in ("1","1.0"):
            key = "F"
        elif r["Focal"] in ("0","0.0") and int(float(r["Whale"] or 0)) > 1:
            key = "A"
        else:
            continue
        out[key][i] = (dates[tag],log(gaps[0]),log(fsum(gaps[1:])),n)
    return out


def original(rows):
    d = np.array([r[0] for r in rows])
    x = np.array([r[1] for r in rows])
    y = np.array([r[2] for r in rows])
    b = np.empty(len(rows))
    p = np.empty(len(rows))
    for date in sorted(set(d)):
        m = d == date
        a = np.column_stack([*(d == v for v in sorted(set(d[~m]))),x])
        slope = np.linalg.lstsq(a[~m],y[~m],rcond=None)[0][-1]
        b[m] = y[~m].mean()
        p[m] = b[m] + slope*(x[m]-x[~m].mean())
    return len(x),len(set(d)),1-np.sum((p-y)**2)/np.sum((b-y)**2)


def paired(data, source_rows):
    tracks = data[0]
    issued = {(r["tag"],r["rec"],r["key"][0]):r for r in collect(data)}
    wanted = set().union(*source_rows.values())
    reason, keep = {}, {}
    for (tag,rec),tr in sorted(tracks.items()):
        ev = collapse(tr,2000)
        index = {r:i for i,(_,r,j,_) in enumerate(ev) if j == 0}
        for row,_,ts in tr:
            if row not in wanted:
                continue
            i = index.get(row)
            if i is None:
                why = "suppressed"
            elif i and ev[i][0]-ev[i-1][0] <= 500000:
                why = "inside"
            elif i == 0:
                why = "first-group"
            elif i+1 == len(ev) or ev[i+1][0]-ts[0] > 500000:
                why = "no-second"
            elif ev[i+1][1:3] != (row,1):
                why = "different"
            else:
                r = issued[tag,rec,ts[0]]
                assert r["key"][:2] == tuple(ts[:2])
                n = next(table[row][3] for table in source_rows.values() if row in table)
                if len(ts) < n:
                    why = "cutoff"
                else:
                    assert len(ts) == n
                    stop = next((j for j in range(2,n) if ts[j]-ts[j-1] > 500000),n)
                    keep[row] = r,min(2,(ts[-1]-ts[1])/M),min(2,(ts[stop-1]-ts[1])/M)
                    why = "paired"
            reason[row] = why
    assert set(reason) == wanted
    return reason,keep


def check(name,src,why,keep):
    ids = sorted(set(keep).intersection(src))
    cases = [keep[i] for i in ids]
    print(name,"ledger",sorted(Counter(why[i] for i in src).items()))
    n,t,val = original([src[i] for i in ids])
    print(name,"matched original log R2",n,t,f"{val:.8f}")
    _,d,g,x,pool = design([r[0] for r in cases],1)
    row,own = [np.array([r[j] for r in cases]) for j in (1,2)]
    print(name,"unequal row-own own-pool row-pool",sum(row!=own),sum(own!=pool),sum(row!=pool))
    print("target stage n dates blocks uncapped mixed H-MSE G-MSE gain omission-low high")
    for key,y in (("row",row),("own-stop",own),("pool",pool)):
        pred = predict(d,g,x,y)
        if key == "row":
            frozen = pred
        report(key,1,d,g,y,(pred-y[:,None])**2)
    new = (frozen-pool[:,None])**2
    old = (frozen-row[:,None])**2
    report("row-scored-on-pool",1,d,g,pool,new)
    delta = 2*(pool-row)*(frozen[:,1]-frozen[:,0])
    assert np.max(abs(delta-(new[:,0]-new[:,1]-old[:,0]+old[:,1]))) < 1e-12
    _,i,c = np.unique(d,return_inverse=True,return_counts=True)
    w = 1/(len(c)*c[i])
    change = np.rint((pool-row)*M).astype(int)
    print("group n contribution-to-gain-change-seconds-squared")
    for group,mask in [("equal-2ms",abs(change)<=2000),("longer",change>2000),("shorter",change < -2000)]:
        print(group,sum(mask),f"{np.dot(w[mask],delta[mask]):+.9f}")
    print("net",f"{np.dot(w,delta):+.9f}")


if __name__ == "__main__":
    data = read_tracks(sys.argv[1:])
    src = source(sys.argv[1:],data[1])
    n,t,v = original(list(src["F"].values()))
    print("reference",n,t,f"{v:.8f}")
    assert (n,t,round(v,4)) == (1200,13,.7583)
    why,keep = paired(data,src)
    for name,rows in src.items():
        check(name,rows,why,keep)
