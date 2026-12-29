"""Read selected primitive XDR vectors. No R methods or archive code are invoked."""
import gzip
import hashlib
from pathlib import Path
import struct

import numpy as np


OLD = "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"
LARGE = "22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9"


def open_gzip(name,key):
    with Path(name).open("rb") as f:
        assert hashlib.file_digest(f,"sha256").hexdigest()==key
    return gzip.open(name,"rb")


def numeric(f,start,n,kind=14):
    f.seek(start)
    assert struct.unpack(">II",f.read(8))==(kind,n)
    return np.frombuffer(f.read(n*8),dtype=">f8").astype(float)


def names(f,start,n):
    f.seek(start)
    assert struct.unpack(">II",f.read(8))==(16,n)
    result = []
    for _ in range(n):
        kind,size = struct.unpack(">Ii",f.read(8))
        assert kind & 255 == 9 and -1<=size<=64
        result.append(f.read(max(size,0)).decode("ascii"))
    return np.array(result)


def early(path):
    n = 26165
    with open_gzip(path,OLD) as f:
        utc = numeric(f,8814,n,782)
        tag = names(f,218218,n)
        elapsed = numeric(f,663031,n)
        depth = numeric(f,1081687,n)
        pitch = np.degrees(numeric(f,1291015,n))
    assert len(set(tag))==28 and all(t.startswith("sw") and int(t[2:4])<19 for t in tag)
    assert np.isfinite(utc).all() and np.isfinite(elapsed).all() and np.nanmax(abs(pitch))<=90
    return tag,utc,elapsed,depth,pitch


def archive(path,allowed):
    # S2648R v1 mtab_all. Offsets from T-3375 / experiments/buzz-heading/read_tags.py.
    n = 37301
    assert len(allowed)==28 and all(int(t[2:4])<19 for t in allowed)
    with open_gzip(path,LARGE) as f:
        utc = numeric(f,177151536,n,782)
        tag = names(f,177450028,n)
        elapsed = numeric(f,178084153,n)
        flag = numeric(f,185290117,n)
        audit_tag = names(f,222191607,n)
    keep = np.isin(tag,sorted(allowed))
    return tuple(x[keep] for x in (tag,utc,elapsed,audit_tag,flag))
