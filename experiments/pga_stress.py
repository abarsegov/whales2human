"""PGA-03. Prespecified omissions, mixed mask, rare loss and one unreadable review."""
from fractions import Fraction as F
from itertools import combinations, product
import math
import sys

import gqa_benchmark as base
import paired_audit as a
from pga_benchmark import measure


def stress(path):
    blocks = base.read(path)
    print("mask omit Q variance_Q SD_Q ratio variance_E bias_naive max_pct_0 max_pct_2 budget precision")
    for mask in ("switch", "repeat", "mixed"):
        rows = []
        for tag in (base.TAGS if mask != "mixed" else [""]):
            data, metrics = measure(path, blocks, mask, tag)
            t = data[0]
            vq, ve, bias, ind, old, costs, budget, precision = metrics
            sd = math.sqrt(vq)
            ratio = abs(a.q(t))/sd
            pct = [100*float(cap/full) for full, _, cap in costs]
            print(mask, tag or "all", a.q(t), vq, "%.4f %.6f" % (sd, ratio), ve, bias,
                  "%.5f %.5f" % tuple(pct), budget, precision)
            rows.append((a.q(t), ratio, max(pct), budget, precision))
        qs, ratios, caps, budgets, passes = zip(*rows)
        print("summary", mask, len(rows), "min_max_Q", min(qs), max(qs), "positive", sum(q > 0 for q in qs),
              "max_ratio", "%.5f" % max(ratios), "max_pct", "%.5f" % max(caps),
              "budget", sum(budgets), "precision", sum(passes))


def challenges():
    frame = [a.Gap("0", "0", F(1))]*8
    results = []
    for i, j in combinations(range(8), 2):
        results.append(a.estimate(frame, [(i, j)], {s: ("0" if s == 0 else "") for s in (i, j)}))
    variances = [r.variance_equal for r in results]
    errors = [a.equal(r.counts)-9 for r in results]
    assert sum(errors) == 0 and sum(x*x for x in errors) == sum(variances) == 28*3
    cover = sum((100*x)**2 <= 196**2*v for x, v in zip(errors, variances))
    assert (variances.count(0), cover) == (21, 7)
    print("rare E correction true_var 3 variance_zero", variances.count(0), "of 28 normal_covered", cover, "of 28")

    # One real 00, one real 11 and six dummies. Both real slots were drawn.
    frame = [a.Gap("0", "0", 1), a.Gap("1", "1", 1)]
    pairs = [(0, 1)]
    lo, hi = a.possible_q(frame, pairs, {1: ""}, 0, 3)
    truths = []
    for k in range(4):
        for bits in product("01", repeat=k):
            truths.append(a.q(a.plus(a.table("0"+"".join(bits)+"0"), a.table("11"))))
    assert (len(truths), min(truths), max(truths), lo, hi) == (15, -4, 4, -13, 19)
    print("unreadable 00 completions", len(truths), "true_Q", min(truths), max(truths), "audit_Q", lo, hi)
    for k in (1, 2, 4, 100):
        low = a.estimate(frame, pairs, {0: "0"*k, 1: ""})
        high = a.estimate(frame, pairs, {0: "10"*(k-1)+"1", 1: ""})
        assert (low.q_corrected, high.q_corrected) == (-1-4*k, 3+4*k*k)
    print("PASS independent exact checks and two assumption challenges")


if __name__ == "__main__":
    stress(sys.argv[1])
    challenges()
