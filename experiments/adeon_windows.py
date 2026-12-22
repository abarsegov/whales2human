"""Measure how sharing B's follow-up window affects #1152's two signs."""
import argparse
from bisect import bisect_left
from collections import Counter, defaultdict
import csv
from decimal import Decimal
from hashlib import sha256
from itertools import chain, product
from math import prod
from pathlib import Path
import runpy

import numpy as np

FILE = "e3f9e9b61bc4aba29828d6342627af0c37b5afb09e7b914612a91304d1d29b70"
FIT = "de50565e5a20ffe473aa6973a9ea3a270bdb243fa3b29fcf7240b66b1aa92f1b"


def pools(rows, indices):
    group = defaultdict(list)
    for i in indices:
        r = rows[i]
        group[r["file"], r["B"]].append(i)
    return [group[name] for name in sorted(group)]


def tick(r):
    return Decimal(r["t"])


def thin(rows, indices, wait=15, ordinary=False, reserve=False):
    kept = []
    for block in pools(rows, indices):
        def rank(i):
            r = rows[i]
            return tick(r), int(r["cue"]) if ordinary else -int(r["cue"]), r["event"]

        if reserve:
            warnings = [tick(rows[i]) for i in block if rows[i]["cue"] == "1"]
            kept += [i for i in block if rows[i]["cue"] == "1" or
                     all(abs(tick(rows[i])-s) >= wait for s in warnings)]
        else:
            last = None
            for i in sorted(block, key=rank):
                now = tick(rows[i])
                if last is None or now-last >= wait:
                    last = now
                    kept.append(i)
    return sorted(kept)


def key(row):
    return row["file"], row["B"], row["end"]


def disjoint(rows, part, rng, train):
    """All largest interval schedules. At a tie take both branches."""
    blocks = []
    for group in pools(rows, part):
        g = sorted(group, key=lambda i: (tick(rows[i]), rows[i]["event"]))
        t = [tick(rows[i]) for i in g]
        n = len(g)
        nxt = [bisect_left(t, s+13) for s in t]
        size = [0]*(n+1)
        paths = [1]*(n+1)
        for k in reversed(range(n)):
            a, b = size[k+1], 1+size[nxt[k]]
            size[k] = max(a, b)
            paths[k] = (paths[k+1] if a >= b else 0)+(paths[nxt[k]] if b >= a else 0)
        greedy = thin(rows, g, wait=13)
        assert size[0] == len(greedy)
        blocks.append((g, nxt, size, paths))
    total = prod(v[3][0] for v in blocks)
    exact = total <= (20000 if train else 1000)
    print("schedules", "train" if train else "test", len(part),
          sum(v[2][0] for v in blocks), total, exact)

    def choice(block, rank):
        g, nxt, size, paths = block
        k = 0
        while k < len(g):
            skip = paths[k+1] if size[k+1] == size[k] else 0
            if rank < skip:
                k += 1
            else:
                rank -= skip
                yield g[k]
                k = nxt[k]
        assert rank == 0

    if exact:
        ranks = product(*(range(v[3][0]) for v in blocks))
    else:
        ranks = ([int(rng.integers(v[3][0])) for v in blocks]
                 for _ in range(2000 if train else 500))
    result = []
    for indices in ranks:
        use = sorted(chain.from_iterable(choice(b, i) for b, i in zip(blocks, indices, strict=True)))
        assert len(use) == sum(v[2][0] for v in blocks)
        result.append(use)
    if exact:
        assert len(set(map(tuple, result))) == len(result) == total
    return result


