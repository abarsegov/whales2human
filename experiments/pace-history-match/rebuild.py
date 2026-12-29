"""FL29-01. Rebuild three pace windows from the pinned tables."""
import csv
import datetime
import hashlib
import math
import os
import sys
from collections import defaultdict, Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from statistics import median, mean

import numpy as np

PINS = {
    "BLE2018-384.parquet": "25e5e0070b5186a761e2e917a7b77800d824b531a34e4dfaf346671e39d05fd4",
    "BLE2018-508.parquet": "85b678e7cf53485e5ae762612dd8cd792e5ae351fb4079a4af18bf26c3cd1d8b",
    "BLE2019-705.parquet": "52991c7b17f5306b5c2b410b2bf3e795e2d6cd0e6f0ef7e3a60a7ad6afec94e8",
    "blake-codas-clicks.parquet": "4e2c3fa7792784182948fd8977171f9cc84c3de634b2e8c2e3783493bb7dec61",
    "rows.csv": "73699435c8c9e41d2d7f9330e4709eb124294129b98022800c95f878b8f7a15b",
    "support.csv": "84e5957bd8b1e93a98304e4d983c2cd14b2d91e67bcd716681b8b9c73003672b",
    "controls.csv": "28b371fab4ea4035bb34b8355d1efc6d9d13e1c0d5e31b6a5b2d916503acca12",
}
HEADER = "e row rec site j d left right clean A B C xflag yflag".split()
C3,C6,C15 = [math.cos(math.radians(i))+1e-9 for i in (3,6,15)]


def digest(f):
    with f.open("rb") as fh:
        return hashlib.file_digest(fh,"sha256").hexdigest()


def read(p):
    with p.open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))


def vectors(b,h):
    b,h = np.deg2rad(b),np.deg2rad(h)
    return np.stack((np.cos(b)*np.cos(h),np.sin(b)*np.cos(h),np.sin(h)),axis=-1)


def fetch(folder, need):
    import duckdb
    db = duckdb.connect()
    db.execute("SET threads=1")
    db.execute("SET memory_limit='700MB'")
    data = {}
    for table in PINS:
        if not table.endswith(".parquet"):
            continue
        for site in sorted({k[0] for k in need}):
            last = table == "blake-codas-clicks.parquet"
            if not last and table != site+".parquet":
                continue
            names = sorted(r for s,r in need if s == site and (s,r) not in data)
            if not names:
                continue
            params = [str(folder/table),names]+([site] if last else [])
            qry = ("SELECT recording, second::DOUBLE AS t, bearing::DOUBLE AS b, "
                   "height::DOUBLE AS h FROM read_parquet(?) WHERE khz < 4.6 AND NOT echo "
                   "AND recording IN (SELECT unnest(?)) "
                   +(" AND recorder=? " if last else "")+"ORDER BY recording, second")
            result = db.execute(qry,params).fetchnumpy()
            ids = np.asarray(result["recording"])
            for rec in np.unique(ids):
                ix = ids==rec
                t,b,h = (np.asarray(result[k])[ix] for k in ("t","b","h"))
                assert np.isfinite([t,b,h]).all()
                data[site,rec] = t,vectors(b,h)
    db.close()
    assert set(data)==set(need)
    return data


def pace(t, u, direction):
    own = t[(u@direction)>C3]
    if len(own)<9:
        return None, None
    # The 120 ms gate uses the previous unthinned mark.
    kept = own[np.r_[True,np.diff(own)>0.12]]
    if len(kept)<9:
        return None, None
    gaps = np.diff(kept).tolist()
    usable = []
    for i,x in enumerate(gaps):
        m = median(gaps[max(0,i-5):i+6])
        if .3<m<2 and abs(x/m-1)<.25:
            usable.append(x)
    if len(usable)<8:
        return None, None
    return median(usable), (kept[0],kept[-1],max(gaps))


def segment(t,u,start):
    i,j = np.searchsorted(t,[start,start+15])
    return t[i:j],u[i:j]


