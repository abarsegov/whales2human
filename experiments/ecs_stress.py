"""ECS-03. Test information timing, shared clicks, day dependence and sensitivity."""
from fractions import Fraction as F
from random import Random
import sys

import numpy as np

from early_second import CUT, DAYS, Row, panel, trials
from ecs_forecast import Design, cue


def boundary_tests():
    def r(t, role, *marks, rec="r"):
        return Row(F(t), role, rec, (F(t), *map(F, marks)))

    anchor = r("0", 0, ".2", ".43")
    # The later pulse of the earlier series sits exactly 2 ms before click two.
    past = r("-1", 1, ".198", ".6")
    xs = [past, anchor, r(".35", 0), r(".5", 1)]
    case = trials("061b", xs, True)[1][0]
    empty = trials("061b", [past, anchor], True)[1][0]
    assert case.y == 1 and empty.y == 0 and case.gap == CUT and case.shared
    assert case._replace(y=0) == empty
    assert cue([case], clean=True)[0, 0] == 0 and cue([case])[0, 0] == 1
    assert trials("061b", [anchor, r(".2", -1)], True) == (1, [])
    assert trials("061b", [anchor, r("0", 1)], True) == (0, [])
    assert not trials("061b", [anchor, r(".5", 1, rec="other")])[1][0].y
    assert not trials("061b", [anchor, r(".50001", 1)])[1][0].y
    assert trials("061b", [anchor, r(".20001", 1)])[1][0].y
    assert trials("061b", [r("0", 0, ".20001")])[1][0].gap == 0


def score(label, cases, model, extra):
    stats = model.gains(extra, verify=True)
    keys = ("S19A", "May20", "May23")
    values = [stats[k] for k in keys]
    table = ["%d/%d" % (int(extra[idx, 0].sum()), idx.sum()) for idx in
             (model.dev, model.groups == "May20", model.groups == "May23")]
    assert len(cases) == len(model.y)
    print(label, *table, *("%.9f" % x for x in values), min(values) > 0)
    return values


def report(path, root):
    boundary_tests()
    cases, _ = panel(path, root)
    d = Design(cases)
    x = cue(cases)
    print("scenario cue_n/total by S19A May20 May23 and Brier gains in same order, positive_all")
    obs = score("original", cases, d, x)[0]
    score("withhold_100ms", cases, d, cue(cases, limit=F(1, 10)))
    score("censor_shared", cases, d, cue(cases, clean=True))
    for tag in ("061b", "140b"):
        fewer = [r for r in cases if r.tag != tag]
        score("omit_"+tag, fewer, Design(fewer), cue(fewer))

    constant = d.gains(np.ones_like(x), True)
    assert max(abs(g) for g in constant.values()) < 1e-10
    print("constant max absolute gain < 1e-10")
    planted = Design(cases, x[:, 0]).gains(x, True)
    print("plant S19A", "%.9f" % planted["S19A"], "passes", planted["S19A"] >= .02)
    rng = Random(7372005)
    days = [np.flatnonzero(d.tags == tag) for tag in DAYS]
    assert sum(map(len, days)) == int(d.dev.sum())
    gains = []
    for _ in range(199):
        displaced = x.copy()
        for idx in days:
            if len(idx) > 1:
                displaced[idx] = np.roll(x[idx], rng.randrange(1, len(idx)), axis=0)
        gains.append(d.gains(displaced)["S19A"])
    wins = sum(obs > g for g in gains)
    print("wins at_least_as_good minimum median maximum passes", wins, len(gains)-wins,
          *("%.9f" % val for val in (min(gains), np.median(gains), max(gains))), wins >= 195)
    print("PASS cutoff and outcome boundaries, constant control and solver checks")


if __name__ == "__main__":
    report(*sys.argv[1:])
