"""Audit S2648R v1 primitive vectors. Do not evaluate an R workspace.

Offsets follow the verified layout used by experiments/buzz-heading/read_tags.py.
Python standard library only. Argument: local path to experiment_clean.RData.
"""
import gzip
import hashlib
import math
from pathlib import Path
import struct
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import headings as h

RAW = "22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9"
TYPES = ("RC", "BUZZ")
CLOCKS = ("GMT", "elapsed")


def primitive(f, offset, length, kind):
    """Read a fixed-size array at a known XDR header, without deserialization."""
    assert f.tell() <= offset
    f.seek(offset)
    flag, rows = struct.unpack(">II", f.read(8))
    assert flag & 255 in kind and rows == length, (offset, flag & 255, rows)
    if flag & 255 == 16:
        out = []
        for _ in range(rows):
            tag, n = struct.unpack(">Ii", f.read(8))
            assert tag & 255 == 9 and -1 <= n < 65536
            out.append(f.read(n).decode("ascii") if n >= 0 else None)
        return out
    fmt = "d" if flag & 255 == 14 else "i"
    fmt = f">{rows}{fmt}"
    return struct.unpack(fmt, f.read(struct.calcsize(fmt)))


def read(path):
    with open(path, "rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest() == RAW
    with gzip.open(path, "rb") as f:
        tm, dep, elapsed, audit = [primitive(f, pos, 37301, (kind,)) for pos, kind in
                                   ((177151536,14), (177450028,16), (178084153,14), (222191607,16))]
        idx = primitive(f, 527381907, 53567, (13,))
        names = primitive(f, 527596191, 44, (16,))
        sec, gmt, length, label, fc = [
            primitive(f, pos, 53567, kind) for pos, kind in
            ((527596981,(14,)), (528025525,(14,)), (528454145,(14,)),
             (528882689,(16,)), (532313703,(10,13,14)))]
    assert len(set(names)) == 44 and 1 <= min(idx) <= max(idx) <= 44
    return tm, dep, elapsed, audit, [names[i-1] for i in idx], sec, gmt, length, label, fc


def ms(stamp):
    assert math.isfinite(stamp)
    return round(stamp*1000)


def events(path, rows, show=False):
    tm, dep, elapsed, audit, owner, sec, gmt, duration, label, fc = read(path)
    voters = [k for group in h.DATES for k in group[1]]
    catalog = {}
    if show:
        print("input", RAW, len(dep), len(sec), "44 levels")
        print("tag minutes max_abs_rounding_ms origin_range_ms class all FC1 missingFC otherFC nonfinite_duration nonpositive_duration kept max_start_diff_ms max_end_diff_ms")
    for tag in voters:
        ix = sorted((i for i, k in enumerate(dep) if k == tag), key=tm.__getitem__)
        assert ix and len(ix) == len(rows[tag]), (tag,len(ix),len(rows[tag]))
        ids = {audit[i] for i in ix}
        assert ids == {tag} and tag in owner
        origin = [tm[i]-elapsed[i] for i in ix]
        spread = 1000*(max(origin)-min(origin))
        assert all(math.isfinite(x) for x in origin) and spread < 1, (tag, spread)
        err = max(1000*abs(tm[i]-q/10) for i, q in zip(ix, sorted(rows[tag])))
        assert err <= 50.01, (tag, err)
        for kind in TYPES:
            pool = [j for j, name in enumerate(owner) if name == tag and label[j] == kind]
            missing = sum(not math.isfinite(fc[j]) or fc[j] == -2147483648 for j in pool)
            chosen = [j for j in pool if fc[j] == 1]
            kept = [j for j in chosen if math.isfinite(duration[j]) and duration[j] > 0]
            assert all(math.isfinite(sec[j]) and math.isfinite(gmt[j]) for j in kept)
            pairs = {}
            for j in kept:
                starts = (gmt[j], origin[0]+sec[j])
                pairs[j+1] = tuple((ms(s), ms(s+duration[j])) for s in starts)
            for clock, name in enumerate(CLOCKS):
                catalog[tag, kind, name] = {j: v[clock] for j, v in pairs.items()}
            if show:
                gaps = [max((abs(x[q]-y[q]) for x, y in pairs.values()), default="-")
                        for q in (0,1)]
                print(tag, len(ix), f"{err:.5f}", f"{spread:.6f}", kind, len(pool),
                      len(chosen), missing, len(pool)-missing-len(chosen),
                      sum(not math.isfinite(duration[j]) for j in chosen),
                      sum(math.isfinite(duration[j]) and duration[j] <= 0 for j in chosen),
                      len(kept), *gaps)
    return catalog


if __name__ == "__main__":
    events(sys.argv[1], h.data(), show=True)
