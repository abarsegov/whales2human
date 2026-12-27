"""Design ceilings on clock contrasts. Run from a complete checkout with git."""
from collections import defaultdict
from dataclasses import dataclass
from decimal import Decimal as D
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations, product
from pathlib import Path
from statistics import mean
import sys


def module(name, path):
    spec = spec_from_file_location(name, path)
    mod = module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


if not __debug__:
    raise RuntimeError("Run with assertions enabled")
HERE = Path(__file__).resolve().parent
SOURCE = HERE / "recheck-paired-terminal-clock" / "score.py"
assert sha256(SOURCE.read_bytes().replace(b"\r\n", b"\n")).hexdigest() == (
    "f98bcaec15c3139eba846b602103d32b69fe473b6ccdd2f2da916f56a4ed3696"
)
t = module("t02", SOURCE)
DATES = sorted(set(t.GROUP.values()))


def allowance(seconds, ppm=50):
    """Milliseconds. A and B terminal marks, twice each, plus drift."""
    assert ppm in (50, 100)
    return (4 if ppm == 50 else 20) + abs(seconds) * ppm / 1000


def examples():
    assert allowance(D(20)) == 5 and allowance(D(20), 100) == 22
    for delta in map(D, ["0", "0.6", "-0.6", "15", "-15"]):
        width = allowance(D(20))
        assert (abs(delta) - width >= 10) == (abs(delta) == 15)
        for nominal in (0, -delta, -delta / 2, 100, -100):
            for signs in product((-1, 1), repeat=5):
                b1, b2, a1, a2, rate = signs
                x = nominal - (b2 - b1)
                y = nominal + delta - (a2 - a1) - rate
                assert abs(abs(y) - abs(x)) <= abs(y - x) <= abs(delta) + width
                assert abs(y - x) >= max(0, abs(delta) - width)
        assert abs(abs(delta) - abs(0)) == abs(delta)
    print("Constructed zero, small and +/-15 ms contrasts: bound and threshold OK")


def replay(path):
    rows = t.run(path)["proxy"]
    ok = [r for r in rows if r["stage"] == "scored"]
    assert (len(rows), len(ok)) == (17, 8)
    assert len({r["group"] for r in ok}) == 1
    print("T02 dual nominated / scored:", len(rows), len(ok))
    for group in DATES:
        print(group, sum(r["group"] == group for r in rows),
              sum(r["group"] == group for r in ok))
    ms = [r["metrics"] for r in ok]
    maximum = max(abs(m["lag_delta"]) for m in ms) * 1000
    assert maximum == D(".600")
    print(f"Scored max shift (ms) {maximum:.6f}")
    for key, expected in (("end", "248.892"), ("emission", "248.929")):
        loss = mean(m[key] * 1000 for m in ms)
        assert f"{loss:.3f}" == expected
        print(key, f"MAE (ms) {loss:.6f}")
    for m in ms:
        assert abs(m["end"] - m["emission"]) <= abs(m["lag_delta"])
    print("Both pulse checks on scored:", sum(r["pulse_size_support"] for r in ok))
    examples()


@dataclass(frozen=True)
class Pair:
    group: str
    ids: tuple
    span: D
    lag: D
    before: D
    consistent: bool
    pulse: bool

    def robust(self, ppm=50):
        return abs(self.lag) >= 10 + allowance(self.span, ppm)


def contrast(x, y, links, support):
    a, b = links[x.line], links[y.line]
    assert x.tag == y.tag and a.tag == b.tag
    assert y.start > x.end and b.start > a.end
    span = b.end - a.end
    lag = ((y.end - x.end) - span) * 1000
    before = 1000 * ((y.clicks[-2] - x.clicks[-2]) - (b.clicks[-2] - a.clicks[-2]))
    stable = all(abs((m.end - m.clicks[-2]) - (n.end - n.clicks[-2])) <= D(".002")
                 for m, n in ((x, a), (y, b)))
    if stable:
        assert abs(lag - before) <= 4
    return Pair(t.GROUP[x.tag[:3]], (x.line, y.line), span, lag, before, stable,
                support[x.line] and support[y.line])


