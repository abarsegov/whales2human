"""rho.csv: how much the measured current at buoy M01, Jordan Basin, is like itself so many hours later

    python3 rho.py M01-currents.csv.gz

Mean of 100 to 200 m, east and north. 1 is the same, 0 no relation, -1 the opposite way."""
import csv
import gzip
import sys
from pathlib import Path

import numpy as np

R = list(csv.DictReader(gzip.open(sys.argv[1], "rt")))
hour = np.array([(np.datetime64(r["hour_utc"]) - np.datetime64("2020-01-01T00")) / np.timedelta64(1, "h") for r in R]).astype(int)


def curve(east, north):
    w = np.full(hour.max() + 1, np.nan + 0j)
    for h, r in zip(hour, R):
        if r[east] and r[north]:
            w[h] = float(r[east]) + 1j * float(r[north])
    out = []
    for lag in range(31):
        a, b = w[:len(w) - lag], w[lag:]
        k = np.isfinite(a) & np.isfinite(b)
        out.append((a[k] * b[k].conj()).real.sum() / np.sqrt((abs(a[k]) ** 2).sum() * (abs(b[k]) ** 2).sum()))
    return out


levels = {"mean": ("mean_east", "mean_north"), "top": ("top_east", "top_north"), "at_50": ("east_50", "north_50"), "at_200": ("east_200", "north_200")}
C = {k: curve(*v) for k, v in levels.items()}
with open(Path(__file__).with_name("rho.csv"), "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["hours", *C])
    w.writerows([lag, *(f"{C[k][lag]:.3f}" for k in C)] for lag in range(31))
