"""OME-02. Compare the actual lags with a common minute and training-only clocks."""
import math
import sys
from collections import Counter
from fractions import Fraction as F

import onset_memory as base
import numpy as np

LABELS = ("zero", "recent", "median", "actual", "minute", "minute_actual", "minute_phase")


def medians(d, train, weights):
    # Rational weights avoid a rounding decision at exactly 50 percent.
    triples = list(zip(d.day[train], d.group[train]))
    counts = Counter(triples)
    dates = Counter(g for _, g in counts)
    w = [F(1, len(dates)*dates[g]*counts[(a, g)]) for a, g in triples]
    assert sum(w) == 1 and np.max(abs(np.array(w, dtype=float)-weights)) < 1e-12
    result = []
    for lag in d.lag[train].T:
        values = [F(int(t))/F(float(f)) for t, f in zip(lag, d.rate[train])]
        mass = F(0)
        for v, weight in sorted(zip(values, w)):
            mass += weight
            if mass >= F(1, 2):
                result.append(v)
                break
    ticks = np.array([[math.floor(m*F(float(r))+F(1, 2)) for m in result] for r in d.rate])
    return result, ticks


class Study:
    def __init__(self, d, verbose=False):
        import oor_forecast as fc
        self.fc, self.d = fc, d
        self.held = np.isin(d.day, d.dates)
        self.folds = []
        hits = np.zeros(3, dtype=int)
        if verbose:
            print("day train_n median_first_s median_last_s")
        for a in d.dates:
            test = d.day == a
            train = (d.day < a) & (d.group != d.group[test][0])
            assert not set(d.group[train]).intersection(d.group[test])
            assert train.sum() >= 20 and test.any()
            w = fc.weights(d.day[train], d.group[train])
            seconds, lag = medians(d, train, w)
            same = lag[test] == d.lag[test]
            hits += np.r_[same.sum(axis=0), same.all(axis=1).sum()]
            self.folds.append((train, test, w, lag))
            if verbose:
                print(a, train.sum(), *(f"{float(v):.3f}" for v in seconds))
        if verbose:
            print("equal_ticks first last both", *hits, "of", self.held.sum())
        self.weights = fc.weights(d.day[self.held], d.group[self.held])

    def score(self, sensor, y=None):
        d = self.d
        if y is None:
            y = d.y[:, sensor]
        z = d.bank[:, sensor]
        pair = base.templates(d, d.lag, sensor)
        phase = base.project(z, d.lag, d.rate)
        recent = z[:, :3]
        losses = np.full((len(y), len(LABELS)), np.nan)
        for train, test, w, lag in self.folds:
            median = base.templates(d, lag, sensor)
            features = [recent, np.concatenate([recent, median], axis=1),
                        np.concatenate([recent, pair], axis=1), z,
                        np.concatenate([z, pair], axis=1), np.concatenate([z, phase], axis=1)]
            losses[test, 0] = np.sum(abs(y[test])**2, axis=1)
            for j, x in enumerate(features, 1):
                pred = self.fc.predict(x[train], y[train], w, x[test])
                losses[test, j] = np.sum(abs(pred-y[test])**2, axis=1)
        assert np.array_equal(np.isfinite(losses).all(axis=1), self.held)
        return losses[self.held]

    def average(self, losses, selected):
        weight = self.weights[selected]
        return (weight/weight.sum())@losses[selected]


def gains(row):
    return 100*(1-row[[5, 3]]/row[[4, 2]])


def show(name, n, row):
    print(name, n, *(f"{v:.7f}" for v in row), *(f"{v:+.5f}" for v in gains(row)))


def report(d):
    study = Study(d, True)
    print("part n", *LABELS, "primary_pct vs_median_pct")
    group = d.group[study.held]
    gates = []
    for s, label in enumerate("AM"):
        losses = study.score(s)
        main = study.weights@losses
        show(label, len(group), main)
        show(label+"_row", len(group), losses.mean(axis=0))
        wins = positive = 0
        for g in np.unique(group):
            choose = group == g
            block = study.average(losses, choose)
            omit = study.average(losses, ~choose)
            show(label+"_group_"+str(g), choose.sum(), block)
            show(label+"_omit_"+str(g), (~choose).sum(), omit)
            wins += int(gains(block)[0] > 0)
            positive += int(gains(omit)[0] > 0)
        print(label, "primary wins groups omissions", wins, positive)
        if s == 0:
            gates.append(len(group) >= .95*477 and min(gains(main)) >= 1
                         and wins >= 4 and positive == 5 and main[5] < min(main[0], main[1], main[3])
                         and gains(losses.mean(axis=0))[0] > 0)
        else:
            gates.append(gains(main)[0] > 0)
    print("primary_gate magnetic_gate", *gates)
    print("PASS matched prefix, training-only medians, complex ridge and augmented fits")


if __name__ == "__main__":
    assert __debug__
    report(base.load(*sys.argv[1:]))
