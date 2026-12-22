"""Pulse measurement sensitivity, see other-audio-plan.md. No audio is redistributed."""
from collections import Counter
import csv
from fractions import Fraction
from hashlib import file_digest
from importlib.util import module_from_spec, spec_from_file_location
from math import exp
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import root

SCRIPT = "f15c996d2312708a1971f444062ca0b27287e66d91107732f7181d951daf30bb"
VALUES = "b537b98a1009eb56bc69828e6bec035d179b60fc515ffa8ea6147a5cc8025905"
DAY = "2015-03-02"


def check(path, sha):
    with path.open("rb") as f:
        assert file_digest(f, "sha256").hexdigest() == sha, path.name


def values(file, rows):
    check(file, VALUES)
    by_line = {r["line"]: r for r in rows}
    with file.open(encoding="utf-8-sig", newline="") as f:
        table = list(csv.DictReader(f))
    assert len(table) == 218 and {int(r["line"]) for r in table} == set(range(2, 220))
    assert {int(r["clip"]) for r in table} == set(range(1204, 1423))-{1390}
    groups = {k: {} for k in ("table", "large", "confident", "paired")}
    for r in table:
        i = int(r["line"])
        row = by_line[i]
        assert row["tag"] == "sw061b"
        if row["focal"] != 0 or not r["ipi"] or row["ipi"] is None:
            continue
        z = Fraction(r["ipi"])
        assert z > 0
        groups["paired"][i] = z
        if abs(z-row["ipi"]) > Fraction(1, 4):
            groups["large"][i] = z
        if r["conf"] == "confident":
            groups["confident"][i] = z
    assert [len(v) for v in groups.values()] == [0, 29, 59, 99]
    return groups


class Conditional:
    """Use event-centred feature differences. Each segment is one risk set."""

    def __init__(self, events):
        x, weights, group, starts, days = [], [], [], [], []
        for j, (day, pool, actual) in enumerate(events):
            starts.append(len(x))
            days.append(day)
            for row, n in pool.items():
                x.append([f-g for f, g in zip(row, actual, strict=True)])
                weights.append(n)
                group.append(j)
        self.x = np.asarray(x)
        self.start = np.asarray(starts)
        self.group = np.asarray(group)
        self.logw = np.log(weights)
        self.day = np.array(days)

    def fit(self, omit=None, restricted=False):
        x = np.delete(self.x, 1, axis=1) if restricted else self.x
        included = (self.day != omit)[self.group]

        def weights(b):
            z = self.logw + x @ b
            high = np.maximum.reduceat(z, self.start)
            w = np.exp(z-high[self.group])
            sums = np.add.reduceat(w, self.start)
            return w/sums[self.group], high+np.log(sums)

        def equation(b):
            return b + x.T @ (weights(b)[0]*included)

        b = root(equation, np.zeros(x.shape[1]), tol=1e-10).x
        assert np.max(abs(equation(b))) < 1e-7
        return b, weights(b)[1]

    def evaluate(self, gain):
        coef, _ = self.fit()
        leave, gains = {}, {}
        for day in sorted(set(self.day)):
            b, costs = self.fit(day)
            leave[day] = b[1]
            if gain:
                _, ref = self.fit(day, True)
                ix = self.day == day
                gains[day] = (int(ix.sum()), float((ref-costs)[ix].mean()))
        se = np.sqrt(len(leave)-1)*np.std(list(leave.values()))
        return coef, se, leave, gains


