"""EC-02 to EC-04. Same-recording retrieval from independently qualified halves."""
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
from statistics import mean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from echo_table import half, read, OCEANS


def choices(rows, direct, echo, scope):
    groups = defaultdict(list)
    for i, r in enumerate(rows):
        part = r["block_idx"] if scope == "block" else None
        groups[r["file_sha256"], part].append(i)
    eligible, stages = [], Counter()
    for (file, part), indices in groups.items():
        pool = {i: h[0] for i in indices if (h := half(rows[i], echo))}
        for i in indices:
            item = half(rows[i], direct)
            if not item:
                stages["low_query"] += 1
            elif len(pool) < 2:
                stages["pool_"+str(len(pool))] += 1
            else:
                close = {j for j, t in pool.items() if abs(t-item[0]) <= 150}
                if not close:
                    result = "none"
                elif len(close) > 1:
                    result = "multi"
                elif i in close:
                    result = "right"
                else:
                    result = "wrong"
                eligible.append(dict(file=file, dep=rows[i]["deployment"], status=result,
                                     present=i in pool, passes=i in close, size=len(indices),
                                     rival=len(close-{i}) == 1))
    assert sum(stages.values()) + len(eligible) == len(rows)
    return eligible, stages


def frac(a, b):
    return Fraction(a, b) if b else None


def metrics(items):
    totals = Counter(t["status"] for t in items)
    by_file = defaultdict(list)
    chance, good, rivals = [], [], []
    for t in items:
        by_file[t["file"]].append(t)
        good.append(int(t["status"] == "right"))
        chance.append(Fraction(int(t["status"] in ("right", "wrong")), t["size"]))
        rivals.append(t["rival"])
    n = len(items)
    def equal(values):
        d = defaultdict(list)
        for t, value in zip(items, values):
            d[t["file"]].append(Fraction(value))
        return mean(mean(v) for v in d.values())
    return dict(queries=n, files=len(by_file), present=sum(t["present"] for t in items),
                close=sum(t["passes"] for t in items), right=totals["right"], wrong=totals["wrong"],
                multi=totals["multi"], none=totals["none"], yield_rate=frac(sum(good), n),
                precision=frac(sum(good), totals["right"]+totals["wrong"]),
                eq_yield=equal(good), random=mean(chance), eq_random=equal(chance),
                removed=sum(rivals), among_present=sum(t["present"] and t["rival"] for t in items),
                remove_rate=frac(sum(rivals), n))


def fmt(v):
    if v is None:
        return "NA"
    return format(float(v), ".6f") if isinstance(v, Fraction) else str(v)


def screen(m):
    return (m["queries"] >= 20 and m["files"] >= 5 and m["yield_rate"] >= Fraction(1, 2)
            and m["precision"] is not None and m["precision"] >= Fraction(9, 10)
            and m["remove_rate"] <= Fraction(1, 10) and m["eq_yield"] > m["eq_random"])


def evaluate(rows, mode):
    for d, e in (("d1", "e2"), ("d2", "e1")):
        for scope in ("file", "block"):
            for ocean in OCEANS:
                data = [r for r in rows if r["ocean"] == ocean]
                items, stages = choices(data, d, e, scope)
                z = metrics(items)
                if mode == "retrieve":
                    print(d, e, scope, ocean, "losses", *(stages[k] for k in ("low_query", "pool_0", "pool_1")),
                          "n files present close right wrong multiple none yield precision eq",
                          *(fmt(z[k]) for k in ("queries", "files", "present", "close", "right", "wrong",
                                                "multi", "none", "yield_rate", "precision", "eq_yield")))
                elif mode == "remove":
                    print(d, e, scope, ocean, "removed unique of n, among present of present, random eq_random",
                          *(fmt(z[k]) for k in ("removed", "queries", "among_present", "present", "random", "eq_random")))
                else:
                    print(d, e, scope, ocean, "screen", screen(z), "omit deployment n yield precision removal eq_delta")
                    for dep in sorted({t["dep"] for t in items}):
                        remaining = [t for t in items if t["dep"] != dep]
                        if not remaining:
                            print(dep, "no support")
                            continue
                        m = metrics(remaining)
                        print(dep, m["queries"], fmt(m["yield_rate"]), fmt(m["precision"]),
                              fmt(m["remove_rate"]), fmt(m["eq_yield"]-m["eq_random"]))


if __name__ == "__main__":
    assert sys.argv[1] in ("retrieve", "remove", "screen")
    evaluate(read(Path(sys.argv[2])), sys.argv[1])
