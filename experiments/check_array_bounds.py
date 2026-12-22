"""Numerical audit for c136ddb4. python -I check_array_bounds.py vertical_line_fixed.py data"""
from collections import defaultdict
from hashlib import sha256
import importlib.util
from itertools import product
from pathlib import Path
import sys

import numpy as np

SHA = "55e4ba667b3152a8942836d297531bbfff9ee524f5b56d08027188aac4defd7c"


def read(src, data):
    assert sha256(src.read_bytes()).hexdigest() == SHA
    spec = importlib.util.spec_from_file_location("fixed", src)
    v = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(v)
    all_rows = []
    for f, line in enumerate(src.with_name("vertical.sha256").read_text().splitlines()[:18], 1):
        digest, filename = line.split()
        cache = data/"witness-cache"/(Path(filename).stem+".npy")
        fields = cache.with_suffix(".ok").read_text().split()
        assert fields[0] == digest and fields[2] == sha256(cache.read_bytes()).hexdigest()
        x = np.load(cache)
        x[:, 0] += 60*(f-1)
        all_rows.extend(np.column_stack((np.full(len(x), f), x)))
    assert len(all_rows) == 17437
    return v, np.array(all_rows)


def main(src, data):
    v, x = read(src, data)
    ids = {t: i for i, t in enumerate(x[:, v.T])}
    groups = defaultdict(list)
    pairs = []
    for k, chain in enumerate(v.sources(x)):
        if np.median(chain[:, v.D5]) <= -10:
            continue
        prev = None
        for a in chain:
            i = ids[a[v.T]]
            groups[int(a[v.FILE])].append((i, k))
            if prev is not None and x[prev, v.FILE] == a[v.FILE]:
                pairs.append((prev, i, k))
            prev = i
    t, d1, d4, d5 = x[:, [v.T, v.D1, v.D4, v.D5]].T
    ts = np.rint(t*48000).astype(int)
    s1, s4, s5 = np.rint(np.array([d1, d4, d5])*48).astype(int)
    assert np.all(np.diff(ts) > 0)
    for f in groups:
        groups[f].sort(reverse=True)
    print("float_time float_separation float_hit n own rival")
    ref = None
    for ft, fd in product([0, 1], repeat=2):
        def valid(a, b):
            return .4 <= t[b]-t[a] <= 5 if ft else 19200 <= ts[b]-ts[a] <= 240000

        def apart(a, b):
            if fd:
                return max(abs(d4[a]-d4[b]), abs(d5[a]-d5[b])) >= 1
            return max(abs(s4[a]-s4[b]), abs(s5[a]-s5[b])) >= 48

        chosen = {}
        for a, b, k in pairs:
            if not valid(a, b) or min(abs(x[a, v.R1]), abs(x[b, v.R1])) < .7:
                continue
            for c, j in groups[int(x[b, v.FILE])]:
                if j != k and valid(c, b) and apart(c, a):
                    if abs(x[c, v.R1]) >= .7:
                        chosen[b] = (a, c)
                    break
        for fh in (0, 1):
            def hit(a, b):
                return abs(d1[a]-d1[b]) <= 1 if fh else abs(s1[a]-s1[b]) <= 48

            print(ft, fd, fh, len(chosen), *(sum(hit(pair[z], b) for b, pair in chosen.items()) for z in (0, 1)))
        exact = [int(ts[b]) for b, (a, c) in chosen.items() if abs(s1[a]-s1[b]) == 48]
        print("own exact 48 samples", exact, "strict <48", sum(abs(s1[a]-s1[b]) < 48 for b, (a, c) in chosen.items()))
        if ref is None:
            ref = chosen
            for b, (a, _) in chosen.items():
                if abs(s1[a]-s1[b]) == 48 and abs(d1[a]-d1[b]) > 1:
                    print("own boundary sample", ts[b], "error ms", abs(d1[a]-d1[b]))
        elif chosen != ref:
            for b in sorted(ref.keys() | chosen.keys()):
                if ref.get(b) != chosen.get(b):
                    a, c = ref.get(b, chosen.get(b))
                    print("changed", ft, fd, "sample", ts[b], "age s", t[b]-t[a], t[b]-t[c],
                          "separation ms", max(abs(d4[a]-d4[c]), abs(d5[a]-d5[c])),
                          "triple rows", ref.get(b), chosen.get(b))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
