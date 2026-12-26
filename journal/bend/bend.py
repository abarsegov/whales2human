"""How much too large does the straight-path formula make a distance, in the water of each month? python3 bend.py

A whale at a true distance and height over the floor, all sound paths through the water of profiles.csv (GoMOFS, NOAA, 2025, mean of the month, prof.py), and the formula
delay x speed / (1/cos(later height) - 1/cos(first height)) on every pair of arrivals that ../../experiments/gulf-water/late.py would take. Four heights over the floor.
Middle, and in brackets the smallest and largest, of formula over truth."""
import csv

import numpy as np

from ladders import ladder_table

g = np.arange(0, 241, 5.)
V = {}
for x in csv.DictReader(open("profiles.csv")):
    V.setdefault((x["place"], int(x["month"])), []).append(float(x["sound_speed_m_s"]))
r, m = np.array([1500., 2500, 4000, 6000, 9000]), np.array([40., 100, 160, 215])
for place, H in (("jordan", 239.), ("second", 236.)):
    for mo in (1, 2, 3, 4, 5, 6, 8, 10, 12):
        c = np.array(V[place, mo])
        t, e = ladder_table(g, c, H, r, m, paths=14)
        line = []
        for a in range(len(r)):
            q = []
            for b in range(len(m)):
                f = np.flatnonzero(np.isfinite(t[a, b]))
                if len(f) < 2:
                    continue
                f = f[np.argsort(t[a, b][f])]
                for k in f[1:]:
                    lag, E0, E1 = t[a, b, k] - t[a, b, f[0]], e[a, b, f[0]], e[a, b, k]
                    if .012 < lag < .4 and E1 - E0 > 6 and 6 < E1 < 60 and E0 < 8:
                        q.append((1482 * lag / (1 / np.cos(np.radians(E1)) - 1 / np.cos(np.radians(max(E0, 0))))) / r[a])
            line.append(f"{r[a] / 1000:g} km {np.median(q):.2f} ({min(q):.2f}-{max(q):.2f})" if q else f"{r[a] / 1000:g} km -")
        print(f"{place} month {mo:2d}, speed at 5, 50, 100, 200 m {np.interp([5, 50, 100, 200], g, c).round(0).astype(int).tolist()}: " + ", ".join(line))