def histories(t,u,a,caller,angle):
    i,k = np.searchsorted(t,[a-15,a])
    if k-i<9:
        return []
    window = u[i:k]
    balls = window@window.T>C3
    counts = balls.sum(axis=1)
    used = [angle]
    history = []
    while counts.max()>=9:
        center = counts.argmax()
        ray = np.median(window[balls[center]],axis=0)
        ray /= np.linalg.norm(ray)
        counts[window@ray>C6] = 0
        counts[center] = 0
        b = math.degrees(math.atan2(ray[1],ray[0]))
        if (abs(math.degrees(math.asin(ray[2])))>=70 or ray@caller>C15
                or min(abs((b-p+180)%360-180) for p in used)<15-1e-6):
            continue
        m,times = pace(t[i:k],window,ray)
        if m is None:
            continue
        first,last,gap = times
        if max(gap,first-a+15)>=max(4,3*m) or a-last>2*m:
            continue
        used.append(b)
        old = pace(*segment(t,u,a-31),ray)[0] if a>=31 else None
        history.append((ray,math.log(old) if old else None,math.log(m)))
    return history


def status(before,after):
    if before is None or after is None:
        return "sparse"
    return "ok" if abs(after-before)<=.3 else "jump"


def worker(job):
    (site,rec),e,rows,(t,u),offsets = job
    spans = [(float(r["first"]),float(r["last"])) for _,r in rows]
    seconds = float(rows[0][1]["seconds"])
    out = []
    checks = 0
    for (line,r),(first,last) in zip(rows,spans):
        if r["out"] or abs(float(r["height"]))>=70 or any(first-30<=s<first for s,_ in spans):
            continue
        bearing = float(r["bearing"])
        caller = vectors(bearing,float(r["height"]))
        duration = last-first
        for j,a in enumerate((first+offsets)%seconds):
            a = float(a)
            z = a+duration
            if a<15 or z+16>seconds:
                continue
            hist = histories(t,u,a,caller,bearing)
            if j==0:
                # Delete every future click. Add an exact-boundary mark.
                end = t.searchsorted(a)
                cut = histories(np.r_[t[:end],a],np.vstack((u[:end],caller)),a,caller,bearing)
                assert len(hist)==len(cut)
                for (g,A,B),(h,U,V) in zip(hist,cut):
                    assert np.array_equal(g,h) and (A,B)==(U,V)
                checks += 1
            if not hist:
                continue
            left,right = a-31,z+16
            clean = int((right<=first-31 or left>=last+16)
                        and not any(s<right and end>=left for s,end in spans))
            for d,(ray,A,B) in enumerate(hist,1):
                m = pace(*segment(t,u,z+1),ray)[0]
                C = math.log(m) if m else None
                xflag = "edge" if a<31 else status(A,B)
                out.append((e,line,rec,site,j,d,left,right,clean,A,B,C,xflag,status(B,C)))
    return out,checks


def schedule(records,data,n):
    random = np.random.default_rng(20261226)
    previous = -1000
    jobs = []
    for key in sorted(records,key=lambda k:k[1]):
        stamp = key[1][:8]
        day = datetime.datetime.strptime(stamp,"%Y%m%d").toordinal()
        if day-previous>2:
            e = stamp
        previous = day
        steps = np.r_[0.,random.uniform(0,float(records[key][0][1]["seconds"]),999)]
        jobs.append((key,e,records[key],data[key],steps[:n+1]))
    assert len({job[1] for job in jobs})==27
    return jobs


