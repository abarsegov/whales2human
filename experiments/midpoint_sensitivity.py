"""c99487a1. python -I midpoint_sensitivity.py UPSTREAM/midpoint.py DIALOGUES.csv"""
from contextlib import redirect_stdout
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from io import StringIO
from itertools import product
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from midpoint_scalar import decision

SOURCE = "ce479d05205f925801ce70bac2c994ec65a6a5b5d724059e760fe1206472a16d"
SEED = 9101278
DRAWS = 2000
PROBS = (0., .25, .5, .75, 1.)
MODELS = ("history", "midpoint", "reverse", "repeat", "rotated")
GATES = ("positive", "reverse", "2ms", "repeat", "deletions", "sign", "rotation", "single", "lead", "noecho")


def read(source, csv):
    assert sha256(source.read_bytes().replace(b"\r\n", b"\n")).hexdigest() == SOURCE
    spec = spec_from_file_location("midpoint", source)
    mp = module_from_spec(spec)
    sys.modules[spec.name] = mp
    spec.loader.exec_module(mp)
    out = StringIO()
    with redirect_stdout(out):
        targets, train = mp.opportunities(list(mp.read_calls(csv)))
        scores, f = mp.evaluate(targets, train, False)
    assert len(targets) == 192 and len(scores) == 140 and sum(g.y is None for g in targets) == 48
    print("opportunities scored missing days REC seed draws", len(targets), len(scores), 48,
          len({g.b.day for g in scores}), len({g.b.rec for g in scores}), SEED, DRAWS)
    return mp, scores, f


def daily_masks(labels, subset):
    masks = np.stack([subset & (labels == d) for d in sorted(set(labels[subset]))])
    return masks/masks.sum(axis=1, keepdims=True)


class Panel:
    def __init__(self, mp, scores, f):
        self.y = np.array([g.y for g in scores], float)
        self.x = np.array([g.x for g in scores], float)
        self.bound = np.array([g.bound(0) for g in scores], float)
        self.day, self.d = np.unique([g.b.day for g in scores], return_inverse=True)
        rec, self.r = np.unique([g.b.rec for g in scores], return_inverse=True)
        self.rec = rec
        self.pred = np.array([[f[g].get(m, 0.) for g in scores] for m in MODELS])
        self.lead = np.array([.75*g.p-g.x >= 50000 for g in scores])
        self.subsets = [np.array(["rotated" in f[g] for g in scores]), np.array([g.single for g in scores]),
                        self.lead, np.array([not mp.echo(g) for g in scores])]
        self.w = daily_masks(self.d, np.ones_like(self.lead))
        self.sub = [daily_masks(self.d, u).mean(0) for u in self.subsets]
        self.signs = np.array(list(product((-1., 1.), repeat=len(self.day))))
        assert len(self.day) == 7 and len(self.y) >= 30 and min(map(sum, self.subsets[1:])) >= 10
        mae = (abs(self.pred[:4]-self.y)@self.w.T).mean(1)/1000
        np.testing.assert_array_equal(np.round(mae, 2), [20.81, 24.71, 23.31, 17.25])
        print("unmodified MAE ms", *np.round(mae, 6))
        print("day order", *self.day)
        print("counts", *np.bincount(self.d))
        print("rotation single lead noecho", *[int(sum(u)) for u in self.subsets])

    def plant(self, scenario):
        b, m, r = self.pred[:3]
        raw = {"add": self.y+(m-b), "contract": self.y+.25*(2*self.x-self.y),
               "lead": self.y+self.lead*(m-b), "reverse": self.y+(r-b)}[scenario]
        return np.clip(raw, self.bound, 500000), raw

    def score(self, y):
        assert y.ndim == 2 and np.all(np.isfinite(y))
        err = abs(y[:, None, :]-self.pred[None, :, :])/1000
        advantage = err[:, 0]-err[:, 1]
        daily = advantage@self.w.T
        gain = daily.mean(1)
        beats = lambda j: ((err[:, j]-err[:, 1])@self.w.T).mean(1) > 0
        deletions = daily.sum(1) > daily.max(1)
        sign = ((daily@self.signs.T) >= daily.sum(1)[:, None]-1e-10).mean(1)
        rotation = (err[:, 4]-err[:, 1])@self.sub[0] > 0
        gates = np.column_stack([gain > 0, beats(2), gain >= 2, beats(3), deletions,
                                 sign <= .05, rotation, *[advantage@w > 0 for w in self.sub[1:]]])
        retire = ~gates[:, :2].all(1)
        candidate = gates.all(1)
        labels = np.where(retire, "retire", np.where(candidate, "candidate", "inconclusive"))
        return labels, gain, gates, daily


