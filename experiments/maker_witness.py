"""Independent numerical witnesses. No import from the continuous or grid audits."""
import hashlib
import importlib.util
from itertools import combinations
from pathlib import Path
import sys

import numpy as np

SHA = "1ff333b88ec549818d28f7851844977b204e38efd28d469a57858a02b2a2760c"


def load(source, path):
    assert hashlib.sha256(Path(source).read_bytes()).hexdigest() == SHA
    spec = importlib.util.spec_from_file_location("pinned", source)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    data = m.read(path)
    (x, zx), (y, zy) = data[m.TEST[0]], data[m.TEST[1]]
    y = y + m.TEST[2]
    runs = m.bouts(x, y)
    # Take depth at the actual matched detections on each recorder.
    def depths(series, values, times):
        idx = np.searchsorted(series, times)
        before = np.maximum(0, idx-1)
        idx = np.minimum(idx, len(series)-1)
        idx = np.where(abs(series[before]-times) < abs(series[idx]-times), before, idx)
        assert np.max(abs(series[idx]-times)) < 1e-6
        return values[idx]

    floors, signs, med = [], [], []
    for run in runs:
        a, d = run.T
        z = np.nanmedian(abs(depths(x, zx, a) - depths(y, zy, a+d)))
        floors.append(z-50)
        signs.append({"a":1, "b":-1, None:0}[m.maker(x, y, run)])
        med.append((np.median(a), np.median(d)))
    assert np.isfinite(floors).all()
    t, d = np.array(med).T
    labels = np.array(signs)
    named = np.flatnonzero(labels)
    boundaries = np.flatnonzero(np.diff(t[named]) > 600) + 1
    assert len(boundaries) == 29 and boundaries[14] == 17 and len(named) == 45
    middle = (min(t[named])+max(t[named]))/2
    links = []
    for l, r in combinations(runs, 2):
        if r[0, 0] > l[-1, 0]+60:
            continue
        closest = min((abs(a-b), a, b, u, v) for a, u in l for b, v in r)
        delta, a, b, u, v = closest
        if delta > 60 or delta <= 1e-6:
            continue
        if any(abs(sum(i)-sum(j)) <= 1e-6 for i in l for j in r):
            continue
        bound = 10*delta + 100
        force = 1500*(abs(u-v)-delta*50e-6) > bound
        links.append((force, a-middle, b-middle, u, v, bound))
    assert len(links) == 4 and sum(k[0] for k in links) == 1
    links.sort(reverse=True)
    return t-middle, d, labels, np.array(floors), named, links


def scan(data, step, drift):
    t, d, labels, floors, named, links = data
    o = np.arange(-1000, 1001, step)/1000
    early = named[:17]
    later = named[17:]
    lowest = [100., 100., 100.]
    counts = [0, 0, 0]
    examples = [None, None]
    for tick in range(-500, 501, drift):
        p = tick/1e7
        diff = (d-p*t) - o[:, None]
        correct = np.sign(diff)*labels
        train = np.all(correct[:, early] == 1, axis=1)
        depth = np.all(1500*abs(diff) >= floors, axis=1)
        check = np.array([limit - 1500*abs(abs(u-p*a-o) - abs(v-p*b-o))
                          for _, a, b, u, v, limit in links])
        delete = depth & (check[1:] >= 0).all(0)
        full = delete & (check[0] >= 0)
        for k, ok in enumerate([train, delete, full]):
            if not ok.any():
                continue
            counts[k] += int(ok.sum())
            idx = np.flatnonzero(ok)
            scores = (1+correct[idx][:, later if k == 0 else named]).sum(1)/2
            lowest[k] = min(lowest[k], float(scores.min()))
            if k == 2 or examples[k] is not None or step > 1:
                continue
            chosen = idx[(scores == (22 if k == 0 else 18)) &
                         (np.min(abs(diff[idx][:, named]), axis=1) > 0)]
            if not chosen.size:
                continue
            j = chosen[0]
            message = (f"o={o[j]:.3f} s, drift {tick/10:.1f} ppm, "
                       f"minimum absolute named residual {min(abs(diff[j, named]))*1000:.6f} ms")
            if k == 1:
                message += (f", minimum depth slack {min(1500*abs(diff[j])-floors):.4f} m,"
                            f" retained change slack {min(check[1:, j]):.4f} m,"
                            f" omitted change violation {-check[0, j]:.4f} m")
            examples[k] = message
    assert min(counts) > 0
    print(f"{step} ms / {drift/10:g} ppm: early, omitted, joint minima {lowest}")
    if step == 20:
        assert (counts[0], counts[2], lowest[0], lowest[2]) == (35, 27, 25, 41)
    else:
        for name, msg in zip(["Early 17/17 then 22/28", "Omission 18/45"], examples):
            print(name, msg if msg else "no strict witness found")
        assert all(a >= b for a, b in zip(lowest, [22, 18, 41])), "contradiction"


if __name__ == "__main__":
    data = load(*sys.argv[1:])
    scan(data, 20, 50)
    scan(data, 1, 1)
