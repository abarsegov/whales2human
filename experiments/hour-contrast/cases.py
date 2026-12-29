"""Rebuild T-4486 forecast keys. Raw bearings are read again for prefix cuts."""
import csv
import gzip
import sys
import warnings
from dataclasses import dataclass, replace
from functools import lru_cache
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "forecast"))
import forecast as F

assert not F.PLAIN and not F.ROUGH


@dataclass
class Case:
    key: tuple
    rec: str
    day: str
    own: float
    change: float
    y: float
    c: np.ndarray
    e: np.ndarray
    paired: np.ndarray
    sources: tuple


def rows(name):
    with gzip.open(F.HERE / (name + ".csv.gz"), "rt") as f:
        yield from csv.DictReader(f)


@lru_cache(None)
def curves():
    data = list(rows("2018-2019"))
    out = {}
    for s in ("ble", "sav", "wil"):
        values = [(float(x["range"]) / 1000, float(x["depth"]))
                  for x in data if x["site"] == s and x["depth"]]
        out[s] = np.polyfit(*np.array(values).T, 2)
    return out


@lru_cache(None)
def data(name):
    v, b, _, rec, site = F.table("depth", name)
    raw = np.full_like(b, np.nan)
    dist = raw.copy()
    key = {}
    for x in rows(name):
        k = (x["recording"], x["whale"])
        i = key.setdefault(k, len(key))
        m = int(x["minute"])
        if m < v.shape[1] and x["depth"]:
            raw[i, m] = float(x["bearing"])
            dist[i, m] = float(x["range"]) / 1000
    np.testing.assert_allclose(F.unroll(raw), b)
    adj = v.copy()
    for i, s in enumerate(site):
        p = s.split("AMAR")[0]
        if p in curves():
            adj[i] -= np.polyval(curves()[p], dist[i])
    assert np.array_equal(np.isfinite(v), np.isfinite(adj))
    return v, adj, b, raw, rec, site


def reference(v, hour, rec, site, end, prefix):
    if not prefix:
        return F.usual(v, hour, rec, site)
    start = np.rint(hour * 3600)
    whole = np.nanmean(v, axis=1)
    ref = np.full(len(v), np.nan)
    for i in range(len(v)):
        valid = ((site == site[i]) & (start < start[i]) & (end <= start[i])
                 & (start >= start[i] - 720 * 3600) & np.isfinite(whole))
        if valid.sum() >= 5:
            ref[i] = whole[valid].mean()
    return ref


def build(name, kind, prefix=False):
    base, adj, b, raw, rec, site = data(name)
    v = base if kind == "A" else adj
    hour = F.stamp(rec)
    start = np.rint(hour * 3600)
    end = start + 60 * np.max(np.where(np.isfinite(v), np.arange(1, 31), 0), axis=1)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        v = v - reference(v, hour, rec, site, end, prefix)[:, None]
        whole = np.nanmean(v, axis=1)
        mid = np.nanmedian(b, axis=1)
    past, target = F.window(v, -2, -1), F.window(v, 1, 2)

    @lru_cache(None)
    def direction(i, m):
        if not prefix:
            return mid[i]
        return np.nanmedian(F.unroll(raw[i:i+1, :m]))

    for s in np.unique(site):
        good = np.flatnonzero((site == s) & np.isfinite(whole))
        for i in good:
            here = good[(rec[good] == rec[i]) & (good != i)]
            earlier = good[F.earlier(hour[i] - hour[good])]
            if not len(here) or not len(earlier):
                continue
            for m in np.flatnonzero(np.isfinite(past[i]) & np.isfinite(target[i])):
                j = here[np.isfinite(past[here, m])]
                if not len(j):
                    continue
                angle = direction(i, m)
                j = j[np.abs(F.turn(np.array([direction(k, m) for k in j]) - angle)) >= 15]
                h = earlier[np.abs(F.turn(mid[earlier] - angle)) >= 15]
                if prefix:
                    h = h[end[h] <= start[i] + 60 * m]
                if not len(j) or not len(h):
                    continue
                delta = v[i, m-1] - v[i, m-2] if m >= 2 else np.nan
                day = s + rec[i].split(".")[1][:8]
                yield Case((name, i, m), rec[i], day, past[i, m],
                           delta if np.isfinite(delta) else 0., target[i, m],
                           past[j, m], whole[h], past[h, m], (tuple(j), tuple(h)))


def roster(split, kind, prefix=False):
    return [c for n in F.FILES[split][0] for c in build(n, kind, prefix)]


def matched(cases, paired):
    out = []
    for c in cases:
        ok = np.isfinite(c.paired)
        if ok.any():
            h = tuple(np.asarray(c.sources[1])[ok])
            out.append(replace(c, e=(c.paired if paired else c.e)[ok],
                               paired=c.paired[ok], sources=(c.sources[0], h)))
    return out


def index(cases):
    a = {c.key: c.sources for c in cases}
    assert len(a) == len(cases)
    return a


def groups(cases, field):
    keys, g, n = np.unique([getattr(c, field) for c in cases],
                           return_inverse=True, return_counts=True)
    return len(keys), g, 1 / n[g]


def counts(cases):
    return len(cases), groups(cases, "rec")[0], groups(cases, "day")[0]


def gain(a, b, denom):
    n = len(a)
    assert n >= 2 and np.all(denom > 0)
    r = np.random.default_rng(0).integers(n, size=(4000, n))
    diff = a - b
    draw = diff[r].sum(1) / denom[r].sum(1)
    leave = (diff.sum() - diff) / (denom.sum() - denom)
    return 100 * np.array([diff.sum() / denom.sum(), *np.percentile(draw, [2.5, 97.5]),
                           leave.min(), leave.max()])
