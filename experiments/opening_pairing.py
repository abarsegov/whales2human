"""OP-03. Exact check on the original selections and alternative pairings."""
from collections import defaultdict
from contextlib import chdir, redirect_stdout
from dataclasses import dataclass
from fractions import Fraction as Q
from hashlib import sha256
from io import StringIO
from pathlib import Path
import runpy
from statistics import mean
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
from opening_reference import MAY
from opening_roles import S01, CODE


@dataclass(frozen=True)
class Pair:
    day: str
    rec: str
    members: frozenset
    before: int
    after: int
    p: Q

    def loss(self, after):
        return (self.p - int(after > self.before))**2


def sample(mod, kind, path):
    with TemporaryDirectory() as temp, chdir(temp), redirect_stdout(StringIO()):
        Path("experiments").mkdir()
        Path("experiments/inputs.sha256").write_text(
            MAY + S01 + "  S01/sperm-whale-dialogues.csv\n")
        rows = mod["load"](kind, path)
        cases = mod["select"](rows, mod["breaks"](rows), 0)
    times = {(x.record, x.number): x.marks for x in rows}
    assert len(times) == len(rows)

    def opening(rec, i):
        marks = times[rec, i]
        return marks[1] - marks[0]

    pairs = []
    for day, loc, _, _, y, tie, _ in cases:
        rec = loc[0]
        before = opening(rec, loc[-3])
        after = opening(rec, loc[-1])
        assert y == int(after > before) and tie == int(after == before)
        members = frozenset((rec, i) for i in loc[1:])
        assert len(members) == 5
        # Average strict threshold indicators plus one 0 and one 1.
        indicators = [int(before < opening(other[0], other[-1]))
                      for group, other, *_ in cases if group != day]
        prob = Q(sum(indicators)+1, len(indicators)+2)
        pairs.append(Pair(day, rec, members, before, after, prob))
    return pairs


def average_by_date(vectors):
    return [tuple(map(mean, zip(*rows))) for rows in vectors.values()]


def diagnosis(pairs, target):
    rows = defaultdict(list)
    for x in pairs:
        d = x.p - Q(1,2)
        sign = 1 if x.after > x.before else -1
        hit = Q(1,2) if not d else Q(int(d*sign > 0))
        rows[x.day].append((x.loss(x.after), d*d, d*sign, hit))
    days = average_by_date(rows)
    loss, v, a, hit = map(mean, zip(*days))
    assert loss == Q(1,4)+v-a and round(float(loss), 6) == target
    omissions = [(a*len(days)-day[2])/(len(days)-1) for day in days]
    print("n", len(pairs), "days", len(days), "loss %.6f V %.6f D %.6f hit %.6f" %
          (loss, v, a, hit))
    print("D positive dates", sum(d[2] > 0 for d in days),
          "D omission range %.6f %.6f" % (min(omissions), max(omissions)))


def compare(pairs, within, disjoint):
    rows = defaultdict(list)
    for x in pairs:
        alt = [t.after for t in pairs if getattr(t, within) == getattr(x, within)
               and (not disjoint or x.members.isdisjoint(t.members))]
        if not alt:
            continue
        observed = x.loss(x.after)
        across = mean(x.loss(t) for t in alt)
        actual_gap = Q(abs(x.after-x.before), 10**6)
        other_gap = mean(Q(abs(t-x.before), 10**6) for t in alt)
        rows[x.day].append((observed, across, actual_gap, other_gap))
    dates = average_by_date(rows)
    print(within, "disjoint" if disjoint else "all", sum(map(len,rows.values())),
          "cases", len(dates), "dates")
    if dates:
        print("  loss actual %.6f alternative %.6f mean change ms %.3f alternative %.3f" %
              tuple(map(mean, zip(*dates))))
        print("  days lower loss", sum(x[0] > x[1] for x in dates),
              "days larger change", sum(x[2] < x[3] for x in dates))


def main(source, original, sheets):
    if sha256(original.read_bytes()).hexdigest() != CODE:
        raise ValueError("T-1549 code mismatch")
    mod = runpy.run_path(str(original))
    for kind, path, n, loss in (("S01",source,238,.350694), ("S04",sheets,57,.339199)):
        pairs = sample(mod, kind, path)
        assert len(pairs) == n
        print(kind)
        diagnosis(pairs, loss)
        for disjoint in (False, True):
            for within in ("day", "rec"):
                compare(pairs, within, disjoint)


if __name__ == "__main__":
    main(*(Path(v).resolve() for v in sys.argv[1:]))
