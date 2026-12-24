"""The main number of plan.md again, written from its text with plain loops. python3 recount.py"""
import csv, gzip, math, random
from collections import defaultdict

W = [dict(r, **{k: float(r[k]) for k in ("start", "end", "bearing", "pace")}) for r in csv.DictReader(gzip.open("whales.csv.gz", "rt"))]
by = defaultdict(list)
for w in W:
    by[w["recorder"]].append(w)
P = []
for v in by.values():
    mean = math.fsum(w["pace"] for w in v) / len(v)
    for w in v:
        w["z"], w["m"], w["n"] = w["pace"] - mean, (w["start"] + w["end"]) / 2, [0, 0]
    v.sort(key=lambda w: w["m"])
    for a, x in enumerate(v):
        for y in v[a + 1:]:
            lag = y["m"] - x["m"]
            if lag > 2:
                break
            turn = abs(x["bearing"] - y["bearing"]) % 360
            if min(turn, 360 - turn) < 60:
                continue
            if x["recording"] == y["recording"]:
                if min(x["end"], y["end"]) - max(x["start"], y["start"]) < 1 / 60 - 1e-6:
                    continue
                kind = 0
            elif lag >= 1 / 6:
                kind = 1
            else:
                continue
            x["n"][kind] += 1
            y["n"][kind] += 1
            P.append((x, y, lag, kind))
S = defaultdict(lambda: [0.0] * 10)
for x, y, lag, kind in P:
    w, p, q = 1 / math.sqrt(x["n"][kind] * y["n"][kind]), x["z"] * y["z"], (x["z"] ** 2 + y["z"] ** 2) / 2
    s = S[x["recorder"], int(x["m"] // 24)]
    for i, u in enumerate((w, w * p, w * lag, w * lag * lag, w * lag * p) if kind else (0, 0, 0, 0, 0, w, w * p)):
        s[i] += u
    s[7] += w * q
    s[8] += w


def adds(days):
    t = [math.fsum(S[d][i] for d in days) for i in range(9)]
    b = (t[4] - t[2] * t[1] / t[0]) / (t[3] - t[2] ** 2 / t[0])
    return (t[6] / t[5] - (t[1] - b * t[2]) / t[0]) / (t[7] / t[8])


D = list(S)
random.seed(1)
r = sorted(adds(random.choices(D, k=len(D))) for _ in range(2000))
print(f"{len(by)} deployments, {sum(k == 0 for *_, k in P)} and {sum(k == 1 for *_, k in P)} pairs: the moment adds {adds(D):+.3f} ({r[49]:+.3f} to {r[1949]:+.3f})")
