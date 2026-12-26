"""Check the closest alternative columns and reproduce the cross-deposit match in #3404."""
from collections import defaultdict
import gzip
import hashlib
from pathlib import Path
import struct
import sys

import numpy as np
import rdata


def verify(file, wanted):
    with open(file, "rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest() == wanted


def main(source, small, alternative):
    verify(source, "22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9")
    verify(small, "d400813cf6e4485c13ea6d9cfe15bb9f378a61cecac0a6ea0d19752641bfb0fe")
    verify(alternative, "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8")
    # Column order checked separately by ss_xdr.py. Absolute positions only for this digest.
    with gzip.open(source) as f:
        start, n = 177151528, 37301
        f.seek(start)
        raw = f.read(230738000-start)

    def strings(offset, count):
        pos = offset-start
        flag, length = struct.unpack_from(">II",raw,pos)
        assert flag & 255 == 16 and length == count
        pos += 8
        for _ in range(count):
            flag, size = struct.unpack_from(">Ii",raw,pos)
            assert flag & 255 == 9 and 0 <= size < 256
            pos += 8
            yield raw[pos:pos+size].decode()
            pos += size

    def vec(offset):
        flag, length = struct.unpack_from(">II",raw,offset-start)
        assert flag & 255 == 14 and length == n
        return np.frombuffer(raw, dtype=">f8", count=n, offset=offset-start+8)

    names = list(strings(230734150, 182))
    assert [names[i-1] for i in [1,2,7,24]] == ["datetime","Deploy","depth_first","fluken"]
    tags = np.array(list(strings(177450028,n)))
    dep = sorted(set(tags))
    print("S2648R deployments", len(dep))
    for num, offset in [(24,184350889),(128,216117193),(129,216415609),(130,216714025),(131,217012441)]:
        y = vec(offset)
        assert np.isfinite(y).all()
        sizes = [len(np.unique(y[tags==tag])) for tag in dep]
        print(names[num-1], "positive", int(sum(y>0)), "distinct", len(np.unique(y)),
              "varying deployments", sum(x > 1 for x in sizes), "max unique within", max(sizes))
    for k, table in sorted(rdata.read_rda(small).items()):
        print("OSF Data/mtabs.rd", k, *table.shape,
              "fluk/strok columns", [s for s in table if "fluk" in s.lower() or "strok" in s.lower()])

    m = rdata.read_rda(alternative)["mtab"]
    lookup = defaultdict(list)
    for row in m.itertuples():
        lookup[str(row.ind), round(float(row.datetime)*1000)].append((float(row.depth_first),float(row.fluken)))
    dup = sum(len(r) > 1 for r in lookup.values())
    print("S160W rows", len(m), "duplicate time keys", dup)
    utc, depth = vec(177151536), vec(179277817)
    hits, pos, matched, mismatch, ties = 0, 0, set(), 0, 0
    print("tag,source,other,first_ms_diff,exact,positive,zero,missing")
    grid = ("sw05_199a sw05_199b sw05_199c sw17_182a sw17_182b sw17_186a sw17_186b "
            "sw19_244a sw19_245a sw19_255b sw19_255c sw19_259a sw19_259b").split()
    for tag in grid:
        ix = np.flatnonzero(tags==tag)
        assert len(ix)
        before = [t for k,t in lookup if k==tag]
        ms = [round(1000*float(utc[i])) for i in ix]
        assert len(set(ms)) == len(ms)
        counts = []
        for i,t in zip(ix,ms):
            cand = lookup.get((tag,t),[])
            if len(cand)>1:
                ties += 1
            elif cand:
                d, val = cand[0]
                if d != depth[i]:
                    mismatch += 1
                else:
                    counts.append(val)
        if counts:
            matched.add(tag)
        y = np.asarray(counts)
        diff = min(ms)-min(before) if before else "-"
        print(tag,len(ix),len(before),diff,len(y),sum(y>0),sum(y==0),sum(~np.isfinite(y)),sep=",")
        hits += len(y)
        pos += int(sum(y>0))
    print("within 13 tags: matches",hits,"positive",pos,"depth mismatch",mismatch,"ties",ties)
    print("other shared tag labels outside forecast panel",len((set(dep)&{k for k,_ in lookup})-set(grid)))


if __name__ == "__main__":
    main(*map(Path,sys.argv[1:]))
