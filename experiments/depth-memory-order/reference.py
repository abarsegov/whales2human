"""Independent reconstruction of the two reference screens in PR 5065."""
import csv
import gzip
import hashlib
from collections import defaultdict, namedtuple
from datetime import datetime, timedelta
from math import fsum
from pathlib import Path
from statistics import median

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
SEASONS = ("2017-2018", "2018-2019", "2019-2020")
Seed = namedtuple("Seed", "depth bearing dist rate")
Row = namedtuple("Row", "file day season a b m first x held y history w")
DIGESTS = """06729f80ef6c5dec3c45b8c0662bc87da3d5834e38755fcf4b3bafbe293b8acf  experiments/forecast/2017-2018.csv.gz
68889e9ddad3e01be00f22817b2ff5504242648e23198a14a9b78940441da73c  experiments/forecast/2018-2019.csv.gz
b9ca061b65d40da193212dc7abe95c4c900007457bc58af1634baa7b7b4d91be  experiments/forecast/2019-2020.csv.gz
7be8c264b53940dffe64dbe088dc229df3a8f2566ade35fe4be4218fe2176774  experiments/which-animal/kinds.csv"""


def authenticate():
    for line in DIGESTS.splitlines():
        digest, name = line.split()
        path = ROOT.parent / name
        raw = path.read_bytes()
        # The single text input may be checked out with Windows line endings.
        if path.name == "kinds.csv":
            raw = raw.replace(b"\r\n", b"\n")
        assert hashlib.sha256(raw).hexdigest() == digest, name
    with (ROOT/"which-animal/kinds.csv").open() as f:
        return {(t["recorder"][:3].lower(), "AMAR" + t["recorder"].split("-")[-1], t["day"])
                for t in csv.DictReader(f) if t["kind"] == "other"}


def center(track):
    a = sorted(v.bearing for v in track.values())
    if a[-1] - a[0] > 180:
        right = a[1:] + [360 + a[0]]
        j = max(range(len(a)), key=lambda i: right[i] - a[i]) + 1
        a = a[j:] + [u + 360 for u in a[:j]]
    return median(a) % 360


def far(u, v):
    return min((u-v) % 360, (v-u) % 360) >= 15


def mean(x):
    return fsum(x)/len(x)


def file_rows(ids, u, strict):
    # Build every issue-side choice before looking for future target depth.
    headings = {i: center(track) for i, track in ids.items()}
    first, choices = {}, {}
    for m in range(30):
        hist = {i: [tr[k] for k in (m-2, m-1) if k in tr] for i, tr in ids.items()}
        active = {i: v for i, v in hist.items() if v and
                  (not strict or (len(v) == 2 and max(t.dist for t in v) <= 3500))}
        for b, past in active.items():
            for a, other in active.items():
                if a == b:
                    continue
                ok = (all(far(j.bearing, k.bearing) for j, k in zip(other, past))
                      if strict else far(headings[a], headings[b]))
                if ok:
                    x = mean([t.depth for t in other]) - u
                    first.setdefault((a, b), (m, x))
                    choices.setdefault((b, m), []).append((a, x))
    found = []
    for (b, m), cues in choices.items():
        tr = ids[b]
        target = [tr[j].depth for j in (m+1, m+2) if j in tr]
        if len(target) < 1 + int(strict):
            continue
        prior = [tr[j] for j in (m-2, m-1) if j in tr]
        d = mean([t.depth for t in prior])
        rate = mean([t.rate for t in prior])
        z = d/500
        features = (1., d-u, rate, z, min(z, .6), z*z, z*rate)
        found.append([(a, b, m, first[a,b][0], x, first[a,b][1], mean(target)-u, features)
                      for a, x in cues])
    for batch in found:
        for event in batch:
            yield (*event, 1/(len(batch)*len(found)))


