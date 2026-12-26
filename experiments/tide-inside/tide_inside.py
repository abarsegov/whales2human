"""Do sperm whales inside the Gulf of Maine go along with the tide? See plan.md

    python3 tide_inside.py count TABLE [KNOWN]      whales, days and stretches of dates, nothing about how they move
    python3 tide_inside.py power TABLE [KNOWN]      blind: speeds dealt out again among days, then carried by a part of the tide
    python3 tide_inside.py score TABLE [KNOWN]      the planned score. With KNOWN (known-dates.csv) only dates on which nobody had seen a whale at that place
    python3 tide_inside.py after TABLE [KNOWN]      what the plan names, no vote
    python3 tide_inside.py sizes TABLE              blind: what would so and so many whales show?

TABLE: distances.csv of @lemonleks, or a table with the same columns. A whale's change of bearing times its distance is its speed across the line of sight,
to the right for one who looks from the recorder. We ask how much of the tide across that line is in it."""
import csv
import json
import sys
from pathlib import Path

import numpy as np
from scipy.stats import t as student

HERE = Path(__file__).resolve().parent
TIDES = json.loads((HERE / "tides.json").read_text())
HOURS = {"M2": 12.4206012, "N2": 12.65834751, "S2": 12.0, "K1": 23.93447213, "O1": 25.81933871}
PLACE = {"AEON2-507": "second", "AEON2ECS-507": "second", "AE22023-705": "second", "AEON4-504": "jordan", "AEON4JOB-929": "jordan"}
NAME = {"second": "85 km inside", "jordan": "Jordan Basin"}
OWN, WAY, CUT, LONG, ENOUGH = 0.5, 0.3, 1.5, 7, 0.5       # m/s: a whale's own speed on either axis, a way that all of a stretch share; cut; days in a stretch; least power for a score


def hour(s):
    return (np.datetime64(f"{s[:4]}-{s[4:6]}-{s[6:8]}T{s[9:11]}:{s[11:13]}:{s[13:15] or '00'}") - np.datetime64("2020-01-01")) / np.timedelta64(1, "h")


def rows(path):
    return [r for r in csv.DictReader(open(path)) if r["distance"] and r["compass"]]


class Whales:
    def __init__(self, table, place, known=None, column="distance", kind="mean", late=0.0, keep=lambda r: True, off=0):
        old = {np.datetime64(f"{r['date'][:4]}-{r['date'][4:6]}-{r['date'][6:]}") + np.timedelta64(k, "D") for r in csv.DictReader(open(known)) if r["place"] == place for k in range(-off, off + 1)} if known else set()
        r = [x for x in rows(table) if PLACE.get(x["recorder"], x.get("place")) == place and np.datetime64(f"{x['recording'][:4]}-{x['recording'][4:6]}-{x['recording'][6:8]}") not in old and x[column] and keep(x)]
        r.sort(key=lambda x: (x["recorder"], x["recording"], int(x["whale"])))
        lo, hi, d, self.b = (np.array([float(x[k]) for x in r]) for k in ("from", "to", column, "compass"))
        self.b, self.ear = np.radians(self.b), np.array([x["recorder"] for x in r])
        self.h = np.array([hour(x["recording"]) for x in r]) + (lo + hi) / 120
        self.day, self.d = np.floor(self.h / 24).astype(int), d
        turn = np.radians(np.array([float(x["turn_deg_min"]) for x in r])) / 60
        self.v = np.clip(turn * d, -CUT, CUT)
        self.e = np.radians(0.4 / np.maximum(hi - lo, 1)) / 60 * d                # a bearing changes to 0.4 degrees over the time heard, the middle of our own tables
        self.x = self.right(self.tide(place, kind, self.h + late))
        self.unit, last, n = np.zeros(len(r), int), None, -1                      # stretches: dates one after another, at most seven, of one recorder
        for i in np.lexsort((self.h, self.ear)):
            now = self.ear[i], self.day[i]
            if last is None or now[0] != last[0] or now[1] - last[1] > 1 or now[1] - start >= LONG:
                n, start = n + 1, now[1]
            self.unit[i], last = n, now

    def right(self, w):
        return w.real * np.cos(self.b) - w.imag * np.sin(self.b)

    @staticmethod
    def tide(place, kind, h):
        """without its steady part, east + i north, m/s"""
        u, v = (sum(TIDES[place][kind][k][n][0] * np.cos(2 * np.pi * h / p) + TIDES[place][kind][k][n][1] * np.sin(2 * np.pi * h / p) for n, p in HOURS.items()) for k in "uv")
        return u + 1j * v

    def parts(self, v, way=None):
        """numerator and denominator of the share by stretches. All whales of a stretch may have a steady way of their own, drawn towards 0"""
        n, way = self.unit.max() + 1, WAY if way is None else way
        num, den, a = np.zeros(n), np.zeros(n), np.column_stack([np.cos(self.b), -np.sin(self.b)])
        for u in range(n):
            k = self.unit == u
            s = np.linalg.solve(np.diag(OWN ** 2 + self.e[k] ** 2) + way ** 2 * a[k] @ a[k].T, np.column_stack([v[k], self.x[k]]))
            num[u], den[u] = self.x[k] @ s
        return num, den


def answer(num, den, n=4000, seed=5):
    """share, 95% from stretches drawn again, widened for few and unequal ones"""
    k = np.random.default_rng(seed).integers(len(num), size=(n, len(num)))
    lo, hi = np.percentile(num[k].sum(1) / den[k].sum(1), [2.5, 97.5])
    mid, worth = num.sum() / den.sum(), den.sum() ** 2 / (den ** 2).sum()
    wide = float(student.ppf(0.975, max(worth - 1, 1))) / 1.96
    return mid, mid - (mid - lo) * wide, mid + (hi - mid) * wide, worth


