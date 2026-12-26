"""Recount the open-code plan with no imports from the scoring programs."""
from fractions import Fraction as F
from pathlib import Path
import json
import sys
import zlib

here = Path(__file__).resolve().parent
cache = Path(sys.argv[1])
price = sum(len(zlib.compress((here / f"{side}.py").read_bytes().replace(b"\r\n", b"\n"), 9))
            for side in ("north", "south"))


def check(data):
    cost, bscore, wins, split = price, F(0), 0, F(0)
    points = sum(n for n, base, md in data.values())
    blockpick = {}
    for group, (n, base, md) in data.items():
        def training_cost(choice):
            return sum(F(other[2][choice][0], other[0]) for name, other in data.items()
                       if name != group)
        k = min(range(2), key=training_cost)
        blockpick[group] = k
        size, buckets = md[k]
        assert sum(c[1] for c in buckets.values()) == n
        saving = sum(c[3] for c in buckets.values())
        assert base-saving == size
        cost += 1-saving
        gain = F(saving-1, n) - F(price, points)
        bscore += gain
        wins += int(gain > 0)
        split += F(sum(c[2] for c in buckets.values()), n)
    return (float(8*bscore/len(data)), -8*cost, wins, sum(blockpick.values()),
            float(8*split/len(data)))


def agree(vals, fields):
    assert len(vals) == len(fields)
    for v, reported in zip(vals, fields):
        assert abs(float(reported)-v) <= 5.01e-8, (v,reported)


def main():
    found = set()
    for name in ("oc03.txt", "oc04.txt"):
        for line in (here/name).read_text().splitlines():
            words = line.split()
            if not words or words[0] not in ("null","planted","real"):
                continue
            if len(words) != (8 if words[0] == "real" else 9):
                continue
            if words[0] != "real" and not words[1].isdigit():
                continue
            tag = "-".join(words[:-7])
            data = json.loads((cache/(tag+".json")).read_text())
            got = check(data)
            least = min(check({b:r for b,r in data.items() if b != k})[0] for k in data)
            agree((*got, least), words[-7:-1])
            assert tag not in found
            found.add(tag)
    assert len(found) == 21 and "real" in found
    print("21 independent rational checks of choice, net rate, total bits, wins,"
          " split rate and worst deletion passed")


if __name__ == "__main__":
    main()
