"""Retrieve the two S09 navigation arrays by ranges and check the saved schedules."""
import hashlib
import http.client
import io
import math
import sys
from decimal import Decimal, localcontext, ROUND_CEILING
from fractions import Fraction
from pathlib import Path

import numpy as np

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
import buoy_rates as B

# Packed navigation format and digests from T-4006 by @weals-theater.
PINS = {
    "2023-12-24--23-05-40--01-02-52.hdf5": "fbd38b56d9587022f0976fa65a6e40e67361cd5ab0aeb723a9dfa2f4185123af",
    "2024-01-02--18-17-17--01-06-01.hdf5": "4db2fb44f9c436c489a9457890a0e7178589313009a4c0beafca5c124ec11b3d",
}


class Remote(io.RawIOBase):
    BLOCK = 65536

    def __init__(self, name):
        self.path = "/public.php/dav/files/teraP2NGnZWWSAi/Recordings/" + name
        self.client = http.client.HTTPSConnection("libdrive.ethz.ch", timeout=35)
        self.pos = 0
        self.parts = {}
        self.size = None
        self.block(0)

    def block(self, start):
        if start not in self.parts:
            if len(self.parts) >= 1024:
                raise RuntimeError("unexpected volume")
            end = start+self.BLOCK-1
            for attempt in range(3):
                try:
                    self.client.request("GET", self.path, headers={"Range": f"bytes={start}-{end}"})
                    reply = self.client.getresponse()
                    if reply.status != 206:
                        raise IOError(f"HTTP {reply.status}")
                    span, size = reply.getheader("Content-Range", "").split("/")
                    size = int(size)
                    stop = min(end, size-1)
                    if span != f"bytes {start}-{stop}" or self.size not in (None, size):
                        raise IOError("range mismatch")
                    data = reply.read(self.BLOCK+1)
                    if len(data) != stop-start+1:
                        raise IOError("short read")
                    self.size = size
                    self.parts[start] = data
                    break
                except (OSError, http.client.HTTPException):
                    self.client.close()
                    if attempt == 2:
                        raise
        return self.parts[start]

    def tell(self):
        return self.pos

    def seek(self, offset, whence=0):
        self.pos = (0, self.pos, self.size)[whence] + offset
        return self.pos

    def readinto(self, b):
        n = 0
        while n < len(b) and self.pos < self.size:
            k = self.pos // self.BLOCK * self.BLOCK
            chunk = self.block(k)
            s = self.pos-k
            count = min(len(chunk)-s, len(b)-n)
            b[n:n+count] = chunk[s:s+count]
            self.pos += count
            n += count
        return n

    def close(self):
        self.client.close()
        super().close()


def navigation(folder, name, fetch):
    path = folder/(name+".f64")
    if fetch and not path.exists():
        import h5py
        with Remote(name) as stream, h5py.File(stream, "r") as h:
            axes = [h[f"recorders/Rec-{s}/track/{key}"][:] for s in "ABCD" for key in "xyz"]
            n = min(map(len, axes))
            raw = np.column_stack([a[:n] for a in axes]).astype("<f8").tobytes()
        assert hashlib.sha256(raw).hexdigest() == PINS[name]
        with path.open("xb") as writer:
            writer.write(raw)
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == PINS[name]
    return np.frombuffer(raw, dtype="<f8").reshape((-1, 4, 3))


def check_time(p, q, nav):
    ix, k = int(q[4]), int(q[5])
    seq = [int(x) + p.arrivals[0] for x in q[7:]]
    source = list(B.points(p))[ix]
    with localcontext() as ctx:
        ctx.prec = 50
        centres, other = [], []
        positions = []
        for j, mark in enumerate(p.arrivals):
            sec = int(p.key[4]) + round(Fraction(mark, 10**6))
            x, y, z = nav[p.key[3]][sec, j % 4]
            pos = [round(float(v)*1000) for v in (x, y, abs(z))]
            positions.append(tuple(pos))
            if k & (1 << (7-j)):
                pos[2] *= -1
            dist = sum((Decimal(str(a))-Decimal(b)/1000)**2 for a, b in zip(source, pos)).sqrt()
            centres.append(Decimal(mark) - dist*10**6/Decimal("1469.1"))
            other.append(mark - math.dist(source, [b/1000 for b in pos])*10**6/1469.1)
        assert max(abs(float(x)-y) for x, y in zip(centres, other)) < 1e-5
        nominal = np.tile(np.array(p.xyz, float), (2, 1))
        drift = np.linalg.norm(nominal - np.array(positions)/1000, axis=1).max()
        unchanged = max(abs(x-y) for x, y in zip(centres, seq))
        assert (unchanged <= 1000) == (max(abs(x-y) for x, y in zip(other, seq)) <= 1000)
        prev, retimed, double = -10**15, {}, -10**15
        ok, alt = True, True
        for t in sorted(set(seq)):
            members = [i for i, x in enumerate(seq) if t == x]
            assert len(set(i % 4 for i in members)) >= 2
            left = max(centres[i] for i in members) - 1000
            right = min(centres[i] for i in members) + 1000
            prev = max(prev+25000, int(left.to_integral_value(rounding=ROUND_CEILING)))
            double = max(double+25000, math.ceil(max(other[i] for i in members)-1000))
            ok &= prev <= right
            alt &= double <= min(other[i] for i in members)+1000
            assert prev == double
            retimed[t] = prev
        assert ok == alt
        if ok:
            assert all(abs(x-retimed[y]) <= 1000 for x, y in zip(centres, seq))
        print(q[1], *p.ids[1:], "max_shift_m", f"{drift:.4f}", "max_error_us",
              f"{unchanged:.4f}", "unchanged", unchanged <= 1000, "retimed", ok)


def run(folder, fetch):
    nav = {name: navigation(folder, name, fetch) for name in PINS}
    matches = 0
    for stem in ("buoys", "zero-buoys"):
        for r in B.table(stem):
            if r["file"] in nav:
                idx = int(r["seg_start"]) + int(float(r["t0_rel"]))
                target = [[float(r[k+"_"+a]) for a in "xyz"] for k in "ABCD"]
                actual = nav[r["file"]][idx].copy()
                actual[:, 2] = abs(actual[:, 2])
                target = np.array(target)
                target[:, 2] = abs(target[:, 2])
                assert np.array_equal(actual, target)
                matches += 1
    print("verified_navigation_arrays", len(nav), "snapshot_matches", matches)
    assert matches > 0
    pairs, stats = B.read()
    support = {p.ids: p for p in B.anchor(pairs, stats, False)}
    cases = (BASE/"bry-backed.txt").read_text(encoding="utf8").strip().splitlines()[3:]
    assert len(cases) == 3
    for row in cases:
        q = row.split()
        key = ("" if q[1] == "ordinary" else q[1], int(q[2]), int(q[3]))
        check_time(support[key], q, nav)


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3) or len(sys.argv) == 3 and sys.argv[2] != "--fetch":
        raise SystemExit("usage bry_nav.py DIRECTORY [--fetch]")
    directory = Path(sys.argv[1])
    directory.mkdir(exist_ok=True)
    run(directory, len(sys.argv) == 3)
