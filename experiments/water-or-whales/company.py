"""Are lone whales and whales in company alike in speed? The lone ones stand in for the others in plan.md.

    python3 company.py look TABLE.csv.gz WORK [WORK ...]     WORK of ../pacific-boxes/together.py track, with its clicks. Writes TABLE beside a line for every track
    python3 company.py compare TABLE.csv.gz

A whale drifts past the recorder by speed / distance. If both groups drift equally fast and are equally far away, they are equally fast. Distance is not measured. A whale five times
as far away is heard about 14 dB weaker by spreading alone, and flatter. So the loudness of the louder clicks (90%, level of the hydrophone, not of the whale) and how steeply they come in are compared.
Intervals from drawing runs of dates again."""
import csv
import gzip
import pickle
import sys
from pathlib import Path

import numpy as np

import lone
import together as T
from together import L, far
import archive as A
import box


def look(table, *works):
    out = []
    for work in map(Path, works):
        r = pickle.load(open(work / "together.pkl", "rb"))
        box.use(A.PLACES[r["place"]])
        parts, cal = dict(T.blocks(work)), r["cal"]
        for stamp, whales in r["files"].items():
            d, u = L.directions(T.rows(parts[stamp]), cal, box.SNR)
            d, u = d[d[:, 8] < far.KHZ], u[d[:, 8] < far.KHZ]
            t, az, el = d[:, 0], far.turn(box.bearing(u, cal["up"])), np.degrees(np.arcsin(np.clip(u @ cal["up"], -1, 1)))
            for i, w in enumerate(whales):
                m = (t > w[0, 0] - 30) & (t < w[-1, 0] + 30)
                m[m] = abs(far.turn(az[m] - np.interp(t[m], w[:, 0], w[:, 1]))) < T.HALF
                if m.any():
                    out.append((T.name(r["place"], stamp)[0], i, m.sum(), f"{np.percentile(d[m, 1] + d[m, 5], 90):.1f}", f"{np.median(d[m, 5]):.1f}", f"{np.median(el[m]):.1f}"))
    with gzip.open(table, "wt", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("recording,whale,clicks,level_db,noise_db,steepness".split(","))
        w.writerows(out)


def compare(tracks, table, reps=10000):
    more = {(r["recording"], int(r["whale"])): (float(r["level_db"]), float(r["noise_db"]), abs(float(r["steepness"]))) for r in csv.DictReader(gzip.open(table, "rt"))}
    r = [(x, more[x[0]]) for x in lone.every([tracks]) if x[0] in more]
    with_, run = np.array([x[7] for x, _ in r]), np.array([x[6] for x, _ in r])
    rng = np.random.default_rng(1)
    of = {k: np.flatnonzero(run == k) for k in np.unique(run)}
    draws = [np.concatenate([of[k] for k in rng.choice(list(of), len(of))]) for _ in range(reps)]
    print(f"{with_.sum()} tracks in company, {(~with_).sum()} alone")
    k, dB = np.array([abs(x[3]) for x, _ in r]), np.array([m[0] for _, m in r])
    faster = lambda i: np.median(k[i][~with_[i]]) / np.median(k[i][with_[i]]) * 10 ** ((np.median(dB[i][with_[i]]) - np.median(dB[i][~with_[i]])) / 20)
    d = [faster(i) for i in draws if with_[i].any() and (~with_[i]).any()]
    print(f"  speed of lone whales by that of whales in company, drift times distance, distance from loudness: {faster(np.arange(len(k))):.2f} ({np.percentile(d, 2.5):.2f} to {np.percentile(d, 97.5):.2f})")
    print(f"  lone whales louder at the whale by {20 * np.log10(2.5 / np.percentile(d, 97.5)):+.1f} dB would bring the upper end to 2.5")
    for name, q in (("drift, degrees a minute", [abs(x[3]) for x, _ in r]), ("level of the louder clicks, dB", [m[0] for _, m in r]), ("noise, dB", [m[1] for _, m in r]), ("steepness, degrees", [m[2] for _, m in r])):
        q = np.array(q)
        d = np.array([np.median(q[k][~with_[k]]) - np.median(q[k][with_[k]]) for k in draws if with_[k].any() and (~with_[k]).any()])
        print(f"  {name:32s} company {np.median(q[with_]):7.3f}   alone {np.median(q[~with_]):7.3f}   alone minus company {np.median(q[~with_]) - np.median(q[with_]):+.3f} ({np.percentile(d, 2.5):+.3f} to {np.percentile(d, 97.5):+.3f})")


if __name__ == "__main__":
    dict(look=look, compare=compare)[sys.argv[1]](*sys.argv[2:])
