"""tides.json: five tides of NOAA's model GoMOFS at two places inside the Gulf, true east and north, m/s

    python3 tides.py currents.csv.gz

currents.csv.gz is in experiments/gulf-water of pull request 3410: the model's currents every third hour of every fourth day of 2025, mean of 100 to 200 m and strongest level below 50 m. Time in hours since 2020."""
import csv
import gzip
import json
import sys
from pathlib import Path

import numpy as np

from tide_inside import HOURS

out = {}
for place in ("second", "jordan"):
    r = [x for x in csv.DictReader(gzip.open(sys.argv[1], "rt")) if x["place"] == place]
    t = np.array([(np.datetime64(x["time"]) - np.datetime64("2020-01-01")) / np.timedelta64(1, "h") for x in r])
    X = np.column_stack([np.ones(len(t))] + [g(2 * np.pi * t / p) for p in HOURS.values() for g in (np.cos, np.sin)])
    out[place] = {}
    for kind in ("mean", "top"):
        out[place][kind] = {}
        for u, n in (("u", "east"), ("v", "north")):
            y = np.array([float(x[f"{kind}_{n}"]) for x in r])
            b = np.linalg.lstsq(X[np.isfinite(y)], y[np.isfinite(y)], rcond=None)[0]
            out[place][kind][u] = {k: [round(float(b[1 + 2 * i]), 5), round(float(b[2 + 2 * i]), 5)] for i, k in enumerate(HOURS)}
json.dump(out, open(Path(__file__).with_name("tides.json"), "w"), indent=1)
