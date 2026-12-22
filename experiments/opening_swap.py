"""OP-04. Same ordered roles, disjoint decision rows, observed versus swapped returns."""
from collections import defaultdict
from contextlib import chdir, redirect_stdout
from dataclasses import dataclass
from fractions import Fraction as Q
from hashlib import sha256
from io import StringIO
from itertools import combinations
from pathlib import Path
import runpy
from statistics import mean
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
import opening_pairing as op


@dataclass(frozen=True)
class Event:
    pair: op.Pair
    roles: tuple
    onset: int
    a_gap: int


def load(mod, panel, path):
    # OP-03 restores each reference. Separately identify the intervening role and gap.
    pairs = op.sample(mod, panel, path)
    with TemporaryDirectory() as tmp, chdir(tmp), redirect_stdout(StringIO()):
        Path("experiments").mkdir()
        Path("experiments/inputs.sha256").write_text(
            op.MAY + op.S01 + "  S01/sperm-whale-dialogues.csv\n")
        rows = mod["load"](panel, path)
        cases = mod["select"](rows, mod["breaks"](rows), 0)
    lookup = {(x.record, x.number): x for x in rows}
    events = []
    for p, c in zip(pairs, cases, strict=True):
        rec, *ids = c[1]
        assert p.members == {(rec, i) for i in ids}
        a0, b0, b, a, y = [lookup[rec, i] for i in ids]
        assert a0.role == a.role != b.role == b0.role == y.role
        assert y.gaps()[0] == p.after and b.gaps()[0] == p.before
        events.append(Event(p, (a.role, b.role), a.marks[0], a.gaps()[0]))
    return events


def allowed(x, y):
    return (x.pair.rec == y.pair.rec and x.roles == y.roles and
            x.pair.members.isdisjoint(y.pair.members))


def contrast(x, y):
    # Positive means the real return lay closer than the donor.
    b, a = x.pair.before, x.a_gap
    observed, swapped = x.pair.after, y.pair.after
    db = Q(abs(swapped-b)-abs(observed-b), 10**6)
    da = Q(abs(swapped-a)-abs(observed-a), 10**6)
    return db, da, db-da, x.pair.loss(observed), x.pair.loss(swapped)


def swaps(events):
    # Recount by unordered pair and compute both directions together.
    result = defaultdict(dict)
    for i, j in combinations(range(len(events)), 2):
        x, y = events[i], events[j]
        if not allowed(x, y):
            continue
        for u, v in ((i,j), (j,i)):
            origin, donor = events[u], events[v]
            z = origin.pair
            g = [Q(abs(donor.pair.after-t), 10**6)-Q(abs(z.after-t), 10**6)
                 for t in (z.before, origin.a_gap)]
            result[u][v] = (*g, g[0]-g[1], (int(z.after > z.before)-z.p)**2,
                            (int(donor.pair.after > z.before)-z.p)**2)
    return result


def run(events, mode):
    paired = swaps(events)
    dates = defaultdict(list)
    records, edges = set(), set()
    links = 0
    for i, x in enumerate(events):
        donors = {j: contrast(x,y) for j,y in enumerate(events) if allowed(x,y)}
        assert donors == paired[i]
        if mode == "nearest" and donors:
            lag = {j:abs(events[j].onset-x.onset) for j in donors}
            donors = {j:v for j,v in donors.items() if lag[j] == min(lag.values())}
        # Added after scoring. Keep the exact cases with a close donor
        # but restore all disjoint same-role donors for those cases.
        if mode == "support" and not any(
                10*abs(events[j].pair.before-x.pair.before) <= x.pair.before for j in donors):
            continue
        if mode == "similar":
            donors = {j:v for j,v in donors.items()
                      if 10*abs(events[j].pair.before-x.pair.before) <= x.pair.before}
        if not donors:
            continue
        records.add(x.pair.rec)
        edges.update(tuple(sorted((i,j))) for j in donors)
        links += len(donors)
        dates[x.pair.day].append(tuple(map(mean, zip(*donors.values()))))
    scored = sum(map(len, dates.values()))
    print(mode, "supported", scored, "unsupported", len(events)-scored,
          "dates", len(dates), "records", len(records), "unordered", len(edges),
          "directed", links)
    daily = op.average_by_date(dates)
    if not daily:
        return
    print("  B A difference (ms) actual and swapped loss",
          *(f"{float(mean(v)):.6f}" for v in zip(*daily)))
    for name, values in zip(("B", "A", "B-A"), zip(*daily)):
        if len(daily) > 1:
            omitted = [(sum(values)-u)/(len(daily)-1) for u in values]
            print(" ", name, "positive dates", sum(v > 0 for v in values),
                  "omit %.5f %.5f" % (min(omitted), max(omitted)))


def main(source, original, sheets):
    if sha256(original.read_bytes()).hexdigest() != op.CODE:
        raise ValueError("T-1549 code mismatch")
    mod = runpy.run_path(str(original))
    for kind, path, n in (("S01", source, 238), ("S04", sheets, 57)):
        events = load(mod, kind, path)
        assert len(events) == n
        print(kind)
        for mode in ("all", "nearest", "similar", "support"):
            run(events, mode)


if __name__ == "__main__":
    main(*(Path(v).resolve() for v in sys.argv[1:]))
