"""TB-02. Exhaustive continuations in the specified single-omission families."""
import csv
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tail_boundaries as tb

B = tb.BIT
ALL = (1 << 13) - 1
FREE = [i for i in range(14, 26) if i not in (19, 21)]
EXTRAS = [sum(B[i] for j,i in enumerate(FREE) if m & (1 << j)) for m in range(1024)]
assert len(FREE) == 10 and len(set(EXTRAS)) == 1024


def run(src, data, out=None):
    oc, ph, replay = tb.modules(src)
    recs, extras = tb.inputs(data, ph, replay)
    local, bits, grouped, check = tb.table(oc, ph, replay, recs, extras, expose=True)
    # Replay the exact primary control, including every newly extended state.
    tb.table(oc, ph, replay, recs, extras)()
    rows = []
    checks = set()

    def fit(mask, extend):
        assert not mask & extend and not mask & B[19]
        design = [row for n in recs for row in local(n, mask & bits[n], extend & bits[n])]
        ids = [v[0] for v in design]
        risks = [[x[k]] + x[:k] + x[k+1:] for _, x, k in design]
        vals = []
        for labels in (ids, [grouped[d] for d in ids]):
            gain, _, folds = replay.models(risks, labels)
            vals.extend((float(gain.mean()), sum(folds.values())/len(folds)))
        return (mask, extend, len(design), *vals)

    def validate(row):
        m, e, n, *scores = row
        if (m,e) in checks:
            return
        nc, other = check(m,e)
        assert n == nc and max(abs(a-b) for a,b in zip(scores, other, strict=True)) < 1e-8
        assert min(map(abs,scores)) > 1e-8, "unresolved near zero"
        checks.add((m,e))

    def sweep(name, fixed, extension):
        assert not (fixed | extension) & sum(B[i] for i in FREE)
        vals = {k:fit(fixed|k, extension) for k in EXTRAS}
        rows.extend((name,*x) for x in vals.values())
        worst = min(vals.values(), key=lambda x:x[3])
        losses = {k for k,x in vals.items() if max(x[3],x[5]) <= 0}
        equal = {k for k,x in vals.items() if max(x[4],x[6]) <= 0}
        print(name, "losses", len(losses), "equal", len(equal),
              "min %.9f mask %d extend %d" % (worst[3], worst[0], worst[1]), flush=True)
        validate(worst)
        for row in vals.values():
            if min(map(abs,row[3:])) <= 1e-8:
                validate(row)
        if extension & B[21]:
            for k in losses | equal:
                validate(vals[k])
        return losses, equal

    print("TB-02 sets of 1024, with 19 excluded")
    omit8, _ = sweep("repeat-omit8", ALL ^ B[8] | B[21], 0)
    omit6, _ = sweep("repeat-omit6", ALL ^ B[6] | B[21], 0)
    assert len(omit8) == 16 and len(omit6) == 1 and (ALL ^ B[6] | B[21] | next(iter(omit6))) == 1753055
    new8, _ = sweep("extend8-start21", ALL ^ B[8] | B[21], B[8])
    print("16 original losses: kept", len(new8 & omit8), "gone", len(omit8-new8),
          "new", len(new8-omit8))
    n_loss = n_equal = 0
    for i in range(1,14):
        a, b = sweep(f"extend21-omit{i}", ALL ^ B[i], B[21])
        n_loss += len(a)
        n_equal += len(b)
    print("single omissions with 21 continued", 13*len(EXTRAS), "losses", n_loss,
          "equal", n_equal)
    sweep("extend21-all", ALL, B[21])
    sweep("extend-both", ALL ^ B[8], B[8] | B[21])
    # The exceptional omitted-6 mask already contains both tails separately.
    for e in (0, B[8], B[21], B[8] | B[21]):
        result = fit(1753055 ^ e, e)
        validate(result)
        print("omit6 check", *result[:3], *(f"{v:+.9f}" for v in result[3:]))
    assert len(rows) == len({t[1:3] for t in rows}) == 18*1024
    print("grid fits", len(rows), "cross-checked mask pairs", len(checks),
          "minimum absolute score %.12g" % min(abs(v) for t in rows for v in t[4:]))
    if out:
        with out.open("x", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["set","separate_mask","continued_mask","n","original",
                             "original_equal","blocked","blocked_equal"])
            writer.writerows(rows)


if __name__ == "__main__":
    run(*(Path(x).resolve() for x in sys.argv[1:]))
