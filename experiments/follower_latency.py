"""Evaluate capped first times and partition the immediate-versus-all score."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import groupby, permutations
from pathlib import Path
from statistics import mean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import follower_control as c

STOP = 4*c.S
RULES = "AOEB"  # sender, outsider, early mark, both candidates
ALL = frozenset(RULES)


def events(groups, z):
    result = []
    for m in groups[z.group]:
        if z.t < m.t <= z.t+STOP:
            label = ("A" if m.role == z.role else "F" if m.role == z.pick.f else
                     "D" if m.role in (z.pick.recent, z.pick.older) else "O")
            result.append((m.t-z.t, label))
    return result


def score(rows, relaxed):
    found = set()
    for t, same in groupby(rows, key=lambda p: p[0]):
        if t < 100000 and "E" in relaxed:
            continue
        current = [k for _, k in same if k not in relaxed]
        if not current:
            continue
        if t < 100000 or any(k in ("A", "O") for k in current):
            break
        if "B" not in relaxed:
            if len(current) == 1:
                found.add(current[0])
            break
        found.update(current)
    return int("F" in found)-int("D" in found)


def decompose(groups, pairs, reference):
    tables = defaultdict(Counter)
    for i, pair in enumerate(pairs):
        for side, z in enumerate(pair):
            rows = events(groups, z)
            for mask in range(16):
                use = frozenset(k for j, k in enumerate(RULES) if mask & (1 << j))
                value = score(rows, use)
                if not use or use == ALL:
                    f, d = c.measure(groups, z, "main" if use else "immediate")
                    assert value == f-d
                tables[use][side] += value
    net = {k: v[0]-v[1] for k, v in tables.items()}
    empty = frozenset()
    assert (net[empty], net[ALL]) == reference
    print("net adjustment", net[empty], net[ALL])
    total = Counter()
    for order in permutations(RULES):
        subset = empty
        for rule in order:
            new = subset | {rule}
            total[rule] += Fraction(net[subset]-net[new], 24)
            subset = new
    assert sum(total.values()) == net[empty]-net[ALL]
    for rule in RULES:
        one = frozenset(rule)
        print(rule, "alone final mean", net[empty]-net[one], net[ALL-one]-net[ALL],
              str(total[rule]), "net actual/control after alone", tables[one][0], tables[one][1])
    for side in (0, 1):
        first = Counter()
        for pair in pairs:
            rows = events(groups, pair[side])
            if not rows:
                first["absent"] += 1
            elif len(rows) >= 2 and rows[0][0] == rows[1][0]:
                first["tie"] += 1
            else:
                first[rows[0][1]+("-early" if rows[0][0] < 100000 else "")] += 1
        print("next", side, dict(first))


def latency(groups, pairs, label, lower=100000):
    if not pairs:
        print(label, "no pairs")
        return
    sums = defaultdict(list)
    reduced = []
    curve = Counter()
    horizons = [500000, c.S, 2*c.S, STOP]
    for x, y in pairs:
        times = []
        for z in (x, y):
            rows = events(groups, z)
            times.extend(next((t for t, who in rows if role == who and t >= lower), STOP+1)
                         for role in ("F", "D"))
        real_f, real_d, ctrl_f, ctrl_d = [min(STOP, v) for v in times]
        change = (ctrl_f-real_f)-(ctrl_d-real_d)
        reduced.append(ctrl_f-real_f)
        sums[x.tag].append(change)

        def signed(t):
            return sum(a for v, a in zip(times, [1, -1, -1, 1]) if v <= t)
        cuts = sorted({lower, STOP, *(v for v in times if v < STOP)})
        assert sum((v-u)*signed(u) for u, v in zip(cuts, cuts[1:])) == change
        for limit in horizons:
            curve[limit] += signed(limit)
    full = [v for z in sums.values() for v in z]
    omitted = [mean(x for k, arr in sums.items() if k != skip for x in arr) for skip in sums if len(sums) > 1]
    print(label, "n dates changes", len(full), len(sums), sum(v != 0 for v in full),
          "net F D equal min-omit ms", *(round(v/1000, 3) for v in (
              mean(full), mean(reduced), mean(reduced)-mean(full), mean(map(mean, sums.values())),
              min(omitted, default=float("nan")))), "curve", [curve[t] for t in horizons])
    if label == "primary":
        print("by date n/ms", {k: (len(arr), round(mean(arr)/1000, 3)) for k, arr in sums.items()})


def run(par, groups, tags):
    options = c.clocks(groups, c.base.enroll(par, groups, tags))
    actual = c.allocate(options, "main")
    dev = tags == par.DEV
    assert len(actual) == (114 if dev else 4)
    decompose(groups, actual, (31, 8) if dev else (1, 2))
    latency(groups, actual, "primary")
    latency(groups, actual, "300ms", 300000)
    full = [pair for pair in actual if all(groups[z.group][-1].t >= z.t+STOP for z in pair)]
    latency(groups, full, "continued")
    for label in ("earlier", "reverse", "reuse"):
        latency(groups, c.allocate(options, label), label)
    latency(groups, c.disjoint(groups, actual), "disjoint")


if __name__ == "__main__":
    source, table = map(Path, sys.argv[1:])
    assert c.base.sha256(source.read_bytes()).hexdigest() == c.base.PARENT
    sys.path.insert(0, str(source.resolve().parent))
    import returning_partner as par
    assert Path(par.__file__).resolve() == source.resolve()
    groups = par.read(table)
    c.base.audit(par, groups, table)
    for tags in (par.DEV, par.REPLAY):
        run(par, groups, tags)
