"""FL34. Lock second-receiver predictions without reading any of its local track IDs."""
import hashlib
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import NamedTuple
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from instrument import db, pins, peak, unique, one_to_one, S
from coverage import R, pairs, stamp, overlap
from roster import tables, read, assemble, sample

C3, C6 = (math.cos(math.radians(d))+1e-9 for d in (3,6))
C15 = math.cos(math.radians(15))


class Marks(NamedTuple):
    time: np.ndarray
    axis: np.ndarray
    track: np.ndarray
    echo: np.ndarray
    number: np.ndarray

    def subset(self, mask):
        return Marks(*(x[mask] for x in self))

    def before(self):
        return self.subset(self.time < 0)

    def planted(self):
        # Delete the future and replace it by 20 duplicate marks exactly at issue.
        x = self.before()
        return Marks(np.r_[x.time,np.zeros(20,dtype=np.int64)],
                     np.vstack([x.axis,np.tile([1.,0.,0.],(20,1))]),
                     np.r_[x.track,np.zeros(20,dtype=np.int64)],
                     np.r_[x.echo,np.zeros(20,dtype=bool)],
                     np.r_[x.number,-np.arange(1,21)])


def panel(src):
    # No matching by track number here. The earlier paired files only set the roster.
    files = pairs()
    match = {x:(a,b,i) for a,b in files for i,x in enumerate((a,b))}
    assert len(match)==2*len(files)
    length = {(rec,r["recording"]): int(r["seconds"]) for rec in R
              for r in read(src,"recordings/"+rec)}
    rows, _ = assemble(src)
    subset = defaultdict(list)
    for r in sample(rows,1,True,False):
        if r["file"] not in match:
            continue
        a,b,i = match[r["file"]]
        assert r["rec"]==R[i]
        gap = int((stamp(a)-stamp(b)).total_seconds())
        t = (r["m"]+1)*60
        duration = length[R[1-i],(a,b)[1-i]]
        if overlap(t,gap,i,duration,0)[1]:
            assert i == 1
            u = t-gap+51
            assert u+62 <= duration
            subset[a,b,u,t].append(r)
    assert sum(map(len,subset.values())) == 219
    return subset


def series(conn, folder, rec, files):
    # Select a constant in place of whale at 384, even for the post check.
    ident = "whale" if rec == R[1] else "0"
    sql = f"""SELECT recording, second::DOUBLE AS t, bearing::DOUBLE AS az,
                     height::DOUBLE AS el, {ident} AS id, echo, file_row_number AS rn
              FROM read_parquet(?,file_row_number=true)
              WHERE khz::DOUBLE < 4.6 AND isfinite(bearing) AND isfinite(height)
              AND recording IN (SELECT unnest(?)) ORDER BY recording, file_row_number"""
    d = conn.execute(sql,[str(folder/(rec+".parquet")),sorted(files)]).fetchnumpy()
    assert not any(np.ma.is_masked(v) for v in d.values())
    stamps = d["recording"]
    out = {}
    for name in sorted(files):
        i = np.flatnonzero(stamps==name)
        us = np.rint(d["t"][i]*S).astype("int64")
        order = np.argsort(us,kind="stable")
        i = i[order]
        bearing,height = np.deg2rad(d["az"][i]),np.deg2rad(d["el"][i])
        vec = np.column_stack((np.cos(height)*np.cos(bearing),np.cos(height)*np.sin(bearing),np.sin(height)))
        out[name] = Marks(us[order],vec,d["id"][i],d["echo"][i],d["rn"][i])
    return out


def relative(m, t, include_echo):
    return m._replace(time=m.time-t*S) if include_echo else relative(m.subset(~m.echo),t,True)


def thin(m):
    if not len(m.time):
        return m
    return m.subset(np.r_[True,np.diff(m.time)>120000])


def cones(m):
    if len(m.time)<9:
        return
    v = m.axis
    count = np.empty(len(v),dtype=int)
    for start in range(0,len(v),256):
        count[start:start+256] = np.count_nonzero(v[start:start+256] @ v.T > C3,axis=1)
    while np.max(count)>=9:
        k = int(count.argmax())
        mid = np.median(v[v @ v[k]>C3],axis=0)
        axis = mid/np.linalg.norm(mid)
        count[k] = 0
        count[v @ axis>C6] = 0
        if abs(axis[2]) >= math.sin(math.radians(70)):
            continue
        seq = thin(m.subset(v @ axis>C3))
        if len(seq.time)>=12:
            yield axis,seq


class Link(NamedTuple):
    axis: tuple
    twice: int
    used: tuple