def dealt(W, rng, share):
    """each whale gets the speed of a whale of the same recorder three days away or more, and goes along with a part of the tide"""
    v = np.array([W.v[rng.choice(np.flatnonzero((W.ear == W.ear[i]) & (abs(W.day - W.day[i]) >= 3)))] if ((W.ear == W.ear[i]) & (abs(W.day - W.day[i]) >= 3)).any() else rng.normal(0, OWN) for i in range(len(W.v))])
    return np.clip(v + share * W.x, -CUT, CUT)


def power(W, share, n=200, seed=1):
    rng = np.random.default_rng(seed)
    q = np.array([answer(*W.parts(dealt(W, rng, share)), 400, i)[:3] for i in range(n)])
    return q[:, 0].mean(), np.mean(q[:, 1] > 0), np.mean(q[:, 2] < 1), np.mean((q[:, 1] <= share) & (q[:, 2] >= share))


def tell(name, W):
    m, lo, hi, worth = answer(*W.parts(W.v))
    print(f"{name}: {len(W.v)} whales in {W.unit.max() + 1} stretches, worth {worth:.1f} equal ones, go along with {m:.2f} ({lo:.2f} to {hi:.2f}) of the tide")
    return lo, hi


def main(what, table, known=None):
    for place in NAME:
        W = Whales(table, place, known)
        if len(W.v) < 10:
            print(f"{NAME[place]}: {len(W.v)} whales, not enough")
            continue
        if what == "count":
            num, den = W.parts(W.v * 0)
            print(f"{NAME[place]}: {len(W.v)} whales on {len(set(zip(W.ear, W.day)))} dates in {W.unit.max() + 1} stretches, worth {den.sum() ** 2 / (den ** 2).sum():.1f} equal ones, by recorder {dict(zip(*map(np.ndarray.tolist, np.unique(W.ear, return_counts=True))))}."
                  f" Tide across the line of sight {np.sqrt(np.mean(W.x ** 2)):.2f} m/s in the mean, distance in the middle {np.median(W.d) / 1000:.1f} km")
        if what == "power":
            for share in (0, 0.25, 0.5, 1):
                print("{}: carried by {} of the tide, found {:.2f}, above 0 in {:.0%}, below 1 in {:.0%}, holds the truth in {:.0%}".format(NAME[place], share, *power(W, share)))
        if what == "score":
            if power(W, 0.5)[1] < ENOUGH:
                print(f"{NAME[place]}: TOO FEW, half of the tide would be seen in less than {ENOUGH:.0%}. Not scored")
                continue
            lo, hi = tell(NAME[place], W)
            print("    BY THE RULE:", "NOT SHOWN" if lo <= 0 else "WITH THE TIDE" + (", LESS THAN IN FULL" if hi < 1 else ""))
        if what == "after":
            tell(f"{NAME[place]}, as planned", W)
            if known:
                for name, dates, off in (("also on known dates", None, 0), ("three days or more from a known date", known, 2)):
                    Q = Whales(table, place, dates, off=off)
                    tell(f"    {name}", Q) if len(Q.v) > 30 else print(f"    {name}: {len(Q.v)} whales, not enough")
            num, den = W.parts(W.v)
            top = int(den.argmax())
            print("    without the heaviest stretch {:.2f} ({:.2f} to {:.2f})".format(*answer(np.delete(num, top), np.delete(den, top))))
            print("    no way of their own for a stretch {:.2f} ({:.2f} to {:.2f})".format(*answer(*W.parts(W.v, 0))), "| a stronger one {:.2f} ({:.2f} to {:.2f})".format(*answer(*W.parts(W.v, 0.6))))
            for column in ("low", "high"):
                tell(f"    distances: {column} limit", Whales(table, place, known, column))
            tell("    only sure distances", Whales(table, place, known, keep=lambda r: r["sure"] == "yes"))
            tell("    tide of the strongest level", Whales(table, place, known, kind="top"))
            for k in np.unique(W.ear):
                tell(f"    {k} alone", Whales(table, place, known, keep=lambda r: r["recorder"] == k))
            for half, months in (("December to May", (12, 1, 2, 3, 4, 5)), ("June to November", (6, 7, 8, 9, 10, 11))):
                if sum(int(r["recording"][4:6]) in months and PLACE.get(r["recorder"], r.get("place")) == place for r in rows(table)) > 30:
                    tell(f"    {half}", Whales(table, place, known, keep=lambda r: int(r["recording"][4:6]) in months))
            for late in (-6.2, -3.1, -1, 1, 3.1, 6.2):
                tell(f"    tide of {late:+} hours", Whales(table, place, known, late=late))


def sizes(table):
    rng = np.random.default_rng(2)
    for place in NAME:
        W = Whales(table, place)
        for n in (100, 200, 400, 800):
            out = []
            for k in range(60):
                order = rng.permutation(W.unit.max() + 1)
                size = np.bincount(W.unit)[order].cumsum()
                keep = set(order[:np.searchsorted(size, n) + 1])
                Q = Whales.__new__(Whales)
                g = np.array([u in keep for u in W.unit])
                for a in ("b", "ear", "h", "day", "v", "e", "x"):
                    setattr(Q, a, getattr(W, a)[g])
                Q.unit = np.unique(W.unit[g], return_inverse=True)[1]
                out.append(answer(*Q.parts(dealt(Q, rng, 0.5)), 400, k)[1] > 0)
            print(f"{NAME[place]}, {n} whales in whole stretches drawn from the known ones, carried by half of the tide: above 0 in {np.mean(out):.0%}", flush=True)


if __name__ == "__main__":
    sizes(sys.argv[2]) if sys.argv[1] == "sizes" else main(*sys.argv[1:])