def check_live(found, reference):
    expected = {(r["encounter"],int(r["row_line"]),int(r["direction"])):r for r in reference}
    assert len(expected)==len(reference)==150
    earlier,later,complete = set(),set(),set()
    for e,line,rec,site,j,d,left,right,clean,A,B,C,x,y in found:
        if j:
            continue
        r = expected.pop((e,line,d))
        assert (x,y)==(r["earlier"],r["later"]), (line,d,x,y,r["earlier"],r["later"])
        if x=="ok":
            earlier.add(line)
            assert abs((B-A)-float(r["X"]))<1e-9
        if y=="ok":
            later.add(line)
            assert abs((C-B)-float(r["Y"]))<1e-9
        if x==y=="ok":
            complete.add(line)
    assert not expected, len(expected)
    counts = len(earlier),len(later),len(earlier&later),len(complete)
    assert counts==(69,69,56,53), counts
    print("150 directions verified. Earlier later overlap common", *counts, flush=True)


def check_controls(path, reference, actual_support):
    bouts = defaultdict(lambda:defaultdict(list))
    with path.open(newline="") as fh:
        for r in csv.DictReader(fh):
            if r["xflag"]==r["yflag"]=="ok":
                a,b,c = (float(r[k]) for k in "ABC")
                bouts[int(r["row"])][int(r["j"])].append((b-a,c-b))
    assert {i for i,t in bouts.items() if 0 in t}=={int(r["row_line"]) for r in reference}
    assert sum(len(v[0]) for v in bouts.values() if 0 in v)==68
    assert len(reference)==53 and len({r["encounter"] for r in reference})==13
    diffs = []
    for r in reference:
        line = int(r["row_line"])
        sub = bouts[line]
        # controls.csv counts one vote per bout, even with multiple directions.
        assert len(sub)-1 == int(r["start_n"]) and int(r["actual_n"])==1, line
        assert len(sub[0]) == sum(1 for q in actual_support if int(q["row_line"])==line
                                  and q["earlier"]==q["later"]=="ok"), line
        for i,key in enumerate("XY"):
            actual = mean(pair[i] for pair in sub[0])
            ctrl = mean(mean(pair[i] for pair in records) for j,records in sub.items() if j)
            assert abs(actual-float(r["actual_"+key]))<1e-9
            assert abs(ctrl-float(r["start_"+key]))<1e-9, (line,key,ctrl,r["start_"+key])
            if i:
                diffs.append(actual-ctrl)
    print("68 directions in 53 starts and 13 encounters, all 53 same-start counts and means verified")
    print("Y minus same-start control", f"{mean(diffs):+.8f}")


def main(folder,refs,cache,processes):
    for name,h in PINS.items():
        assert digest((folder if name.endswith(".parquet") else refs)/name)==h, name
    allrows = read(refs/"rows.csv")
    assert len(allrows)==802 and sum(not r["out"] for r in allrows)==445
    records = defaultdict(list)
    for line,r in enumerate(allrows,2):
        records[r["recorder"],r["recording"]].append((line,r))
    records = {k:v for k,v in records.items() if any(not r["out"] for _,r in v)}
    assert len(records)==129
    data = fetch(folder,records)
    print("7 digests verified, 802 inventory rows, 445 retained, 129 files",flush=True)
    live = [t for job in schedule(records,data,0) for t in worker(job)[0]]
    check_live(live,read(refs/"support.csv"))
    cache.mkdir(exist_ok=True,parents=True)
    path = cache/"directions.csv"
    nchecks = 0
    with path.open("w",newline="",encoding="utf-8") as out:
        writer = csv.writer(out,lineterminator="\n")
        writer.writerow(HEADER)
        with ProcessPoolExecutor(max_workers=processes) as pool:
            for n,(result,checked) in enumerate(pool.map(worker,schedule(records,data,999)),1):
                nchecks += checked
                writer.writerows(result)
                if n%32==0:
                    print("replayed",n,"of 129 files",flush=True)
    print("boundary deletion and exact-cut insertion checks",nchecks)
    check_controls(path,read(refs/"controls.csv"),read(refs/"support.csv"))
    (cache/"verified.sha256").write_text(digest(path)+"\n",encoding="ascii")


if __name__ == "__main__":
    if len(sys.argv)>5:
        sys.path.insert(0,sys.argv[5])
    main(*(Path(x) for x in sys.argv[1:4]),int(sys.argv[4]))