def link_tracks(a,b,rotation):
    # a are 384 local axes and b the original 705 tracks.
    found = []
    for j,(axis,m) in enumerate(a):
        tx = (m.time+28*S+rotation*S)%(26*S)-28*S
        sort = np.argsort(tx,kind="stable")
        x = tx[sort]
        ids = dict(zip(map(int,x),map(int,m.number[sort])))
        for k,y in b.items():
            low = peak(x,y)
            if low is None:
                continue
            hits = list(one_to_one(x,y,low,low+30000))
            if len(hits)<12 or hits[-1][1]-hits[0][1]<10*S:
                continue
            d = sorted(i-l for i,l in hits)
            delay = d[(len(d)-1)//2]+d[len(d)//2]
            found.append((j,k,Link(tuple(map(float,axis)),delay,tuple(ids[i] for i,l in hits))))
    return {k:edge for j,k,edge in unique(found)}


def lock(x,y):
    a = x.subset((x.time>=-28*S) & (x.time< -2*S))
    b = y.subset((y.time>=-26*S) & (y.time< -4*S) & (y.track>=0))
    sources = {}
    for k in np.unique(b.track):
        z = thin(b.subset(b.track==k))
        if len(z.time)>=12:
            sources[int(k)] = z.time
    axes = list(cones(a))
    return {s:link_tracks(axes,sources,s) for s in (0,9,-9)}


def build(check=False):
    folder = Path(sys.argv[1])
    pins(folder)
    groups = panel(tables())
    conn = db()
    m,n = [series(conn,folder,r,{key[j] for key in groups}) for j,r in enumerate(R)]
    conn.close()
    cases = []
    for key,rows in sorted(groups.items()):
        a,b,u,t = key
        for echo in (False,True):
            x,y = relative(m[a],u,echo),relative(n[b],t,echo)
            frozen = lock(x.before(),y.before()) if u>=28 else {s:{} for s in (0,9,-9)}
            if check and u>=28:
                assert frozen == lock(x,y) == lock(x.planted(),y.planted())
            for r in rows:
                cases.append((echo,key,r,frozen,x,y))
    return cases


def attached(row,links):
    if row["b"] not in links:
        return 0
    ref = links[row["b"]].axis
    return sum(j in links and np.dot(ref,links[j].axis)<=C15 for j in row["peers"])


def stamp_key(row):
    return f'{row["file"]}|{row["m"]}|{row["b"]}'


def fingerprint(rows):
    return hashlib.sha256("".join(k+"\n" for k in sorted(map(stamp_key,rows))).encode()).hexdigest()


def subset(cases,echo,has_y):
    return [(key,r,m,x,y) for e,key,r,m,x,y in cases if e==echo and (r["y"] is not None)==has_y]


def frozen_hash(cases):
    book = []
    for e,key,r,links,x,y in cases:
        link = links[0].get(r["b"])
        axis = "" if not link else ",".join(f"{v:.9f}" for v in link.axis)
        book.append(f"{e}|{stamp_key(r)}|{axis}|{link.twice if link else ''}|{attached(r,links[0])}\n")
    return hashlib.sha256("".join(sorted(book)).encode()).hexdigest()


def main():
    cases = build(check=True)
    keyset = {key for e,key,r,m,x,y in cases}
    times = Counter(key[2] for key in keyset)
    print("unique forecast windows",len(keyset),"384 seconds available",dict(sorted(times.items())))
    print("prefix tested with future deleted and planted",2*sum(n for t,n in times.items() if t>=28))
    print("preselection",frozen_hash(cases))
    print("echo measured cases short files 705tracks windows days blocks pre +9 -9 any_peer all_peers repeated384")
    for echo in (False,True):
        for measured,n in [(True,171),(False,48)]:
            group = subset(cases,echo,measured)
            assert len(group)==n
            rows = [r for k,r,h,x,y in group]
            def pre(s):
                return [r for k,r,h,x,y in group if r["b"] in h[s]]
            share = [attached(r,h[0]) for k,r,h,x,y in group]
            used = Counter(t for k,r,h,x,y in group if r["b"] in h[0] for t in h[0][r["b"]].used)
            print(int(echo),int(measured),n,sum(k[2]<28 for k,*_ in group),
                  len({r["file"] for r in rows}),len({(r["file"],r["b"]) for r in rows}),
                  len({k for k,*_ in group}),len({r["day"] for r in rows}),len({r["block"] for r in rows}),
                  *(len(pre(s)) for s in (0,9,-9)),sum(bool(c) for c in share),
                  sum(c==len(r["peers"]) for c,r in zip(share,rows)),sum(n-1 for n in used.values()))
            print("pre keys",fingerprint(pre(0)))


if __name__=="__main__":
    main()
