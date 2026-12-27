"""OTV-02. Reuse each date's original coefficients on additional deployments."""
import sys
from fractions import Fraction as F

import onset_transfer as roster
import numpy as np

LABELS = "zero recent typical actual minute minute_actual minute_phase short_phase"


def features(d, sensor, med, lag=None):
    import onset_memory as ome
    lag = d.lag if lag is None else lag
    bank = d.bank[:, sensor]
    recent = bank[:, :3]
    pair = ome.templates(d, lag, sensor)
    typical = ome.templates(d, med, sensor)
    phase = ome.project(bank, lag, d.rate)
    elapsed = lag/d.rate[:, None]
    centres = np.array([-3, -8, -13])
    index = np.argmin(abs(3-elapsed[:, :, None]-centres), axis=2)
    short_phase = recent[np.arange(len(recent))[:, None], index]*np.exp(-2j*np.pi*elapsed/5)[:, :, None]
    return (recent, np.concatenate([recent, typical], axis=1),
            np.concatenate([recent, pair], axis=1), bank, np.concatenate([bank, pair], axis=1),
            np.concatenate([bank, phase], axis=1), np.concatenate([recent, short_phase], axis=1))


def coefficients(x, y, w):
    # Sum over rows and project each sensor axis onto the same complex coefficients.
    k = x.shape[1]
    lhs = np.einsum("njk,nlk,n->jl", x.conj(), x, w)
    rhs = np.einsum("njk,nk,n->j", x.conj(), y, w)
    return np.linalg.solve(lhs+.03*np.eye(k), rhs)


def apply(x, coef):
    return np.einsum("nkj,k->nj", x, coef)


def subset(d, choose):
    import onset_memory as ome
    return ome.Panel(d.day[choose], d.group[choose], d.dates, d.rate[choose], d.lag[choose],
                     d.bank[choose], [d.templates[j] for j in np.flatnonzero(choose)], d.y[choose])


def target(d, sensor, planted):
    import onset_memory as ome
    return ome.templates(d, d.lag, sensor).mean(axis=1) if planted else d.y[:, sensor]


class Transfer:
    def __init__(self, archive, extra, sensor, planted=False, verify_parent=False):
        import ome_forecast as prev
        import oor_forecast as fc
        self.test, self.sensor, self.parts = extra, sensor, []
        self.y = target(extra, sensor, planted)
        old = prev.Study(archive)
        if verify_parent:
            current = old.weights@old.score(sensor)
            expected = ((1., 1.0135843, 1.0231426, .9545845, 1.1112508, 1.0491643, 1.0149277),
                        (1., 1.0014361, 1.0212248, .9613118, 1.0924769, 1.0363693, 1.0348174))
            assert max(abs(current-expected[sensor])) < 1e-7
        for train, org_test, w, typical in old.folds:
            date = archive.day[org_test][0]
            test = extra.day == date
            if not test.any():
                continue
            assert archive.day[train].max() < date
            assert set(archive.group[train]).isdisjoint(extra.group[test])
            original = subset(archive, train)
            new = subset(extra, test)
            fit = features(original, sensor, typical[train])
            response = target(original, sensor, planted)
            coefs = [coefficients(x, response, w) for x in fit]
            # Convert training medians in seconds using the rate of the new recorder.
            seconds, _ = prev.medians(archive, train, w)
            med = np.array([[int(m*10+F(1, 2)) for m in seconds]]*len(new.day))
            assert np.all(new.rate == 10)
            if verify_parent:
                for x, coef, trial in zip(fit, coefs, features(new, sensor, med)):
                    ref = fc.predict(x, response, w, trial)
                    assert np.max(abs(apply(trial, coef)-ref)) < 1e-9
            self.parts.append((test, new, med, coefs))
        assert np.all(np.sum([part[0] for part in self.parts], axis=0) == 1)

    def score(self, lag=None, rotate=None):
        loss = np.full((len(self.y), 8), np.nan)
        for ix, d, med, coef in self.parts:
            inputs = features(d, self.sensor, med, None if lag is None else lag[ix])
            y = self.y[ix] if rotate is None else self.y[ix]@rotate
            loss[ix, 0] = np.sum(abs(y)**2, axis=1)
            for j, (x, c) in enumerate(zip(inputs, coef), 1):
                if rotate is not None:
                    x = x@rotate
                loss[ix, j] = np.sum(abs(y-apply(x, c))**2, axis=1)
        assert np.isfinite(loss).all()
        return loss


def prepare(root, folder):
    rows, flags = roster.load(root, folder)
    import onset_memory as ome
    extra, tags = roster.panel(rows)
    archive = ome.load(root, folder)
    assert len(archive.day) == 500
    return archive, extra, tags, flags


def average(d, losses, select=None):
    from oor_forecast import weights
    if select is None:
        select = np.ones(len(d.day), bool)
    return weights(d.day[select], d.group[select])@losses[select]


def gain(v, column=3):
    return 100*(1-v[column]/v[2])


def show(name, n, row):
    print(name, n, *(f"{x:.7f}" for x in row), f"{gain(row):+.5f}")


def report(archive, d, tags, flags):
    print("part n", LABELS, "vs_typical_pct")
    gates = []
    for s, name in enumerate("AM"):
        engine = Transfer(archive, d, s, verify_parent=True)
        losses = engine.score()
        main = average(d, losses)
        show(name, len(tags), main)
        show(name+"_row", len(tags), losses.mean(axis=0))
        for tag in sorted(set(tags)):
            ix = tags == tag
            show(name+"_"+tag, ix.sum(), average(d, losses, ix))
        checks = []
        for g in sorted(set(d.group)):
            ix = d.group == g
            one = average(d, losses, ix)
            out = average(d, losses, ~ix)
            show(name+"_group_"+str(g), ix.sum(), one)
            show(name+"_omit_"+str(g), sum(~ix), out)
            checks.append(min(gain(one), gain(out)) > 0)
        if s == 0:
            gates.append(gain(main) >= 1 and main[3] < min(main[0], main[1], main[7])
                         and all(checks) and gain(losses.mean(axis=0)) > 0)
        else:
            gates.append(gain(main) > 0)
    print("acceleration_gate magnetic_gate", *gates)
    print("PASS OME scores, original training only, linked groups excluded, two solvers")


if __name__ == "__main__":
    assert __debug__
    report(*prepare(*sys.argv[1:]))
