"""OC-06. Fixed-program check on the already counted packets."""
import json
from pathlib import Path
from statistics import mean, median
import sys


def score(root, tag, choice, keys):
    blocks = json.loads((root / f"{tag}.json").read_text())
    rates = []
    bjoint = sjoint = total = 0
    for n, b, both in blocks.values():
        length, bins = both[choice]
        assert sum(v[3] for v in bins.values()) == b-length
        ticks = sum(bins[k][1] for k in keys)
        saved = sum(bins[k][2] for k in keys)
        bjoint += sum(bins[k][3] for k in keys)
        sjoint += saved
        total += ticks
        if ticks:
            rates.append(8*saved/ticks)
    return mean(rates), len(rates), total, bjoint, sjoint, bjoint-sjoint


def main(root):
    for choice, name in enumerate(("north", "south")):
        for keys in (("single", "both", "tied"), ("both", "tied"), ("both",)):
            print(name, "+".join(keys))
            rate, blocks, ticks, bj, sj, bs = score(root, "real", choice, keys)
            print("real bpe blocks events B-J S-J B-S bytes", f"{rate:+.7f}", blocks, ticks, bj, sj, bs)
            neg, pos = [[score(root, f"{kind}-{i}", choice, keys)[0] for i in range(710,720)]
                        for kind in ("null","planted")]
            for label, values in (("null",neg),("planted",pos)):
                print(label, "min median max",
                      *(f"{x:+.7f}" for x in (min(values), median(values), max(values))))
            above = sum(x > max(neg) for x in pos)
            print("above", above, "sensitive", above>=8 and median(pos)>max(neg),
                  "real above max null", rate>max(neg))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
