"""Check the 3063 overlap and original click matching at the two receivers."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import csv
import hashlib
import io
import math
import re
import subprocess
from collections import Counter, defaultdict
from itertools import combinations
import numpy as np
from roster import tables, read, TREE, HERE
from coverage import R, stamp

S = 1_000_000
OLD = "b9f9718b88d8be8edcbbe61481cea6ef6e3f5d1d"
SPAN = ("20191028", "20191117")


def blob(ref, name):
    return subprocess.check_output(["git", "show", ref+":"+name], cwd=HERE)


def pins(folder):
    for line in (HERE / "clicks.txt").read_text().splitlines():
        sha, name = line.split()
        with (folder / name).open("rb") as f:
            assert hashlib.file_digest(f, "sha256").hexdigest() == sha, name


def verify_inputs(src):
    plan = blob(TREE, "experiments/two-track-minutes/plan.md").decode()
    hashes = dict((n,h) for h,n in re.findall(r"^([a-f0-9]{64})  (\S+)",plan,flags=re.M))
    assert len(hashes) == 9
    for name, sha in hashes.items():
        if name.startswith("clicks/"):
            assert sha+"  "+Path(name).name in (HERE/"clicks.txt").read_text()
        elif name.endswith("days.csv"):
            early = blob(OLD,name)
            assert hashlib.sha256(early).hexdigest() == sha
            def rows(raw):
                return sorted(tuple(r) for r in csv.reader(io.StringIO(raw.decode()))
                              if r[0] in R and SPAN[0] <= r[1] < SPAN[1])
            assert len(rows(early)) == 26 and rows(early) == rows(src["days"])
        else:
            assert hashlib.sha256(blob(TREE,name)).hexdigest() == sha
    print("T3063 verified two Parquets, six shared tables and 26 day rows across versions")


def db():
    if len(sys.argv)>2:
        sys.path.insert(0,sys.argv[2])
    import duckdb
    con = duckdb.connect()
    con.execute("SET threads=1")
    con.execute("SET memory_limit='700MB'")
    return con


def marks(con, folder, rec, files):
    # Whole-file labels on BOTH sides only in the parent reconstruction.
    sql = """SELECT recording, whale, second, bearing FROM read_parquet(?,file_row_number=true)
             WHERE whale>=0 AND NOT echo AND recording IN (SELECT unnest(?))
             ORDER BY file_row_number"""
    return con.execute(sql,[str(folder/(rec+".parquet")),sorted(files)]).fetchall()


def populate(src, rec, con, folder):
    other = {r["day"] for r in read(src,"days") if r["recorder"]==rec and r["kind"]=="other"}
    clock = {}
    for r in read(src, "recordings/"+rec):
        file = r["recording"]
        if SPAN[0] <= file < SPAN[1] and file[:8] not in other and float(r["fit"] or 0) >= 70:
            t = int((stamp(file)-stamp("20190101T000000Z")).total_seconds()) - 51*(rec==R[0])
            clock[file] = (t, int(r["seconds"]))
    eligible = {(r["recording"],int(r["whale"])) for r in read(src,"whales/"+rec)
                if r["recording"] in clock and int(r["steady"] or 0)>=60 and .5<=float(r["uneven"] or 0)<10}
    tracks = defaultdict(lambda:defaultdict(dict))
    for name, i, second, bearing in marks(con,folder,rec,clock):
        if (name,i) in eligible and bearing is not None and math.isfinite(bearing):
            tracks[name][i].setdefault(round(second*S),bearing)
    return clock, tracks


def active(tracks, offset):
    out = {}
    for i,tra in tracks.items():
        m = [(t-offset*S,v) for t,v in tra.items() if offset*S<=t<(offset+60)*S]
        if len(m) >= 12:
            z = np.mean(np.exp(1j*np.deg2rad([v for t,v in m])))
            if abs(z) >= .5:
                out[i]=(np.array(sorted(t for t,v in m),dtype=np.int64),float(np.angle(z,deg=True)))
    return out


def peak(a,b):
    # Every eligible difference, left inclusive 30 ms, earliest tie.
    delta = np.sort(np.subtract.outer(a,b).ravel())
    delta = delta[abs(delta)<2*S]
    if len(delta)<12:
        return None
    mass = np.searchsorted(delta, delta+30000,side="left") - np.arange(len(delta))
    k = int(mass.argmax())
    start = delta[k]
    other = mass[abs(delta-start)>100000].max(initial=0)
    return int(start) if mass[k] >= max(12,2*other) else None


def one_to_one(a,b,lo,hi):
    i=j=0
    while i<len(a) and j<len(b):
        diff = a[i]-b[j]
        if diff < lo:
            i+=1
        elif diff>=hi:
            j+=1
        else:
            yield int(a[i]),int(b[j])
            i+=1
            j+=1


def unique(edges):
    left,right = Counter(e[0] for e in edges), Counter(e[1] for e in edges)
    return [e for e in edges if left[e[0]]==right[e[1]]==1]


def eligible_pairs(tracks):
    return {frozenset((i,j)) for i,j in combinations(tracks,2)
            if abs((tracks[i][1]-tracks[j][1]+180)%360-180) >= 15}


def window(l,r,shift,pa,pb):
    links = []
    for i,(a,_) in l.items():
        for j,(orig,_) in r.items():
            b = np.sort((orig+shift*S)%(60*S))
            low = peak(a,b)
            if low is None:
                continue
            hits = list(one_to_one(a,b,low,low+30000))
            if len(hits)>=12:
                links.append((i,j,{u//(10*S) for u,v in hits}))
    counts = [len(s&t) for (i,j,s),(k,m,t) in combinations(unique(links),2)
              if frozenset((i,k)) in pa and frozenset((j,m)) in pb]
    return bool(counts), max(counts,default=0)>=3


def main():
    folder = Path(sys.argv[1])
    src = tables()
    pins(folder)
    verify_inputs(src)
    conn = db()
    (clk,x),(clk2,y) = [populate(src,rec,conn,folder) for rec in R]
    assert (len(clk),len(clk2))==(318,346)
    counts = np.zeros(7,dtype=int)
    for f,(begin,duration) in sorted(clk.items()):
        for u in range(0,duration-59,60):
            overlaps = [(g,begin+u-t) for g,(t,d) in clk2.items() if t<=begin+u and begin+u+60<=t+d]
            if len(overlaps)!=1:
                continue
            g,v = overlaps[0]
            l,r = active(x[f],u),active(y[g],v)
            pa,pb = eligible_pairs(l),eligible_pairs(r)
            counts[:3] += (1,bool(pa),bool(pb))
            if pa and pb:
                counts[3:5] += window(l,r,0,pa,pb)
                for k,shift in enumerate([20,-20]):
                    counts[5+k]+=window(l,r,shift,pa,pb)[1]
    print("files",len(clk),len(clk2),"windows candidates384 candidates705 pairs confirmed +20 -20")
    print(*counts)
    assert tuple(counts)==(570,228,240,145,143,0,0)


if __name__=="__main__":
    main()
