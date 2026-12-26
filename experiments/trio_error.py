"""Shared-depth sensitivity for #3352. Reads the private CSV from trio_closure.py."""
import argparse
import itertools
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from trio_closure import get_data, labels

M = 1000000  # avoid tie drift in the 10 m comparison


def chain_bounds(intervals, values):
    """Optimize additive objectives for both outcomes on a chain of real intervals."""
    n = len(intervals)
    a = np.asarray(intervals, dtype=np.int64) + np.arange(n)[:, None] * (10*M)
    # Ranks leave n spare positions per open cell. Every possible weak order
    # can be realized with at most n such positions per cell.
    slots = np.searchsorted(np.unique(a), a) * (n+1)
    last = np.arange(slots[0, 0], slots[0, 1]+1)
    costs = np.zeros((len(last), values.shape[-1]*2))
    for (low, high), v in zip(slots[1:], values):
        now = np.arange(low, high+1)
        bigger = np.maximum.accumulate(costs[::-1], axis=0)[::-1]
        smaller = np.maximum.accumulate(costs, axis=0)
        j = np.searchsorted(last, now)
        yes = bigger[np.minimum(j, len(last)-1)] + np.r_[v[1], -v[1]]
        no = smaller[np.maximum(0, j-1)] + np.r_[v[0], -v[0]]
        yes[j == len(last)] = -np.inf
        no[j == 0] = -np.inf
        costs = np.maximum(yes, no)
        last = now
    high, neg_low = np.split(costs.max(axis=0), 2)
    return np.stack([-neg_low, high], axis=1)


def toy():
    rng = np.random.default_rng(3352)
    for _ in range(100):
        # In shifted coordinates all interval ends are small integers.
        ij = np.sort(rng.integers(0, 4, (4, 2)), axis=1)
        a = (ij + np.arange(3, -1, -1)[:, None]*10)*M
        costs = rng.integers(-6, 7, size=(3, 2, 4))
        paths = np.array(list(itertools.product(*(range(l*5, r*5+1) for l, r in ij))))
        y = np.diff(paths, axis=1) <= 0
        best = costs[np.arange(3), y.astype(int)].sum(axis=1)
        assert np.array_equal(chain_bounds(a, costs),
                              np.stack([best.min(axis=0), best.max(axis=0)], axis=1))
    print("short chains checked exhaustively", 100)


class Audit:
    def __init__(self, args):
        sys.path.insert(0, str(args.source.resolve()))
        from third_clock import plot_reader
        at = plot_reader(args.pdf)
        vec, pair = get_data(args.csv)
        t = vec("t").astype(np.int64)
        f, self.old, self.already = vec("flag"), vec("original"), vec("already").astype(bool)
        self.sub = [np.ones(len(t), bool), self.already, ~self.already]
        self.b, self.c = pair("b"), pair("c")
        self.z = np.array([[at(v, 0), at(v+1200, 0)] for v in t])
        assert np.isfinite(self.z).all() and len(t) == len(set(t)) == 232
        measured = np.isfinite(self.c)
        print("plot vs pressure max error", round(np.max(abs(self.z-self.c)[measured]), 6))
        y = labels(self.b, self.z)
        assert y.sum() == 116 and (y != self.old).sum() == 11
        base = .25+.5*vec("projected")
        block = t//6000
        local = np.array([f[block == k].mean() for k in block])
        sq = (base-y)**2
        inc = (base+.05-y)**2-sq
        losses = [a.mean() for a in (sq, sq+f*inc, sq+local*inc)]
        print("nominal plot losses", *np.round(losses, 8))
        assert np.max(abs(np.array(losses)-[.116379, .115571, .115047])) <= 1e-6
        def outcomes(y):
            d = .1*(y-base)-.0025
            raw = np.stack([np.full(len(t), y), self.old != y, f*d, (f-local)*d], axis=1)
            return np.concatenate([raw*k[:, None] for k in self.sub], axis=1)
        self.obj = np.stack([outcomes(y) for y in [0, 1]], axis=1)
        index = {v: k for k, v in enumerate(t)}
        self.chains = []
        for v in t:
            if v-1200 in index:
                continue
            chain = []
            while v in index:
                chain.append(index[v])
                v += 1200
            self.chains.append(np.array(chain))
        assert sum(map(len, self.chains)) == len(t)
        print("chain lengths", *map(len, self.chains))

    def score(self, model, cm):
        fixed = np.isfinite(self.c) & (model == "mixed")
        delta = np.rint((self.b-np.where(fixed, self.c, self.z))*M).astype(np.int64)
        e = np.where(fixed, 0, cm*(M//100)) * (2 if model == "both" else 1)
        lo, hi = np.maximum(0, abs(delta)-e), abs(delta)+e
        result = np.zeros((12, 2))
        for ids in self.chains:
            for a in (lo, hi):
                assert np.array_equal(a[ids[1:], 0], a[ids[:-1], 1])
            slots = np.array([np.r_[x[ids, 0], x[ids[-1], 1]] for x in (lo, hi)]).T
            result += chain_bounds(slots, self.obj[ids])
        # Separate row relaxation must enclose the shared-endpoint solutions.
        y0 = (lo[:, 0]-hi[:, 1] >= 10*M).astype(int)
        y1 = (hi[:, 0]-lo[:, 1] >= 10*M).astype(int)
        ar = np.arange(len(lo))
        l, h = self.obj[ar, y0], self.obj[ar, y1]
        assert (np.minimum(l, h).sum(axis=0) <= result[:, 0]+1e-9).all()
        assert (np.maximum(l, h).sum(axis=0) >= result[:, 1]-1e-9).all()
        result = result.reshape(3, 4, 2)
        for mask, row in zip(self.sub, result):
            row[2:] /= mask.sum()
        return result

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=["fixed", "radius"])
    p.add_argument("csv", type=Path)
    p.add_argument("source", type=Path, help="experiments directory of #3352 at b9babe0899")
    p.add_argument("pdf", type=Path)
    args = p.parse_args()
    toy()
    audit = Audit(args)
    for model in ("mixed", "plot", "both"):
        if args.mode == "fixed":
            print("model cm group closures_lo hi changes_lo hi motion_lo hi local_lo hi")
            for r in (0, 110, 200):
                for label, row in zip(("all", "already", "other"), audit.score(model, r)):
                    print(model, r, label, *row[:2].ravel().astype(int),
                          *(f"{x:.8f}" for x in row[2:].ravel()))
        else:
            cache = {}
            def gain(cm, group, score, side, sign):
                if cm not in cache:
                    cache[cm] = audit.score(model, cm)
                return sign*cache[cm][group, score, side]
            for name, key in [("lose_motion", (0, 2, 0, -1)),
                              ("win_local", (0, 3, 1, 1)),
                              ("win_other_motion", (2, 2, 1, 1))]:
                left, right = -1, 1001
                while left+1 < right:
                    mid = (left+right)//2
                    if gain(mid, *key) >= -1e-12:
                        right = mid
                    else:
                        left = mid
                print(model, name, "first_cm", right if right <= 1000 else ">1000",
                      "cue_gain_before_at", *[f"{gain(i,*key)*key[-1]:.9f}"
                                             for i in (left, right) if 0 <= i <= 1000])


if __name__ == "__main__":
    main()
