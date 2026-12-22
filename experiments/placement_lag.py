"""PL-01. python -I placement_lag.py /path/to/S06 [more input directories]"""
from dataclasses import dataclass
from hashlib import file_digest
from itertools import combinations
from pathlib import Path
import sys

import numpy as np
from scipy.io import loadmat

# Jacobs et al., hashes pinned by T-1514 at 5f7b1b8b0.
SHA = {
    "sw14_119a": "1b7cfcc18195c63bcd6e800f76269859ed84606be88e7f3a7a2a66c3b5648f48",
    "sw14_119b": "782295a97a144402a26f8b107704b21247c3b68ade1e96912a7e33f5c5942c4e",
    "sw15_061b": "3d3e087e4a81676b1d643f9f92687da0fd6879458521642f6cadafb7111f8861",
    "sw15_061c": "be609b63d2a8ba9a4d7e23b41a7eacd070009fd6d3e4eaf0a24536f62df9caa2",
    "sw15_078a": "d5ddb1935a153bfd8e9d95d2ba59e22f3a9465989e3c7f15a3b68f5ace7a011c",
    "sw15_078b": "d72d1eebd2433a8ec2594ce3c06d864895f837611302fbe4b8da32d82c13d2ef",
    "sw15_078c": "88f7fb43f9a8c70a68f669f66cdd297755e5afd86631bfeb2da7005da54e9704",
    "sw15_090a": "3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371",
    "sw15_090b": "277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8",
    "sw15_091a": "f8a49612a76605918ee1876c7d5b16911c81ad5a3e2c3ced080f019aa879d82e",
    "sw15_091b": "b7baa5cc481c90b2492d3cb0ade81c56fd33735ef0a8d885e965e5388c059853",
}
# Centiseconds to avoid threshold roundoff. See companion_stop.py at 5f7b1b8b0.
CLOCK = {"119": [0, 187017], "061": [0, 383384], "078": [0, 122422, 246684],
         "090": [0, 144972], "091": [0, 201147]}
TAGS = {d: sorted(t for t in SHA if t[5:8] == d) for d in CLOCK}
OFFSET = {t: shift for d in CLOCK for t, shift in zip(TAGS[d], CLOCK[d], strict=True)}


@dataclass(frozen=True)
class Start:
    tag: str
    index: int
    deep: int
    lower: int

    def clock(self):
        gap = 1123 if self.tag == "sw15_091a" and self.index > 64320 else 0
        return self.index * 10 + OFFSET[self.tag] + gap


def inputs(paths):
    data = {}
    for tag, digest in SHA.items():
        name = tag + "prh10.mat"
        path = next(root/name for root in paths if (root/name).is_file())
        with path.open("rb") as f:
            if file_digest(f, "sha256").hexdigest() != digest:
                raise ValueError(name)
        m = loadmat(path, variable_names=["p", "pitch", "fs"])
        p, a = (m[k].astype(float).ravel() for k in ("p", "pitch"))
        assert m["fs"].item() == 10 and p.shape == a.shape
        data[tag] = p, a
    return data


def starts(tag, p, threshold):
    # Keep the first 200 m crossing attributed to each departure.
    below = np.flatnonzero(p >= 200)
    shallow = np.flatnonzero(p < threshold)
    events = {}
    for k in np.flatnonzero(np.diff(below, prepend=-2) != 1):
        deep = int(below[k])
        if not deep:
            continue
        count = np.searchsorted(shallow, deep)
        if not count:
            continue
        i = int(shallow[count-1]) + 1
        if tag == "sw15_078c" and i > 163160:
            continue
        lower = int(below[k-1]) + 1 if k else 0
        events.setdefault(i, Start(tag, i, deep, lower))
    return list(events.values())


def match(data, threshold):
    starts_by_tag = {t: starts(t, p, threshold) for t, (p, _) in data.items()}
    pairs = {}
    for d in CLOCK:
        for a, b in combinations(TAGS[d], 2):
            for x in starts_by_tag[a]:
                if not starts_by_tag[b]:
                    continue
                y = min(starts_by_tag[b], key=lambda e: abs(e.clock() - x.clock()))
                if abs(y.clock() - x.clock()) < 6000:
                    pairs.setdefault(d, []).append((x, y))
    assert {d: len(v) for d, v in pairs.items()} == {"119": 1, "061": 4, "090": 4, "091": 3}
    target = {10: [7.0, 1.7, 12.3], 2: [6.8, 2.3, 12.0]}[threshold]
    all_lags = []
    for d, events in pairs.items():
        assert len(set(t for xy in events for t in xy)) == 2*len(events)
        lag = np.array([y.clock()-x.clock() for x, y in events])
        all_lags.extend(abs(lag))
        if d != "119":
            expected = target[["061", "090", "091"].index(d)]
            assert round(np.std(lag/100, ddof=1), 1) == expected
    assert sum(x <= 300 for x in all_lags) == 4
    assert sum(x <= 1000 for x in all_lags) == {10: 10, 2: 9}[threshold]
    print("baseline", threshold, "m", len(all_lags), "median absolute lag", np.median(all_lags)/100)
    return pairs


