"""Second program for the score, written from the words of plan.md before any case of a test year was opened. Shares no code with next_dive.py.

    python3 recount.py FORMULAS.json CASES.csv [CASES ...]"""
import csv
import json
import math
import random
import sys
from collections import defaultdict


def main(formulas, *paths):
    f = json.load(open(formulas))
    rows = [r for p in paths for r in csv.DictReader(open(p)) if int(r["n"]) > 0]
    days = sorted({(r["place"], int(float(r["start"]) // 86400)) for r in rows})
    number, n = {}, -1
    for k, (p, d) in enumerate(days):
        if k == 0 or days[k - 1][0] != p or d - days[k - 1][1] > 1:
            n += 1
        number[p, d] = n
    runs = defaultdict(list)
    for r in rows:
        y, own, others = (math.log(float(r[c])) for c in ("next", "last", "others"))
        a = y - (f["own"][0] + f["own"][1] * own)
        b = y - (f["both"][0] + f["both"][1] * own + f["both"][2] * others)
        runs[number[r["place"], int(float(r["start"]) // 86400)]].append((a * a, b * b))
    gain = [sum(a - b for a, b in g) / math.sqrt(len(g)) for g in runs.values()]
    all_ = sum(sum(a for a, _ in g) / math.sqrt(len(g)) for g in runs.values())
    dice, n = random.Random(7), 20000
    chance = sum(sum(g if dice.random() < .5 else -g for g in gain) >= sum(gain) - 1e-15 for _ in range(n)) / n
    print(f"gain {sum(gain) / all_:+.2%}, chance {chance:.2%}, better in {sum(g > 0 for g in gain)} of {len(gain)} runs, {len(rows)} cases")


if __name__ == "__main__":
    main(*sys.argv[1:])
