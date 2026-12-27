"""Count eligibility ceilings in the linked S19A table, no movement values."""
from collections import Counter, defaultdict
import csv
from decimal import Decimal
from itertools import permutations
from pathlib import Path
import runpy
import sys

f = runpy.run_path(str(Path(__file__).with_name("fixed_boundary_order.py")))


def verify(g):
    k = len(g)-3
    if k <= 7:
        return f["v"]["exhaustive"](g)[2]
    def change(a, x, y, b):
        return abs(a-x)+abs(y-b) != abs(a-y)+abs(x-b)
    # All adjacent transpositions, with zero or one fixed neighbour.
    middle = g[2:-1]
    for x, y, z in permutations(middle, 3):
        if change(g[1], x, y, z) or change(z, x, y, g[-1]):
            return True
    return any(change(*a) for a in permutations(middle, 4))


def census(parent, directory):
    cohort, kept, _, by_b = f["source"](parent, directory)
    links = cohort.edges()
    assert len(links) == 461
    with (directory/cohort.S19).open(encoding="utf-8-sig", newline="") as file:
        data = dict(enumerate(csv.DictReader(file), 2))
    deg = Counter(int(edge[name]) for edge in links for name in ("line", "other_line"))
    def intervals(row):
        return tuple(Decimal(row["ICI"+str(i)]) for i in range(1, int(row["nClicks"])))
    def varies(gaps):
        unit = max(-x.as_tuple().exponent for x in gaps)
        g = tuple(int(x.scaleb(unit)) for x in gaps)
        result = f["can_change"](g)
        assert result == verify(g)
        return result
    counts = defaultdict(Counter)
    ceiling = set()
    for edge in links:
        i, j = int(edge["line"]), int(edge["other_line"])
        x, y = data[i], data[j]
        assert (x["Tag"], y["Tag"]) == (edge["tag"], edge["other_tag"])
        date = x["Tag"][2:5]
        assert date == y["Tag"][2:5]
        c = counts[date]
        c["total"] += 1
        n, m = int(x["nClicks"]), int(y["nClicks"])
        if min(n, m) < 6:
            continue
        c["long"] += 1
        if int(edge["part"]) or deg[i] != 1 or deg[j] != 1:
            continue
        if n != m or n > 41 or int(edge["together"]) != n:
            continue
        a, b = intervals(x), intervals(y)
        if min(a+b) < Decimal("0.0149999999") or min(len(set(a)), len(set(b))) < 2:
            continue
        if max(abs(p-q) for p, q in zip(a, b)) > Decimal("0.0020000001"):
            continue
        mov = varies(a), varies(b)
        c["either"] += int(any(mov))
        roles = (int(float(x["Focal"])), int(float(y["Focal"])))
        if roles not in ((0, 1), (1, 0)):
            continue
        sender = roles.index(1)
        if (x, y)[sender]["Whale"] != "1" or (x, y)[1-sender]["Whale"] in ("", "1"):
            continue
        if mov[sender]:
            c["role"] += 1
            ceiling.add((i, j) if sender == 0 else (j, i))
    active = {(e.a.line, e.b.line) for e in kept if e.day in cohort.MAIN
              and f["can_change"](by_b[e.b.line])}
    assert len(active) == 6 and active <= ceiling
    assert set(counts) == {"119", "078", "090", "091", "133"}
    print("date all both>=6 either-variable role-variable retained-main-variable")
    for date in ("119", "078", "090", "091", "133"):
        c = counts[date]
        print(date, c["total"], c["long"], c["either"], c["role"],
              sum(data[i]["Tag"][2:5] == date for i, _ in active))
    print("extra dates reaching five with role screen",
          [d for d in ("078", "133") if counts[d]["role"] >= 5])
    print("cross-checks passed, no motion files opened")


if __name__ == "__main__":
    census(sys.argv[1], Path(sys.argv[2]))
