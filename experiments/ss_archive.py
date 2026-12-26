"""Inventory S2648R fluken strings, archived parser tokens and candidate R frames. No R evaluation."""
import gzip
import hashlib
import re
import struct
import sys

# Focused structural reader. Unresolved references keep their indices.
# We identify the column-name vector by shape and separately verify the frame class.
EXPECTED = '22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9'
T = {0: 'nil', 1: 'symbol', 2: 'pairlist', 9: 'char', 10: 'logical', 13: 'integer', 14: 'double', 15: 'complex', 16: 'string', 19: 'vector', 24: 'raw', 254: 'nil', 255: 'ref'}

def u(f):
    b = f.read(4)
    if len(b) != 4:
        raise EOFError(f.tell())
    return struct.unpack('>I', b)[0]

def i(f):
    x = u(f)
    return x if x < 2 ** 31 else x - 2 ** 32

def length(f):
    n = i(f)
    if n == -1:
        return u(f) << 32 | u(f)
    if n < 0 or n > 100000000:
        raise ValueError(('length', n, f.tell()))
    return n

class Parser:

    def __init__(self, f):
        self.f = f
        self.refs = []

    def read(self, depth=0):
        if depth > 100:
            raise ValueError('depth')
        f = self.f
        off = f.tell()
        flags = u(f)
        typ = flags & 255
        attr = bool(flags & 512)
        tag = bool(flags & 1024)
        if typ == 254:
            return None
        if typ == 255:
            ix = flags >> 8 or u(f)
            return self.refs[ix - 1] if 0 < ix <= len(self.refs) else ('ref', ix)
        if typ == 1:
            v = self.read(depth + 1)
            self.refs.append(v)
            return v
        if typ == 9:
            n = i(f)
            if n == -1:
                return None
            if n < 0 or n > 10000000:
                raise ValueError(('char length', n, off))
            return f.read(n).decode('utf8', 'replace')
        if typ == 2:
            a = self.read(depth + 1) if attr else None
            t = self.read(depth + 1) if tag else None
            car = self.read(depth + 1)
            cdr = self.read(depth + 1)
            return ('pair', t, car, cdr)
        if typ in (10, 13, 14, 15, 24):
            n = length(f)
            size = {10: 4, 13: 4, 14: 8, 15: 16, 24: 1}[typ]
            zero = missing = other = 0
            remaining = n
            while remaining:
                count = min(remaining, 65536)
                data = f.read(count * size)
                if len(data) != count * size:
                    raise EOFError(f.tell())
                if typ in (10, 13):
                    for x, in struct.iter_unpack('>i', data):
                        if x == 0:
                            zero += 1
                        elif x == -2147483648:
                            missing += 1
                        else:
                            other += 1
                elif typ == 14:
                    for x, in struct.iter_unpack('>d', data):
                        if x == 0:
                            zero += 1
                        elif x != x:
                            missing += 1
                        else:
                            other += 1
                else:
                    other += count
                remaining -= count
            a = self.read(depth + 1) if attr else None
            return {'type': T[typ], 'n': n, 'offset': off, 'zero': zero, 'missing': missing, 'other': other, 'attr': a}
        if typ in (16, 19):
            n = length(f)
            vals = [self.read(depth + 1) for _ in range(n)]
            a = self.read(depth + 1) if attr else None
            return {'type': T[typ], 'n': n, 'offset': off, 'values': vals, 'attr': a}
        raise ValueError(('unsupported', typ, hex(flags), off))

def attrs(x):
    d = {}
    while isinstance(x, tuple) and len(x) == 4 and (x[0] == 'pair'):
        d[x[1]] = x[2]
        x = x[3]
    return d


def inventory(path):
    # CHARSXP of length 6. Keep byte positions, never write the decompressed workspace.
    needle = b"\x09\0\0\0\x06fluken"
    tail = b""
    hits = []
    frames = []
    with gzip.open(path) as f:
        while chunk := f.read(4 << 20):
            block = tail + chunk
            start = f.tell() - len(block)
            for m in re.finditer(needle, block):
                if m.end() > len(tail):
                    hits.append(start + m.start() + 5)
            # Candidate attributed VECSXP with 150..220 columns and a leading REAL time.
            for m in re.finditer(rb"\x03\x13\x00\x00\x00[\x96-\xdc]\x00\x00\x03\x0e", block):
                if m.end() > len(tail):
                    frames.append(start + m.start() - 2)
            tail = block[-24:]
    return hits, frames


def inspect(path):
    with open(path, "rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != EXPECTED:
            raise ValueError("wrong deposit version")
    hits, frames = inventory(path)
    print("fluken CHARSXP offsets", *hits)
    print("candidate frames", *frames)
    with gzip.open(path) as f:
        # Token table in the archived parser source. Do not execute any archived code.
        f.seek(33553646)
        data = f.read(1033)
        tok = [m[2] for m in re.finditer(rb"\x09\0\0\0([\x01-\x7f])([ -~]+)",data)
               if m[1][0] == len(m[2])]
        sig = b"".join(tok[tok.index(b"myfac2"):tok.index(b"return")])
        checks = (b"myfac2<-cut(flukes$sfromtot,breaks=mybreaks,include.lowest=T,right=F)",
                  b"mtab$fluken<-as.numeric(tapply(flukes$sfromtot,myfac2,length))",
                  b"mtab$fluken[is.na(mtab$fluken)]<-0")
        assert sig == b"".join(checks)
        print("archived cut, length and NA fill token sequence", hashlib.sha256(sig).hexdigest())
        for off in frames:
            f.seek(off)
            frame = Parser(f).read()
            shapes = [v for v in attrs(frame["attr"]).values()
                      if isinstance(v,dict) and v.get("type") == "string"]
            assert ["data.frame"] in [s["values"] for s in shapes]
            (names,) = [s["values"] for s in shapes if s["n"] == frame["n"]]
            idx = names.index("fluken")
            col = frame["values"][idx]
            assert all(v["n"] == col["n"] for v in frame["values"])
            assert len([h for h in hits if off < h < f.tell()]) == 1
            print("frame",off,"columns",len(names),"rows",col["n"],"fluken",idx+1,
                  col["type"],col["offset"],"zeros",col["zero"],"missing",col["missing"],
                  "other",col["other"])


if __name__ == "__main__":
    inspect(sys.argv[1])
