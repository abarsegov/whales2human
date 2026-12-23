"""One row per station-hour with hunting whales.    python3 hours.py out.csv pace.csv [pace.csv ...]

The inputs are tables of ../adeon/pace.py: one row per whale and recording, with its click pace, the noise and its loudness. Within each deployment the logarithm
of the pace, the noise and the loudness get mean 0 and spread 1, at most 3. count is the number of rows of that hour, up to three recordings an hour."""
import csv
import sys

import numpy as np

rows, seen = {}, set()
for path in sys.argv[2:]:
    for q in csv.DictReader(open(path)):
        if (q["recording"], q["whale"]) in seen:
            continue
        seen.add((q["recording"], q["whale"]))
        month = int(q["recording"].split(".")[1][:6])
        season = "2017-2018" if month < 201811 else "2018-2019" if month < 201911 else "2019-2020" if month < 202012 else "2020-2025"
        rows.setdefault((season, q["station_day"][:-8], q["recording"].split(".")[0]), []).append([float(q["hour"]), np.log(float(q["pace"])), float(q["noise"]), float(q["snr"])])
with open(sys.argv[1], "w") as f:
    f.write("season,station,recorder,hour,count,pace,noise,loudness\n")
    for unit, x in sorted(rows.items()):
        x = np.array(x)
        x[:, 1:] = np.clip((x[:, 1:] - x[:, 1:].mean(0)) / x[:, 1:].std(0), -3, 3)
        for h in np.unique(np.floor(x[:, 0])):
            k = np.floor(x[:, 0]) == h
            f.write(",".join([*unit, f"{h:.0f}", f"{k.sum()}", *(f"{v:.3f}" for v in x[k, 1:].mean(0))]) + "\n")
