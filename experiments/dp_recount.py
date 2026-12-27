"""Independent, scalar reconstruction of the strict depth learner's cases."""
import csv
import gzip
import math
from datetime import datetime
from pathlib import Path

import numpy as np


def mean(values):
    values = [x for x in values if math.isfinite(x)]
    return sum(values) / len(values) if values else math.nan


def recount(folder):
    result = {}
    for name in ("2018-2019", "2017-2018", "2019-2020"):
        tracks = {}
        with gzip.open(Path(folder) / (name + ".csv.gz"), "rt", newline="") as f:
            for row in csv.DictReader(f):
                key = (row["recording"], row["whale"])
                t = tracks.setdefault(key, {"depth": {}, "bearing": {}, "range": {}})
                t["site"] = row["site"] + row["recording"].split(".")[0]
                m = int(row["minute"])
                if m < 30:
                    t["range"][m] = float(row["range"])
                    if row["depth"]:
                        t["depth"][m] = float(row["depth"])
                        t["bearing"][m] = float(row["bearing"])
        for (rec, whale), t in tracks.items():
            t["rec"], t["whale"] = rec, whale
            t["hour"] = (datetime.strptime(rec.split(".")[1], "%Y%m%dT%H%M%SZ") - datetime(2017, 1, 1)).total_seconds() / 3600
            t["average"] = mean(t["depth"].values())
            t["end"] = t["hour"] + ((max(t["depth"]) + 1) / 60 if t["depth"] else 99)
        all_tracks = list(tracks.values())
        for t in all_tracks:
            previous = [u["average"] for u in all_tracks if u["site"] == t["site"] and u["rec"] != t["rec"] and u["end"] <= t["hour"] + 1e-6 and u["hour"] >= t["hour"] - 720 and math.isfinite(u["average"])]
            t["center"] = mean(previous) if len(previous) >= 5 else math.nan
        rng = np.random.default_rng(2)
        for site in sorted({t["site"] for t in all_tracks}):
            group = [t for t in all_tracks if t["site"] == site]
            for t in group:
                here = [u for u in group if u is not t and u["rec"] == t["rec"]]
                other = sorted({u["rec"] for u in group if abs(u["hour"] - t["hour"]) >= 72})
                if not here or not other:
                    continue
                chosen = rng.choice(other)
                strange = [u for u in group if u["rec"] == chosen]

                def past(u, m):
                    distance = mean(u["range"].get(k, math.nan) for k in (m - 2, m - 1))
                    if not distance <= 3500:
                        return math.nan
                    return mean(u["depth"].get(k, math.nan) - u["center"] for k in (m - 2, m - 1))

                def bearing(u, m):
                    return mean(u["bearing"].get(k, math.nan) for k in (m - 2, m - 1))

                for m in range(1, 28):
                    own = past(t, m)
                    target = mean(t["depth"].get(k, math.nan) - t["center"] for k in (m + 1, m + 2))
                    if not (math.isfinite(own) and math.isfinite(target)):
                        continue
                    bt = bearing(t, m)
                    eligible = []
                    for u in here:
                        p = past(u, m)
                        angle = abs((bearing(u, m) - bt + 180) % 360 - 180)
                        if math.isfinite(p) and angle >= 15:
                            eligible.append((angle, u, p))
                    if not eligible or not any(math.isfinite(past(u, m)) for u in strange):
                        continue
                    angle, nearest, neighbor_past = min(eligible, key=lambda item: item[0])
                    gap = (nearest["depth"].get(m - 1, math.nan) - nearest["center"] - (t["depth"].get(m - 1, math.nan) - t["center"]))
                    result[(name, t["rec"], t["whale"], m)] = (target, own, gap, neighbor_past, angle)
    return result


if __name__ == "__main__":
    from collections import Counter
    print(dict(Counter(k[0] for k in recount(Path(__file__).parent / "forecast"))))
