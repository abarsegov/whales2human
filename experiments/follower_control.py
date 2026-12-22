"""Compare the previous follower after A with a moment at the same elapsed time."""
from bisect import bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from statistics import mean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import follower_at_onset as base

S = base.S


@dataclass(frozen=True)
class Trial:
    tag: str
    group: tuple
    anchor: int
    t: int
    role: int
    previous: int
    pick: base.Pick


def signature(p):
    return p.f, p.recent, p.older, p.order


def ghost(tag, key, v, a, p, k, elapsed):
    before = v[k]
    h = before.t+elapsed
    if not 5*S <= abs(h-a.t) <= 120*S or before.role != p.recent:
        return None
    if k+1 < len(v) and v[k+1].t <= h:
        return None
    # No synthetic onset is ever appended to the scoring table.
    mark = type(a)(-1, key, a.role, h, 0, 0, ())
    q = base.pick(h, a.role, base.prefix(mark, v))
    if q is None or signature(q) != signature(p):
        return None
    base.check(mark, v[:k+1], v[k+1:], q)
    return Trial(tag, key, a.line, h, a.role, before.line, q)


def clocks(groups, rows):
    options = []
    for tag, p, a, *_ in rows:
        v = groups[a.group]
        j = v.index(a)
        assert j and v[j-1].role == p.recent
        now = Trial(tag, a.group, a.line, a.t, a.role, v[j-1].line, p)
        pool = []
        for k in range(len(v)):
            z = ghost(tag, a.group, v, a, p, k, a.t-v[j-1].t)
            if z is not None:
                pool.append(z)
        pool.sort(key=lambda x: (abs(x.t-now.t), x.t, x.previous))
        options.append((now, pool))
    return options


def allocate(options, mode):
    used, pairs = set(), []
    for trial, pool in (reversed(options) if mode == "reverse" else options):
        for other in pool:
            if mode == "earlier" and other.t >= trial.t:
                continue
            if mode != "reuse" and other.previous in used:
                continue
            used.add(other.previous)
            pairs.append((trial, other))
            break
    return pairs


def disjoint(groups, pairs):
    used, output = set(), []
    for pair in pairs:
        lines = {x.line for c in pair for x in groups[c.group] if c.t-30*S <= x.t <= c.t+4*S}
        if used.isdisjoint(lines):
            used.update(lines)
            output.append(pair)
    return output


def measure(groups, t, mode):
    records = groups[t.group]
    i = bisect_right([x.t for x in records], t.t)
    upcoming = records[i:]
    assert not upcoming or upcoming[0].t > t.t
    p = t.pick
    alt = p.older if p.f == p.recent else p.recent
    if mode == "immediate":
        answer = base.target(p, t.role, t.t, upcoming[:2], 100000)
        return int(answer == p.f), int(answer == alt)
    start = 300000 if mode == "later" else 100000
    who = {m.role for m in upcoming if start <= m.t-t.t <= 4*S}
    return int(p.f in who), int(alt in who)


def aggregate(groups, pairs, mode, detail=False):
    def moments(z):
        return measure(groups, z, mode)
    by_date = defaultdict(list)
    status, delta, fdelta = [Counter(), Counter()], Counter(), []
    for trial, other in pairs:
        (f, d), (x, y) = moments(trial), moments(other)
        status[0][f, d] += 1
        status[1][x, y] += 1
        change = f-d-x+y
        by_date[trial.tag].append(change)
        delta[change] += 1
        fdelta.append(f-x)
    all_changes = [n for values in by_date.values() for n in values]
    n = len(pairs)
    if not n:
        print(mode, "no pairs")
        return
    means = [mean(v) for v in by_date.values()]
    omit = [mean(t for tag, v in by_date.items() if tag != k for t in v)
            for k in by_date if len(by_date) > 1]
    stats = mean(all_changes), mean(fdelta), mean(means), min(omit, default=float("nan"))
    print(mode, "pairs dates changed", n, len(means), n-delta[0],
          "effect F equal-date min-omit", *(round(v, 6) for v in stats))
    if detail:
        print("actual and comparison F-only alt-only both neither",
              *[[c[1, 0], c[0, 1], c[1, 1], c[0, 0]] for c in status])
        print("differences", dict(sorted(delta.items())), "by date n/sum",
              {k: (len(v), sum(v)) for k, v in by_date.items()})
    # Independently reconstruct each sum from the two margins.
    assert sum(all_changes) == status[0][1, 0]-status[0][0, 1]-status[1][1, 0]+status[1][0, 1]


def run(par, groups, tags):
    rows = base.enroll(par, groups, tags)
    options = clocks(groups, rows)
    pairs = allocate(options, "main")
    for tag in tags:
        pool = [v for c, v in options if c.tag == tag]
        print("day", tag, "forecasts eligible options matched", len(pool), sum(bool(x) for x in pool),
              sum(map(len, pool)), sum(c.tag == tag for c, _ in pairs))
    print("later A in controls", sum(any(m.role == c.role and 0 < m.t-c.t <= 4*S
                                          for m in groups[c.group]) for _, c in pairs))
    print("continued marking in actual, control",
          *(sum(groups[z[i].group][-1].t >= z[i].t+4*S for z in pairs) for i in (0, 1)))
    for variant in ("main", "immediate", "later"):
        aggregate(groups, pairs, variant, True)
    for label in ("earlier", "reverse", "reuse"):
        aggregate(groups, allocate(options, label), label)
    aggregate(groups, disjoint(groups, pairs), "disjoint")


if __name__ == "__main__":
    source, table = map(Path, sys.argv[1:])
    assert base.sha256(source.read_bytes()).hexdigest() == base.PARENT
    sys.path.insert(0, str(source.resolve().parent))
    import returning_partner as par
    assert Path(par.__file__).resolve() == source.resolve()
    groups = par.read(table)
    base.audit(par, groups, table)
    for tags in (par.DEV, par.REPLAY):
        run(par, groups, tags)
