"""Second plan: the spacing of the pulses in a click tells two whales apart without any distance. See plan-pulses.md

    python3 marks.py count distances.csv     # marks-count.txt, nothing about which way anything moves
    python3 marks.py power distances.csv     # marks-power.txt, made-up ways at the real places and times
    python3 marks.py score distances.csv     # marks-score.txt

Rules for "one whale" and "two whales" are those of ../who/who.py, fixed in December for another question: less than 0.1 ms apart is one,
more than 0.3 ms apart, with no trace of the other's spacing in either, are two."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "who"))
import other_whales as O  # noqa: E402
import who  # noqa: E402
from other_whales import S  # noqa: E402

SEASONS = {"georges2022": "AEON2-507", "georges2023": "AE22023-705", "georges2024": "AEON2ECS-507", "jordan2022": "AEON4-504", "jordan2023": "AEON4JOB-929"}


def marked(W):
    """gives each whale its row in the table of spacings, if recording and number agree, and the bearing too.
    Both tables count bearings from an arm of the recorder of their own, one maybe the other way round, so one turn and one sense per recorder is found first"""
    n, D, turn = {}, {}, lambda x: (x + 180) % 360 - 180
    for name, ear in SEASONS.items():
        d = D[ear] = who.load(name)
        rows = who.csv.DictReader(open(who.HERE.parent / "aeon" / who.PACE[name][0]))
        key = {(r["recording"].split(".")[-1].rstrip("Z"), r["whale"]): i for i, r in enumerate(r for r in rows if r["station_day"][:-8] == who.PACE[name][1])}
        both = [(w, key[q]) for w in W if w["ear"] == ear and (q := (w["rec"].split(".")[-1].rstrip("Z"), w["id"])) in key]
        here, there = np.array([w["b"] for w, _ in both]), d["bearing"][[i for _, i in both]]
        off = max((there - s * here for s in (1, -1)), key=lambda x: abs(np.exp(1j * np.radians(x)).mean()))
        off = turn(off - np.degrees(np.angle(np.exp(1j * np.radians(off)).mean())))
        off = abs(turn(off - np.median(off)))
        n |= {id(w): i for (w, i), x in zip(both, off) if x < 5}
    return D, n


def kind(D, n, a, b):
    """1 one whale, -1 two whales, 0 cannot say, by the spacing alone"""
    if id(a) not in n or id(b) not in n:
        return 0
    d, i, j = D[a["ear"]], n[id(a)], n[id(b)]
    x, y = d["best"][i], d["best"][j]
    if not (np.isfinite(x[0]) and np.isfinite(y[0])):
        return 0
    if abs(x[0] - y[0]) < who.SAME:
        return 1
    if abs(x[0] - y[0]) > who.OTHER and not who.shows(d["peaks"][i], x[1], y[0]) and not who.shows(d["peaks"][j], y[1], x[0]):
        return -1
    return 0


def sort(W):
    D, n = marked(W)
    later = [(a, b) for a, b in S.later(W, O.HOURS) if a["rec"] != b["rec"] and S.gap(a, b) >= S.APART]
    return D, n, later, np.array([kind(D, n, a, b) for a, b in later])


def main(what, table):
    W = S.read(table)
    D, n, later, k = sort(W)
    two, one = ([p for p, x in zip(later, k) if x == v] for v in (-1, 1))
    P = S.pairs(W)
    if what == "count":
        print(f"{len(W)} whales, {len(n)} found in the table of spacings, {sum(np.isfinite(D[w['ear']]['best'][n[id(w)], 0]) for w in W if id(w) in n)} with a clear one")
        for name, X in (("two whales by their spacing", two), ("one whale", one), ("cannot say", [p for p, x in zip(later, k) if x == 0])):
            print(f"{name}: {len(X)} pairs on {len({a['date'] for a, _ in X})} dates" + (f", stretches worth {S.answer(*S.parts(X, S.stretches(X)), 10)[3]:.1f}" if len(X) > 1 else "") + "".join(f", {S.NAME[q]} {sum(a['place'] == q for a, _ in X)}" for q in S.NAME))
        V = O.read(table)
        D, n = marked(V)
        by, far = {}, O.split(V)[0]
        for w in V:
            by.setdefault((w["ear"], w["rec"]), []).append(w)
        fits = lambda a, b: any(c is not b and S.gap(b, c) >= S.APART and min(b["hi"], c["hi"]) - max(b["lo"], c["lo"]) >= S.TOGETHER and O.between(a, c) <= O.SPEED * 3600 * abs(a["h"] - c["h"]) for c in by[b["ear"], b["rec"]])
        lone = [p for p in far if not fits(*p) and not fits(*p[::-1])]
        for name, X in (("too far apart to be one whale", far), ("  of these, no other whale can be the first or the second one", lone), ("can be one whale by place", O.split(V)[1]), ("heard together, so surely two", S.pairs(V))):
            q = np.array([kind(D, n, a, b) for a, b in X])
            print(f"{name}: {np.sum(q == 1)} pairs of one spacing, {np.sum(q == -1)} of two, {np.sum(q == 1) / max(np.sum(q != 0), 1):.0%} one")
        return
    if what == "power":
        W = [w for w in W if w["d"]]
        order = {id(w): i for i, w in enumerate(sorted(W, key=lambda w: (w["ear"], w["h"])))}
        pairs = [(order[id(a)], order[id(b)]) for a, b in two if id(a) in order and id(b) in order]
        for common in (0, 0.45, 0.6, 0.75):
            rng, got = np.random.default_rng(4), []
            for i in range(200):
                V = O.made_up(W, common, rng)
                X = [(V[a], V[b]) for a, b in pairs]
                got.append(S.answer(*S.parts(X, S.stretches(X)), 400, i)[:2])
            g = np.array(got)
            print(f"{common:.0%} of the whales on one way that lasts, {len(pairs)} pairs: {g[:, 0].mean():+.2f}, above 0 in {(g[:, 1] > 0).mean():.0%}", flush=True)
        return
    m, lo = S.tell("two whales by their spacing, 0.2 to 1.5 hours apart", two)
    s, none = S.strangers(two, W)
    num, den = S.parts(two, S.stretches(two))
    p = float(np.mean(s >= num.sum() / den.sum()))
    print(f"  strangers {s.mean():+.2f}, as high as the real pairs in {p:.2%}, {none} pairs without one")
    print("  BY THE RULE:", "THE WAY LASTS BEYOND ONE WHALE" if lo > 0 and p <= S.SURE else "NOT CONFIRMED")
    print("no vote:")
    S.tell("  one whale by its spacing", one)
    for a, b in ((0.2, 0.5), (0.5, 1), (1, 1.5)):
        S.tell(f"  two whales, {a} to {b} hours", [q for q in two if a <= abs(q[0]["h"] - q[1]["h"]) < b])
        S.tell(f"  one whale, {a} to {b} hours", [q for q in one if a <= abs(q[0]["h"] - q[1]["h"]) < b])
    for place in S.NAME:
        S.tell(f"  two whales, {S.NAME[place]}", [q for q in two if q[0]["place"] == place])
    S.tell("  two whales, 60 degrees apart or more", [q for q in two if S.gap(*q) >= 60])
    S.tell("  two whales, more than 90 degrees apart", [q for q in two if S.gap(*q) > 90])
    far = [q for q in two if q[0]["d"] and q[1]["d"]]
    V = {(w["ear"], w["rec"], w["id"]): w for w in O.read(table)}
    away = lambda a, b: O.between(V[a["ear"], a["rec"], a["id"]], V[b["ear"], b["rec"], b["id"]]) > O.SPEED * 3600 * abs(a["h"] - b["h"])
    S.tell("  two whales by spacing and by place", [q for q in far if away(*q)])
    S.tell("  two whales by spacing, place does not tell", [q for q in far if not away(*q)])
    if len(num) > 2:
        print("  without the heaviest stretch {:+.2f} ({:+.2f} to {:+.2f})".format(*S.answer(np.delete(num, den.argmax()), np.delete(den, den.argmax()))))
    for first in range(1, 8):
        S.tell(f"  calendar weeks, start {first}", two, first)


if __name__ == "__main__":
    main(*sys.argv[1:])