def changes(event, data, threshold, xs, level):
    p, pitch = data[event.tag]
    j, end = event.index, event.deep
    lo = event.lower
    if event.tag == "sw15_091a" and end > 64320:
        lo = max(lo, 64321)
    if not lo < j <= end:
        raise ValueError("invalid nominal dive")
    ref = 0.
    if level:
        window = pitch[max(0, j-1200):max(0, j-200)]
        ref = np.median(window) if window.size == 1000 else np.nan
    sl = slice(lo, end+1)
    z, tilt = p[sl], np.sin(pitch[sl]-ref)
    result = np.full(len(xs), np.nan)
    for k, x in enumerate(xs):
        trace = z if x == 0 else z + x*tilt
        earlier = np.flatnonzero(trace < threshold)
        if not len(earlier):
            continue
        i = lo + int(earlier[-1]) + 1
        if i > end or not np.isfinite(trace[min(i, j)-1-lo:]).all():
            continue
        if event.tag == "sw15_078c" and i > 163160:
            continue
        result[k] = (i-j)*10  # centiseconds
    assert result[len(xs)//2] == 0
    return result


def assess(data, pairs, threshold, bound, level):
    xs = np.arange(-bound, bound+0.125, 0.25)
    print("grid", threshold, "m; +/-", bound, "m; level", level, "settings", len(xs)**2)
    secure = near = complete = 0
    for d, events in pairs.items():
        m = len(events)
        obs = np.array([b.clock()-a.clock() for a, b in events])
        shifts = np.array([[changes(ab[i], data, threshold, xs, level)
                            for ab in events] for i in range(2)])
        dif = shifts[1].T[None, :, :] - shifts[0].T[:, None, :]
        ok = np.isfinite(dif).all(axis=2)
        delta = dif[ok]
        lag = obs + delta
        same = (np.sign(lag) == np.sign(obs)).all(axis=0)
        three = ((abs(lag) <= 300) == (abs(obs) <= 300)).all(axis=0)
        print(d, "n", m, "invalid", int((~ok).sum()), "same sign", int(same.sum()),
              "same <=3", int(three.sum()), "max tag s", np.nanmax(abs(shifts))/100,
              "max lag change s", abs(delta).max()/100,
              "tag shifts >10 s", int(np.sum(abs(shifts) > 1000)))
        if ok.all():
            complete += m
            secure += int(same.sum())
            near += int(three.sum())
        if m < 2:
            continue
        sd = np.std(lag, axis=1, ddof=1)/100
        change = np.std(delta, axis=1, ddof=1)/100
        base = np.std(obs, ddof=1)/100
        assert abs(np.std(obs+517, ddof=1)/100 - base) < 1e-10
        i = np.argmin(sd)
        low = xs[np.argwhere(ok)[i]]
        print("   sd %.4f range %.4f %.4f at min %+.2f %+.2f max change sd %.4f" %
              (base, sd[i], sd.max(), low[0], low[1], change.max()))
        print("   min setting changes in s", " ".join("%+.2f" % v for v in delta[i]/100))
    print("full grid n", complete, "constant sign", secure, "constant <=3", near)


def main(paths):
    data = inputs(paths)
    print("verified", len(data), "S06 files")
    high, low = match(data, 10), match(data, 2)
    assert [[(a.tag, a.deep, b.tag, b.deep) for a, b in e] for e in high.values()] == [
        [(a.tag, a.deep, b.tag, b.deep) for a, b in e] for e in low.values()]
    print("same deep events at both thresholds")
    assess(data, high, 10, 2.5, False)
    assess(data, low, 2, 2.5, False)
    assess(data, high, 10, 5, False)
    assess(data, high, 10, 2.5, True)


if __name__ == "__main__":
    main(list(map(Path, sys.argv[1:])))
