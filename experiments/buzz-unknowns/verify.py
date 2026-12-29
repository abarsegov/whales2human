"""Cross-check row classifications, grouping and all correction thresholds."""
from fractions import Fraction
from pathlib import Path
from statistics import median
from datetime import datetime, timezone, timedelta
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import independent
from replicate import load, classify
from bounds import panels, summarize

epoch = datetime(1970, 1, 1, tzinfo=timezone.utc)


def connected(events, minutes, group):
    labels = {}
    for t in group:
        offset = median(g - s for _, _, s, _, g in events[t] if g is not None)
        ticks = [s for s, _ in minutes[t] if s is not None]
        start = (epoch + timedelta(milliseconds=offset + min(ticks) - 1000)).date()
        stop = (epoch + timedelta(milliseconds=offset + max(ticks) + 61000)).date()
        labels[t] = {start + timedelta(days=i) for i in range(1+(stop-start).days)}
        for tied in ("sw05_199a sw05_199b sw05_199c", "sw16_134a sw16_134b sw16_135a sw16_136a",
                     "sw17_182a sw17_182b", "sw17_186a sw17_186b"):
            if t in tied.split():
                labels[t].add(tied)
    for t in group:
        reached, pending = {t}, [t]
        while pending:
            u = pending.pop()
            for k in labels.keys()-reached:
                if labels[u] & labels[k]:
                    pending.append(k)
                    reached.add(k)
        assert tuple(sorted(reached)) == group[t]


def recount(v, strict):
    # Every row contributes one to the denominator.
    possible = {0, 1}
    if not isinstance(v, tuple) or (strict and not v[0]):
        return 1, 0, 0, 0, 0
    _, proxy, stable, _, low, high = v
    pred = {int(proxy)} if stable else possible
    actual = {int(low >= 5000), int(high >= 5000)}
    outcomes = {(p, a) for p in pred for a in actual}
    return 1, 1, int(outcomes == {(0, 1)}), int(outcomes == {(1, 0)}), int(len(outcomes) > 1)


def independent_totals(raw, groups, requested, strict):
    parts = {}
    for t in requested:
        if t not in raw:
            continue
        for v in raw[t].values():
            line = parts.setdefault(groups[t], [0]*5)
            for j, delta in enumerate(recount(v, strict)):
                line[j] += delta
    return parts


def audit():
    ev, cells, groups = load()
    connected(ev, cells, groups)
    raw = {}
    for k in groups:
        raw[k] = independent.check(ev[k], cells[k])
        assert raw[k] == classify(ev[k], cells[k]), k
    print("Matched rows including exclusions and RC milliseconds", sum(map(len, raw.values())))
    print("Matched connected components", len(set(groups.values())), "deployments", len(groups))
    checks = 0
    for name, gate, requested, _, panel in panels(raw, groups):
        parts = independent_totals(raw, groups, requested, gate)
        assert set(parts) == set(panel)
        for omit in [None, *parts]:
            sub = [v for k, v in parts.items() if k != omit]
            if not sub:
                continue
            avg, pooled, corrections, totals = summarize({k: v for k, v in panel.items() if k != omit})
            n, m, fn, fp, u = map(sum, zip(*sub))
            assert totals == (n, m, fn+fp, u)
            assert pooled == (Fraction(fn+fp, n), 1-Fraction(m-fn-fp-u, n))
            rates = [(Fraction(l+r, a), 1-Fraction(b-l-r-j, a), Fraction(l, a), Fraction(r, a))
                     for a, b, l, r, j in sub]
            assert avg == tuple(sum(x)/len(sub) for x in zip(*rates))
            assert corrections == independent.min_remove([(a, l+r) for a, b, l, r, j in sub])
            checks += 1
        print(name, "strict" if gate else "relaxed", len(panel), "components checked with omissions")
    print("Exact summaries and dynamic programs matched", checks)


if __name__ == "__main__":
    audit()