def wilson(p, n):
    z = 1.959963984540054
    w = z*z/n
    center = (p+.5*w)/(1+w)
    half = z*np.sqrt((p*(1-p)+.25*w)/n)/(1+w)
    return max(center-half, 0.), min(center+half, 1.)


def verify(mp, scores, f, y, result, indices):
    for i in indices:
        label, gain = decision(mp, scores, f, y[i].tolist())
        assert label == result[0][i] and abs(gain-result[1][i]) < 1e-8, (i, label, gain)
    return len(indices)


def summarize(scenario, cluster, probability, result, y, panel, weights):
    label, gain, gates, daily = result
    assert abs(weights.sum()-1.) < 1e-12 and np.all(np.isfinite(gain))
    freq = [float(weights@(label == status)) for status in ("candidate", "retire", "inconclusive")]
    assert abs(sum(freq)-1.) < 1e-12
    moved = float(weights@(y != panel.y).sum(1))
    vals = [probability, moved, weights@gain, *freq]
    if cluster == "REC" and 0 < probability < 1:
        vals.extend([v for p in freq[:2] for v in wilson(p, DRAWS)])
    print(scenario, cluster, *np.round(vals, 6))
    if scenario == "add" and cluster == "REC" and probability in (.5, 1.):
        print("gate fractions", *np.round(weights@gates, 5))
        print("mean daily gain", *np.round(weights@daily, 5))
        print("daily positive fractions", *np.round(weights@(daily > 0), 5))
    return freq


def run(source, csv):
    np.seterr(all="raise")
    mp, scores, f = read(source, csv)
    panel = Panel(mp, scores, f)
    u = np.random.default_rng(SEED).random((DRAWS, len(panel.rec)))
    daymask = np.array(list(product((False, True), repeat=len(panel.day))))
    k = daymask.sum(1)
    print("gates", *GATES)
    print("mode cluster P mean-moved-count mean-gain-ms candidate retire inconclusive [Wilson-C-lo hi R-lo hi]")
    checks = 0
    forced = panel.pred[1:2]
    exact = panel.score(forced)
    checks += verify(mp, scores, f, forced, exact, [0])
    print("midpoint as outcome", exact[0][0], round(exact[1][0], 6))
    for name in ("add", "contract", "lead", "reverse"):
        applied, raw = panel.plant(name)
        print("if all exposed", name, "changed clipped", sum(applied != panel.y), sum(applied != raw))
        whole = np.where(daymask[:, panel.d], applied, panel.y)
        exact = panel.score(whole)
        if name == "add":
            checks += verify(mp, scores, f, whole, exact, range(128))
        else:
            checks += verify(mp, scores, f, whole, exact, [0, 11, 53, 86, 127])
        for p in PROBS:
            mask = (u < p)[:, panel.r] if 0 < p < 1 else np.full((1, len(scores)), p == 1)
            outcomes = np.where(mask, applied, panel.y)
            sim = panel.score(outcomes)
            checks += verify(mp, scores, f, outcomes, sim,
                             range(0, len(outcomes), 167))
            freq = summarize(name, "REC", p, sim, outcomes, panel, np.full(len(mask), 1./len(mask)))
            w = p**k*(1.-p)**(7-k)
            dated = summarize(name, "date", p, exact, whole, panel, w)
            if p == 0 or p == 1:
                np.testing.assert_allclose(freq, dated, rtol=0, atol=1e-12)
            if name == "add" and p == .5:
                print("candidate benchmark at .5", freq[0] >= .8)
    print("scalar matches", checks, "numerical failures", 0)


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]))
