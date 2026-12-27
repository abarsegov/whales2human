"""Forecast B's depth with the companion whose click interval shortened more."""
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction as F

from xpc_depth import blend, display, file_id, groups, restore, weights


def milliseconds(value):
    if not value:
        return None
    v = Decimal(value) * 1000
    assert v == int(v) and v > 0
    return int(v)


def cue(table, r):
    x, y = r.x, r.y
    now = table[r.minute]
    prior = table.get(r.minute-1, {})
    a, b = milliseconds(now[x]), milliseconds(now[y])
    assert (r.x if a < b else r.y) == r.fast_id and a != b
    ax, by = milliseconds(prior.get(x)), milliseconds(prior.get(y))
    if ax is None or by is None:
        return "absent"
    return "x" if a*by < b*ax else "y" if a*by > b*ax else "equal"


def choices(reader, rows):
    records = defaultdict(list)
    for r in rows:
        records[r.recorder].append(r)
    result = {}
    for recorder, cases in records.items():
        tables = defaultdict(lambda: defaultdict(dict))
        for v in reader["rows"]("minutes", recorder):
            table = tables[v["recording"]][int(v["minute"])]
            i = int(v["whale"])
            assert i not in table
            table[i] = v["interval"]
        for r in cases:
            table = tables[r.stamp]
            pick = cue(table, r)
            assert pick == cue({m: v for m, v in table.items() if m <= r.minute}, r)
            lag = table.get(r.minute-1, {})
            if all(lag.get(i) for i in (r.x, r.y)):
                a, b = (F(table[r.minute][i])/F(lag[i]) for i in (r.x, r.y))
                assert pick == ("equal" if a == b else "x" if a < b else "y")
            else:
                assert pick == "absent"
            result[r] = pick
    return result


def forecasts(r, pick):
    pool = F(r.fx + r.fy, 2)
    p = {"x": r.fx, "y": r.fy}.get(pick, pool)
    return dict(change=p, pool=pool, reverse=r.fx+r.fy-p, fast=r.f, deeper=max(r.fx, r.fy))


def support(rows, selected):
    picks = Counter(selected[r] for r in rows)
    changed = [r for r in rows if selected[r] in ("x", "y") and
               (r.x if selected[r] == "x" else r.y) != r.fast_id]
    varied = sum({"x", "y"} <= {selected[r] for r in g} for g in groups(rows))
    print("rows", len(rows), "both", picks["x"] + picks["y"] + picks["equal"],
          "picks", sorted(picks.items()), "equal depths", sum(r.fx == r.fy for r in rows))
    print("opposite fast ID", len(changed), "of which different depths",
          sum(r.fx != r.fy for r in changed), "blocks choosing both IDs", varied,
          "off midpoint", sum(forecasts(r, selected[r])["change"] != F(r.fx+r.fy, 2)
                              for r in rows))


def fixed_loss(block):
    # Best constant blend in each depth ordering in this local trio.
    error = 0
    parts = defaultdict(list)
    for r in block:
        a, b = sorted((r.fx, r.fy))
        z = min(b, max(a, r.target))
        error += abs(z-r.target)
        if a != b:
            parts[r.fx < r.fy].append((b-a, z-a))
    return error + sum(blend(part) for part in parts.values())


def score(rows, selected):
    wt = weights(rows)
    loss = defaultdict(F)
    for r in rows:
        for k, pred in forecasts(r, selected[r]).items():
            loss[k] += abs(pred-r.target)*wt[file_id(r)]
    loss["fixed"] = sum(wt[file_id(g[0])] * fixed_loss(g) for g in groups(rows))
    return loss, {k: v-loss["change"] for k, v in loss.items() if k != "change"}


def paired(rows, selected):
    wt = weights(rows)
    midpoint = radius = F(0)
    for r in rows:
        q = forecasts(r, selected[r])
        a, b = q["change"], q["pool"]
        if r.target is None:
            radius += abs(b-a)*wt[file_id(r)]
        else:
            midpoint += (abs(b-r.target) - abs(a-r.target))*wt[file_id(r)]
    return midpoint-radius, midpoint+radius


if __name__ == "__main__":
    assert __debug__
    reader, issued = restore(sys.argv[1])
    selected = choices(reader, issued)
    measured = [r for r in issued if r.status == "scored"]
    for panel in (issued, measured):
        support(panel, selected)
    loss, gain = score(measured, selected)
    print("MAE", display(loss))
    print("gain", display(gain))
    assert [round(float(loss[k]), 6) for k in ("pool", "fast", "deeper")] == [
        49.600269, 49.225625, 48.272714]
    runs = sorted({r.run for r in measured})
    tests = []
    for name, subset in (("drop BLE2018-384", [r for r in measured if r.recorder != "BLE2018-384"]),
                         ("sperm only", [r for r in measured if r.kind == "sperm"])):
        tests.append(score(subset, selected)[1])
        print(name, len(subset), "gain", display(tests[-1]))
    omit = [score([r for r in measured if r.run != run], selected)[1] for run in runs]
    for func in (min, max):
        print("omit", func.__name__, display({k: func(d[k] for d in omit) for k in gain}))
    low, high = paired(issued, selected)
    print("issued vs pool", display(dict(low=low, high=high)))
    gate = gain["pool"] >= 1 and low > 0 and all(min(d.values()) > 0 for d in [gain]+tests+omit)
    print("prefix and exact ratio checks passed, forecast gate", gate)