def cap(seq):
    return min(len(seq), len({k for r in seq for k in r.ids}) // 2)


def summarize(label, seq, details=False):
    print(label)
    print("group edges pulse max_ms max_upper50_ms nominal robust50 cap50 "
          "robust100 cap100 robust50_pulse")
    for group in ["total"] + DATES:
        pool = [s for s in seq if group == "total" or s.group == group]
        if not pool:
            print(group, 0)
            continue
        maxlag = max(abs(p.lag) for p in pool)
        upper = max(abs(p.lag) + allowance(p.span) for p in pool)
        r = [p for p in pool if p.robust()]
        wide = [p for p in pool if p.robust(100)]
        print(group, len(pool), sum(p.pulse for p in pool),
              f"{maxlag:.6f}", f"{upper:.6f}",
              sum(abs(p.lag) >= 10 for p in pool), len(r), cap(r),
              len(wide), cap(wide), sum(p.pulse for p in r))
        if details:
            stable = [p for p in pool if p.consistent]
            confirm = [p for p in r if p.lag * p.before > 0 and abs(p.before) >= 10]
            print("  final_ICI_ok / nominal / robust50 / cap50:",
                  len(stable), sum(abs(p.lag) >= 10 for p in stable),
                  sum(p.robust() for p in stable), cap([p for p in stable if p.robust()]))
            print("  robust50 with same signed >=10 ms penultimate / cap50:",
                  len(confirm), cap(confirm))


def prepare(path):
    blocks, _ = t.load(path)
    attach = t.attachment()
    by_tag, links, singles, _, _ = t.paired(blocks, attach)
    marks = {m.line: m for group in blocks.values() for m in group}
    support = {k: t.pulse_pass(marks[k], a, by_tag, singles) for k, a in links.items()}
    return blocks, attach, links, marks, support


def alternatives(path):
    blocks, attach, links, _, support = prepare(path)
    greedy, lookup, population = set(), {}, []
    for group in blocks.values():
        cues, _ = t.local_cues(group, attach)
        for row in t.pair_cues(cues, group, attach, links):
            if row["stage"] != "mate_overlap_or_clock":
                greedy.add(tuple(row["cues"]))
        candidates = [c for c in cues if c.mark.line in links]
        population.extend(candidates)

        def stratum(c):
            mate = links[c.mark.line]
            return c.mark.role, c.phase, mate.tag, mate.rec, mate.bout

        for (i, c), (j, d) in combinations(enumerate(candidates), 2):
            if stratum(c) != stratum(d):
                continue
            x, y = c.mark, d.mark
            a, b = links[x.line], links[y.line]
            ratio = d.period / c.period
            if not (y.start > x.end and y.start - x.start <= 30 and
                    D(2) / 3 <= ratio <= D("1.5") and b.start > a.end and
                    t.attached(a.tag, a.start, b.end, attach)):
                continue
            adj = all(stratum(e) != stratum(c) for e in candidates[i+1:j])
            pair = contrast(x, y, links, support)
            (sx, u), (sy, v) = (t.outcome(cue, group, attach) for cue in (c, d))
            scored = sx == sy == "scored" and u.line != v.line
            if scored:
                start_span = v.start - u.start
                err_b = abs(start_span - (y.end - x.end))
                err_a = abs(start_span - pair.span)
                assert abs(err_b - err_a) * 1000 <= abs(pair.lag)
            assert pair.ids not in lookup
            lookup[pair.ids] = (adj, scored, pair)
    verify = module("te_verify", HERE / "te_verify.py").verify
    assert verify(blocks, attach, links) == {
        k: (adj, ok, p.lag) for k, (adj, ok, p) in lookup.items()}
    assert all(lookup[k][0] for k in greedy)
    print("Eligible linked cues / greedy past mate screens / independent match:",
          len(population), len(greedy), "yes")
    for label, adjacent in (("Adjacent", True), ("Any compatible", False)):
        eligible = [(ok, p) for adj, ok, p in lookup.values() if adj or not adjacent]
        summarize(label + " before endpoint", [p for _, p in eligible])
        summarize(label + " with both starts", [p for ok, p in eligible if ok])


def relax(path):
    _, attach, links, marks, support = prepare(path)
    directed = defaultdict(list)
    for n, mate in links.items():
        x = marks[n]
        if t.attached(x.tag, x.start, x.end, attach):
            directed[x.tag, mate.tag].append(x)
    short, all_pairs = [], []
    for group in directed.values():
        for x, y in combinations(sorted(group, key=lambda m: m.start), 2):
            a, b = links[x.line], links[y.line]
            if x.end >= y.start or a.end >= b.start:
                continue
            if not (t.attached(x.tag, x.start, y.end, attach) and
                    t.attached(a.tag, a.start, b.end, attach)):
                continue
            pair = contrast(x, y, links, support)
            all_pairs.append(pair)
            if y.start - x.start <= 30:
                short.append(pair)
    print("Opposite-credit links / also B-attached:", len(links),
          sum(map(len, directed.values())))
    summarize("Relaxed within 30 s", short, True)
    summarize("Relaxed across uninterrupted deployment", all_pairs, True)


if __name__ == "__main__":
    _, file, mode = sys.argv
    if mode == "replay":
        replay(Path(file))
    elif mode == "pairs":
        alternatives(Path(file))
    elif mode == "relax":
        relax(Path(file))
    else:
        raise SystemExit("Choose replay, pairs or relax")