def main(script, modules, data, file):
    check(script, SCRIPT)
    spec = spec_from_file_location("other_shortage", script)
    os = module_from_spec(spec)
    spec.loader.exec_module(os)
    jc = os.parent(modules)
    assert jc.LAM == 1 and jc.NEAR == Fraction(1, 10)
    rows = jc.load(data, jc.manifest())
    dates = jc.tag_dates(rows)
    flags = jc.flag_duplicates(rows, dates)
    groups = values(file, rows)
    signatures = jc.signatures(rows, flags)
    original = jc.ipi_classes(rows, signatures)
    ok, ref = os.gate(jc, os.cohorts(jc, rows, flags), dates, flags)
    assert ok
    base = {}
    switched = None

    def study(name, mapping, censor=False, single=False):
        nonlocal switched
        changes = [dict(r, ipi=mapping[r["line"]]) if r["line"] in mapping else r for r in rows]
        assert jc.signatures(changes, flags) == signatures
        cls = jc.ipi_classes(changes, signatures)
        flips = {i for i in original if (cls[i] == "far") != (original[i] == "far")}
        assert flips <= set(mapping)
        roles = os.cohorts(jc, changes, flags)["far"]
        if name == "exclude":
            assert not mapping
            roles = jc.without(roles, groups["paired"])
        if name == "paired" and not censor:
            switched = sorted(flips)
        if name != "exclude":
            for r in roles:
                i = r["line"]
                if i in original:
                    assert (r["focal"] == 0) == (cls[i] == "far")
        p = os.prepare(jc, roles, dates, flags, cutting=censor)
        events = p["D"]
        if name == "table":
            base[censor] = [e for e in events if e[0] != DAY]
            if not censor:
                assert events == ref["D"]
        assert [e for e in events if e[0] != DAY] == base[censor]
        coef, se, left, gain = Conditional(events).evaluate(not single)
        assert len(left) == 12
        ci = os.limits(coef[1], se)
        if single:
            return ci
        mean = sum(n*g for n, g in gain.values())/len(events)
        if not censor and name in ("table", "large"):
            beta, err, leave = os.estimate(jc, events, jc.FULL)
            overall, each = jc.heldout(events, jc.FULL, os.WITHOUT_C)
            np.testing.assert_allclose(coef, jc.fit(events, jc.FULL), rtol=0, atol=1e-7)
            np.testing.assert_allclose([beta, err, overall], [coef[1], se, mean], rtol=0, atol=1e-7)
            for day in leave:
                np.testing.assert_allclose([leave[day], *each[day]], [left[day], *gain[day]], rtol=0, atol=1e-7)
        n = len(events)
        o, expected = os.observed(events), os.e_own(events)
        if name == "table":
            if not censor:
                assert (len(p["ivs"]), n, o, gain[DAY][0]) == (1106, 957, 93, 523)
                np.testing.assert_allclose([expected, *ci, mean, exp(left[DAY])],
                                           [140.370065, .632637, .392394, 1.019968, .002289, .493660],
                                           atol=5.1e-7, rtol=0)
            else:
                assert (n, o) == (816, 79)
                np.testing.assert_allclose(ci, [.711983, .405935, 1.248769], atol=5.1e-7, rtol=0)
        entered = sum(cls[i] == "far" for i in flips)
        lost = (sum(original[i] == "far" for i in groups["paired"]) if name == "exclude"
                else len(flips)-entered)
        print("cut" if censor else "main", name, "in/out", entered, lost,
              "silences/starts", len(p["ivs"]), n, "O", o, "E", round(expected, 6),
              "HR/limits", np.round(ci, 6), "gain", round(mean, 7), "March 2", gain[DAY][0],
              round(gain[DAY][1], 7), "omit HR", round(exp(left[DAY]), 6), flush=True)

    for name, mapping in groups.items():
        study(name, mapping)
    study("exclude", {})
    for name in ("table", "paired"):
        study(name, groups[name], True)
    print("switches", len(switched), flush=True)
    for reverse in (False, True):
        results = []
        for i in switched:
            sub = dict(groups["paired"]) if reverse else {}
            if reverse:
                del sub[i]
            else:
                sub[i] = groups["paired"][i]
            results.append(study("switch", sub, single=True))
        if results:
            v = np.array(results)
            print("reverse" if reverse else "forward", len(v), "min", v.min(0),
                  "max", v.max(0), "upper below 1", int((v[:, 2] < 1).sum()))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
