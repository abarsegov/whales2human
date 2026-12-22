"""fd62a407. Same five arguments as midpoint_transfer.py."""
from contextlib import redirect_stdout
from io import StringIO
from itertools import product
from math import comb
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import midpoint_transfer as mt
from midpoint_sources import verify_sources

GATES = ("positive", "reverse", "2ms", "repeat", "omit", "sign", "rotation", "single", "lead", "echo")
NAMES = ["retire", "inconclusive", "candidate", "unsupported"]


def read(source, csv_file, roles, inventory, root):
    with redirect_stdout(StringIO()):
        mp, _, _ = mt.ms.read(source, csv_file)
        _, train = mp.opportunities(list(mp.read_calls(csv_file)))
        mp.DATES.update({d: ("S19A-" if d in mt.DAYS else "S04-")+d for d in mt.DAYS+mt.MAY})
        calls, _ = mt.mapped(mp, roles, inventory, root)
        targets, _ = mp.opportunities(calls)
        scores, f = mp.evaluate(targets, train, False)
    assert mt.verify(calls, train, targets, f) == 71 and len(scores) == 63
    counts = verify_sources(scores, roles, root)
    print("distinct role and time checks S19A S04", *counts)
    assert sum(counts) == 126
    return mp, scores, f


class Design:
    def __init__(self, mp, scores, f):
        self.mp, self.scores, self.f = mp, scores, f
        day = np.array([g.b.day for g in scores])
        self.days, self.d = np.unique(day, return_inverse=True)
        self.recs, self.r = np.unique([g.b.rec for g in scores], return_inverse=True)
        self.y = np.array([g.y for g in scores], float)
        m = self.m = np.array([f[g]["midpoint"] for g in scores])
        self.on = np.array([g.bound(g.y+f[g]["midpoint"]-f[g]["history"]) for g in scores])
        src = np.stack([self.y, self.on], axis=1)
        def delta(name):
            a = np.array([f[g].get(name, 0.) for g in scores])
            return (np.abs(src-a[:, None])-np.abs(src-m[:, None]))/1000

        def weights(mask):
            # Date strata present within the comparison only.
            idx, counts = np.unique(day[mask], return_counts=True)
            return np.array([(mask & (day == k))/count for k, count in zip(idx, counts)])

        both = np.ones(len(scores), bool)
        W = weights(both)
        self.signs = np.array(list(product((-1., 1.), repeat=len(self.days))))
        self.nd = len(W)
        base = delta("history")
        self.diffs = [w[:, None]*base for w in W]
        for name in ("reverse", "repeat", "rotated", "single", "lead", "noecho"):
            mask = {"rotated": np.array(["rotated" in f[g] for g in scores]),
                    "single": np.array([g.single for g in scores]),
                    "lead": np.array([.75*g.p-g.x >= 50000 for g in scores]),
                    "noecho": np.array([not mp.echo(g) for g in scores])}.get(name, both)
            valid = mask.sum() >= (10 if name in ("single", "lead", "noecho") else 1)
            value = delta(name) if name in ("reverse", "repeat", "rotated") else base
            self.diffs.append(weights(mask).mean(0)[:, None]*value if valid else np.zeros_like(base))
        self.diffs = np.array(self.diffs)
        self.checks = 0

    def calc(self, assignment, index):
        # Each entry of every loss contrast has two values. Sum by switched cluster.
        off = self.diffs[:, :, 0].sum(axis=1)
        slope = self.diffs[:, :, 1]-self.diffs[:, :, 0]
        group = np.eye(assignment.shape[1])[index]
        v = off + assignment@(slope@group).T
        assert np.all(np.isfinite(v))
        bydate = v[:, :self.nd]
        gain = bydate.mean(1)
        reverse, repeat, rot, single, lead, echo = v[:, self.nd:].T
        loo = bydate.sum(1)-bydate.max(1)
        tail = np.mean(bydate@self.signs.T >= bydate.sum(1)[:, None]-1e-10, axis=1)
        gates = np.column_stack((gain > 0, reverse > 0, gain >= 2, repeat > 0, loo > 0,
                                 tail <= .05, rot > 0, single > 0, lead > 0, echo > 0))
        code = np.where(~gates[:, :2].all(1), 0, np.where(gates.all(1), 2, 1))
        if len(self.scores) < 30 or self.nd < 4:
            code.fill(3)
        return code, gates, gain

    def verify(self, mask, code, gain):
        y = np.where(mask, self.on, self.y)
        name, val = mt.decision(self.mp, self.scores, self.f, y.tolist())
        assert abs(val-gain) < 1e-8
        assert (len(y) < 30 or self.nd < 4) if code == 3 else NAMES[code] == name
        self.checks += 1