class Study:
    def __init__(self, data, checker):
        for path, digest in ((data, FILE), (checker, FIT)):
            if sha256(path.read_bytes()).hexdigest() != digest:
                raise ValueError(path.name)
        m = runpy.run_path(str(checker))
        self.fit = m["fit"]
        with data.open(encoding="utf-8-sig", newline="") as f:
            self.rows = rows = list(csv.DictReader(f))
        assert all(r["calibrated"] == "1" for r in rows)
        self.raw = np.array([[float(r[x]) for x in m["FEATURES"]] for r in rows])
        self.y = np.array([float(r["y"]) if r["y"] != "?" else np.nan for r in rows])
        self.cue = np.array([int(r["cue"]) for r in rows])
        self.g = np.array([r["group"] for r in rows])
        self.train, self.test = ([i for i, r in enumerate(rows) if r["split"] == s]
                                 for s in ("train", "test"))
        assert not set(self.g[self.train]) & set(self.g[self.test])
        self.repeated = {k for k, v in Counter(key(rows[i]) for i in self.train
                                               if self.y[i] == 1).items() if v > 1}

    def known(self, idx):
        return [i for i in idx if np.isfinite(self.y[i])]

    def label_counts(self, idx):
        levels = Counter((self.cue[i], self.rows[i]["y"]) for i in idx)
        return "/".join(str(levels[k, z]) for k in (1, 0) for z in ("1", "0", "?"))

    def duplicate(self, idx):
        hits = [key(self.rows[i]) for i in idx if self.y[i] == 1]
        return len(hits)-len(set(hits))

    def train_fit(self, idx):
        x = self.raw[idx]
        sd = x.std(axis=0)
        sd[sd < 1e-8] = 1
        design = np.column_stack((np.ones(len(self.y)), (self.raw-x.mean(axis=0))/sd, self.cue))
        losses = []
        for mat in (design[:, :-1], design):
            b = self.fit(mat[idx], self.y[idx])
            p = np.exp(-np.logaddexp(0, -(mat @ b)))
            losses.append((p-self.y)**2)
        return b[-1], np.array(losses)

    def weights(self, ids):
        count = Counter(self.g[ids])
        return np.array([1/(len(count)*count[self.g[i]]) for i in ids])

    def policy(self, name, a, b):
        tr, te = self.known(a), self.known(b)
        slope, losses = self.train_fit(tr)
        x, y = losses[:, te] @ self.weights(te)
        ok = all(len(set(self.cue[j])) == 2 for j in (tr, te))
        print("policy", name, self.label_counts(a), self.label_counts(b), self.duplicate(tr),
              len(tr), len(te), len(set(self.g[te])), ok,
              *(round(float(u), 10) for u in (slope, x, y, x-y)))
        if name == "original":
            assert (len(tr), len(te), self.duplicate(tr)) == (98, 19, 1)
            np.testing.assert_allclose([slope, x, y, x-y],
                                       [.07623858, .16899571, .16956210, -.00056639],
                                       rtol=0, atol=1e-7)

    def sensitivity(self):
        rng = np.random.default_rng(1152)
        tr, te = (disjoint(self.rows, self.known(p), rng, i == 0)
                  for i, p in enumerate((self.train, self.test)))
        flags = defaultdict(list)
        stats = Counter()
        for a in tr:
            slope, losses = self.train_fit(a)
            shared = [self.cue[i] for i in a if self.y[i] == 1 and key(self.rows[i]) in self.repeated]
            label = {(): "neither", (0,): "ordinary", (1,): "exposed"}.get(tuple(shared), "both")
            for b in te:
                ok = all(len(set(self.cue[j])) == 2 for j in (a, b))
                score = (losses[0, b]-losses[1, b]) @ self.weights(b)
                z = lambda x: "+" if x > 1e-12 else "-" if x < -1e-12 else "0"
                stats[ok, label, z(slope), z(score)] += 1
                flags[ok, label].append((slope, score))
        for k, values in sorted(flags.items()):
            arr = np.array(values)
            print("range", *k, len(arr), *np.round([*arr.min(axis=0), *arr.max(axis=0)], 9))
        for k, count in sorted(stats.items()):
            print("signs", *k, count)

    def run(self):
        self.policy("original", self.train, self.test)
        for label, options in [("first15", {}), ("first13", {"wait": 13}),
                               ("tie", {"ordinary": True}), ("reserve", {"reserve": True})]:
            a, b = [thin(self.rows, idx, **options) for idx in (self.train, self.test)]
            self.policy(label, a, b)
            if label == "first15":
                self.policy("train-only", a, self.test)
                self.policy("test-only", self.train, b)
                self.policy("omit-july6", [i for i in a if self.rows[i]["date"] != "2020-07-06"], b)
        self.sensitivity()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("decisions", type=Path)
    parser.add_argument("checker", type=Path)
    args = parser.parse_args()
    Study(args.decisions, args.checker).run()
