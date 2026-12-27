"""OA-02. Hindsight feasibility and change of coverage. No refitted field rule."""
from collections import Counter, defaultdict
import sys

from overlap_alarm import (DEV, BOTH, calibrate, panel, read, score, show, summarize,
                           synthetic)


def frontier(held, mode):
    by_margin = defaultdict(list)
    required = Counter(v["day"] for v in held if v["overlap"])
    assert set(required) == {"091", "119"}
    for v in held:
        margin, assignment = score(v[mode], mode)
        if margin > 0 and assignment is not None:
            by_margin[margin].append(v)
    # A strict nonnegative cutoff admits a whole score level or none of it.
    exact, err = Counter(), 0
    points = []
    for margin in sorted(by_margin, reverse=True):
        for v in by_margin[margin]:
            a = score(v[mode], mode)[1]
            if v["overlap"] and a == v["target"]:
                exact[v["day"]] += 1
            else:
                err += 1
        points.append((exact["091"], exact["119"], err))
    direct = set()
    for cut in {0, *by_margin}:
        rows = [summarize([v for v in held if v["day"] == d], mode, (cut, 0), "alarm")
                for d in ("091", "119")]
        total = summarize(held, mode, (cut, 0), "alarm")
        direct.add((rows[0][2], rows[1][2], sum(total[3:])))
    assert direct == {(0, 0, 0), *points}
    zero = max((a+b for a, b, e in points if not e), default=0)
    ninety = max((a+b for a, b, e in points if a+b >= 9*e), default=0)
    minimum = min((e for a, b, e in points if 2*a >= required["091"] and
                   2*b >= required["119"]), default="impossible")
    print("best correct at zero errors, at P>=.90, fewest errors for half each", zero, ninety, minimum)
    print("attainable correct 091,119 and errors", " ".join(show(p) for p in sorted(direct)))


def main(reader, path):
    if not __debug__:
        raise RuntimeError("Enable assertions")
    synthetic()
    all_views = read(reader, path)
    confirmed = [v for v in all_views if v["paired"]]
    print("N,overlap,correct,false-single,false-sequential,wrong-split")
    for complete, mode in ((True, BOTH[0]), (True, BOTH[1]), (False, BOTH[0])):
        subset = panel(confirmed, complete)
        gate = calibrate(subset, mode)
        print("complete" if complete else "all timing", mode, "margin", gate[0])
        held = [v for v in subset if v["day"] != DEV]
        print("paired held", show(summarize(held, mode, gate, "alarm")))
        if not complete:
            assert summarize(held, mode, gate, "always")[1:3] == (13, 12)
        frontier(held, mode)
        broader = panel(all_views, complete)
        for d in sorted({v["day"] for v in all_views}):
            part = [v for v in broader if v["day"] == d]
            print("any", d, show(summarize(part, mode, gate, "alarm")))
        test = [v for v in broader if v["day"] != DEV]
        extra = [v for v in test if not v["paired"]]
        z = summarize(test, mode, gate, "alarm")
        y = summarize(extra, mode, gate, "alarm")
        assert z == tuple(a+b for a, b in zip(y, summarize(held, mode, gate, "alarm")))
        print("any held", show(z), "additional only", show(y))
    print("Enumerations, direct threshold sweeps and subset sums verified.")


if __name__ == "__main__":
    main(*sys.argv[1:])