def enumerate_exposure(panel, label, index, n):
    counts = np.zeros((n+1, 4), np.int64)
    passing = np.zeros(len(GATES), np.int64)
    moved = 1000
    for start in range(0, 2**n, 4096):
        nums = np.arange(start, min(2**n, start+4096))
        switches = (nums[:, None] >> np.arange(n)) & 1
        k = switches.sum(1)
        code, gates, gain = panel.calc(switches, index)
        passing += gates.sum(0)
        np.add.at(counts, (k, code), 1)
        winners = np.flatnonzero(code == 2)
        if len(winners):
            moved = min(moved, int((switches[winners][:, index]*(panel.on != panel.y)).sum(1).min()))
        verify = (nums % 4093 == 0) | (nums == 2**n-1) | (n == 8)
        for j in np.flatnonzero(verify):
            panel.verify(switches[j, index], code[j], gain[j])
        if start == 0:
            assert code[0] == 0 and round(gain[0], 5) == -4.04619
        if nums[-1] == 2**n-1:
            assert code[-1] == 2 and round(gain[-1], 5) == 2.38597
            print(label, "full plant gain", round(gain[-1], 6), "gates", *gates[-1].astype(int))
    np.testing.assert_array_equal(counts.sum(1), [comb(n, j) for j in range(n+1)])
    print(label, "gates passed at 0.5", *passing)
    print(label, "minimum responding groups / moved rows", np.flatnonzero(counts[:, 2])[0], moved)
    print(label, "responding", *NAMES)
    for k, row in enumerate(counts):
        print(label, k, *row)
    for p in (0., .25, .5, .75, 1.):
        w = np.array([p**k*(1-p)**(n-k) for k in range(n+1)])
        freq = w@counts
        assert abs(sum(freq)-1) < 1e-12
        print(label, "probability", p, *np.round(freq, 8))
    return counts[:, 2].sum()/2**n


def run(*args):
    np.seterr(all="raise")
    mp, scores, f = read(*args)
    main = Design(mp, scores, f)
    assert main.nd == 8 and len(main.recs) == 18
    print("decision checks", *GATES)
    half = enumerate_exposure(main, "REC", main.r, 18)
    enumerate_exposure(main, "day", main.d, 8)
    print("delete REC rows-left actual status gain full status gain failed-full-gates")
    labels, gains = [], []
    checks = main.checks
    for rec in main.recs:
        group = [g for g in scores if g.b.rec != rec]
        panel = Design(mp, group, f)
        mask = np.array([[0], [1]])
        ix = np.zeros(len(group), int)
        code, gates, delta = panel.calc(mask, ix)
        for i in (0, 1):
            panel.verify(mask[i, ix], code[i], delta[i])
        failures = [key for key, flag in zip(GATES, gates[1]) if not flag]
        print("delete", rec, len(group), NAMES[code[0]], round(delta[0], 5),
              NAMES[code[1]], round(delta[1], 5), ",".join(failures) or "-")
        checks += panel.checks
        labels.append(code)
        gains.append(delta)
    for name, codes, delta in zip(("recorded", "full"), np.array(labels).T, np.array(gains).T):
        print(name, "omission decisions", *np.bincount(codes, minlength=4),
              "gain range", round(min(delta), 6), round(max(delta), 6))
    print("scalar checks", checks, "robust", bool(half >= .80 and np.all(np.array(labels)[:, 1] == 2)))


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