def seasons(strict):
    excluded = authenticate()
    seen = set()
    for season in SEASONS:
        files = defaultdict(lambda: defaultdict(dict))
        dates = set()
        with gzip.open(ROOT/"forecast"/(season+".csv.gz"), "rt") as f:
            for rec in csv.DictReader(f):
                fid = rec["recording"]
                device, when = fid.split(".")
                stamp = datetime.strptime(when, "%Y%m%dT%H%M%SZ")
                dates.add(stamp.date())
                site = rec["site"]
                if strict and (site, device, when[:8]) in excluded:
                    continue
                m = int(rec["minute"])
                if rec["depth"] and 0 <= m < 30:
                    cells = files[site, device, stamp, fid][int(rec["whale"])]
                    assert m not in cells
                    cells[m] = Seed(*(float(rec[c]) for c in ("depth", "bearing", "range", "rate")))
        assert seen.isdisjoint(dates)
        seen.update(dates)
        rows = []
        context = defaultdict(list)
        for (site, device, stamp, fid), ids in sorted(files.items()):
            archive = context[site, device]
            prev = [avg for t, avg in archive if timedelta(0) < stamp-t <= timedelta(hours=720)]
            if len(prev) >= 5:
                batch = [Row(fid, stamp.date(), season, *s) for s in file_rows(ids, mean(prev), strict)]
                if batch:
                    assert abs(fsum(r.w for r in batch)-1) < 1e-12
                    rows.extend(batch)
            archive.extend((stamp, mean([s.depth for s in t.values()])) for t in ids.values())
        yield rows


def arrays(train, test, history):
    # Solve by augmented least squares rather than forming the normal equations.
    def design(data):
        return np.array([(z.history if history else ())+(z.x,) for z in data])
    t, a = design(train), design(test)
    root = np.sqrt([z.w for z in train])
    target = root*np.array([z.y for z in train])
    def fit(matrix):
        n = matrix.shape[1]
        reg = np.eye(n)*np.sqrt(1e-9 if history else 0.)
        return np.linalg.lstsq(np.vstack((root[:,None]*matrix, reg)),
                               np.r_[target, np.zeros(n)], rcond=None)[0]
    beta = fit(t)
    base = a[:,:-1] @ fit(t[:,:-1]) if history else np.zeros(len(test))
    y = np.array([z.y for z in test])
    w = np.array([z.w for z in test])
    residual = y - a[:,:-1] @ beta[:-1]
    return np.column_stack((w, y, y-base, residual, beta[-1]*a[:,-1],
                            beta[-1]*np.array([z.held for z in test])))


def reverse_loss(x, r, w):
    # Integrate the squared distance between oppositely sorted weighted quantiles.
    i, j = x.argsort(), r.argsort()[::-1]
    p, q = np.r_[0., w[i].cumsum()], np.r_[0., w[j].cumsum()]
    lo = np.maximum(p[:-1,None], q[:-1])
    hi = np.minimum(p[1:,None], q[1:])
    mass = np.maximum(hi-lo, 0.)
    assert max(abs(mass.sum(axis=0)-w[j])) < 1e-12
    assert max(abs(mass.sum(axis=1)-w[i])) < 1e-12
    return np.sum(mass*(x[i,None] - r[j])**2)


def groups(test, lag):
    buckets = defaultdict(list)
    for i, z in enumerate(test):
        if z.m >= z.first + lag:
            buckets[z.file, z.a, z.b].append(i)
    return buckets.values()


def reference(strict, history, test, values, verbose):
    w, y, b, r, x, f = values.T
    denom = w @ (y**2)
    bad = fsum(reverse_loss(x[k],r[k],w[k]) for k in groups(test, 0))
    actual = w @ ((r-x)**2)
    current = 100*((w @ (b**2))-actual)/denom
    worst = 100*((w @ (b**2))-bad)/denom
    later = [i for i,z in enumerate(test) if z.m-z.first>=2]
    assert len(later) == (435 if strict else 1533)
    gain = 100*(w[later] @ (((r-f)**2-(r-x)**2)[later])) / (w[later] @ y[later]**2)
    expected = {(False, False): (21.2767,20.4076,15.5349),
                (False, True): (.0615,.0447,.0025),
                (True, False): (30.8672,30.1546,17.5497),
                (True, True): (.1927,.1592,.0044)}
    got = (current, worst, gain)
    if verbose:
        print("strict",int(strict),"history",int(history),"test",len(test),
              "current %.7f worst %.7f later gain %.7f"%got, "later n",len(later))
    assert max(abs(u-v) for u,v in zip(got,expected[strict,history])) < .0001, got


def checked(verbose=False):
    result = []
    for strict in (False,True):
        left, train, right = list(seasons(strict))
        assert list(map(len, [left,train,right])) == ([626,391,470] if strict else [1947,1449,1492])
        test = left + right
        for history in (False,True):
            values = arrays(train,test,history)
            reference(strict,history,test,values,verbose)
            result.append((strict,history,test,values))
    return result


if __name__ == "__main__":
    checked(True)
    print("All four source digests, season splits and 12 reference comparisons match.")
