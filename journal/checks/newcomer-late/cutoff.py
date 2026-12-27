"""T-3175 with hunters heard only up to the newcomer's first click: how much of the forecast came from later clicks?

    python3 cutoff.py OUT TRACKS_DIR CLICKS_ROOT DEPLOYMENT [...]       TRACKS_DIR: tracks after ../adeon/echo_check.py. CLICKS_ROOT/DEPLOYMENT/clicks: clicks of ../adeon/scan.py

Writes three tables in the form of whales.csv, newcomers unchanged:
  same.csv    as published, to check that this program makes the same table
  cut.csv     the same hunters, but every running middle (bearing, elevation, delay, echo check) takes only clicks before the first click of the newcomer
  before.csv  the tracks themselves built anew from the clicks before it. A hunter is the new track that holds most of the clicks of the old one before that moment"""
import csv
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / x) for x in ("adeon", "newcomer-depth", "newcomer-course")]
import echo_check as K  # noqa: E402
import heading  # noqa: E402
import lander  # noqa: E402
import newcomer_course as N  # noqa: E402
from newcomer import steps, way_down  # noqa: E402


def checked(w, more, place, cal, depth, until):
    """echo_check.one for one whale, with clicks before `until` only"""
    m = np.flatnonzero(w["paired"] & (w["t"] < until))
    if len(m) < K.LEAST:
        return None
    i = np.array([place[float(a), float(b)] for a, b in zip(w["raw_az"][m], w["raw_el"][m])])
    ok = abs(lander.runmed(K.misfit(more["direct"][i], more["echo"][i], more["delay"][i], cal["up"], depth), 15)) <= K.LIMIT
    if ok.sum() < K.LEAST:
        return None
    k, g = m[ok], w["t"] < until
    t = w["t"][g]
    A = np.interp(t, w["t"][k], lander.runmed(np.degrees(np.unwrap(np.radians(w["raw_az"][k]))), 15))
    E = np.interp(t, w["t"][k], lander.runmed(w["raw_el"][k], 15))
    L = np.interp(t, w["t"][k], lander.runmed(more["delay"][i][ok], 5))
    r, dep = lander.locate(E, L, depth)
    return dict(t=t, az=A, r=r, dep=dep)


def places(more, cal):
    az, el = lander.azel(more["direct"], cal["up"])
    return {(float(a), float(b)): i for i, (a, b) in enumerate(zip(az, el))}


def one(job):
    path, name, q, start_rows = job
    with np.load(path) as z:
        d = z["d"]
    cal, depth = q["cal"], q["depth"]
    whole, more = lander.whales(d, cal, depth)
    P, out = places(more, cal), []
    for new, hunters in start_rows:
        start = new["t0"]
        W2, M2 = lander.whales(d[d[:, 0].astype(float) < start], cal, depth)
        P2 = places(M2, cal) if W2 else {}
        for h in hunters:
            w = max(whole, key=lambda x: len(np.intersect1d(x["t"], h["t"])))
            row = {"cut": checked(w, more, P, cal, depth, start), "before": None}
            if W2:
                old = h["t"][h["t"] < start]
                v = max(W2, key=lambda x: len(np.intersect1d(x["t"], old)))
                if len(np.intersect1d(v["t"], old)) > 0.5 * min(len(old), len(v["t"])):
                    row["before"] = checked(v, M2, P2, cal, depth, start)
            out.append((new["key"], h["key"], {k: (N.move(x, start - (h["k"] + 1) * N.BACK, start - h["k"] * N.BACK) if x else None) for k, x in row.items()}))
    return name, out


def main(out, tracks, clicks, names):
    out = Path(out)
    out.mkdir(exist_ok=True)
    files = {k: open(out / f"{k}.csv", "w", newline="") for k in ("same", "cut", "before")}
    O = {k: csv.writer(f, lineterminator="\n") for k, f in files.items()}
    for o in O.values():
        o.writerow(N.COLUMNS)
    for dep in names:
        path = f"{tracks}/{dep}.pkl"
        x = heading.tracks(path)
        meta, jobs, rows = dict(cal=x["cal"], depth=x["depth"]), [], []
        for q in heading.read(path):
            W, todo = q["whales"], []
            down = [len(s[0]) > 3 and way_down(*s)[0] > 0 for s in map(steps, W)]
            for i, w in enumerate(W):
                start = w["t"][0]
                new = N.move(w, start, start + N.FIRST_FOR) if down[i] else None
                if new is None:
                    continue
                H = []
                for j, v in enumerate(W):
                    if j == i or v["t"][-1] < start + N.STAYS or not q["apart"][i][j]:
                        continue
                    for k in (0, 1):
                        z = N.move(v, start - (k + 1) * N.BACK, start - k * N.BACK)
                        if z and abs((z[4] - new[4] + 180) % 360 - 180) >= N.APART:
                            H.append(dict(t=v["t"], k=k, key=(j, k), row=["hunter", j, *z, round(v["t"][-1] - start)]))
                if H:
                    head = [dep, q["day"][3:], f"{q['hour']:.4f}", i]
                    todo.append((dict(t0=start, key=i), H))
                    rows.append((q["name"], i, head, ["new", i, *new, round(w["t"][-1] - start)], H))
            if todo:
                jobs.append((Path(clicks) / dep / "clicks" / (q["name"].split("/")[-1].replace(".flac", "") + ".npz"), q["name"], meta, todo))
        with Pool(2) as pool:
            got = {(n, a, b): r for n, o in pool.imap_unordered(one, jobs) for a, b, r in o}
        for name, i, head, new, H in rows:
            for k in O:
                O[k].writerow([*head, *new])
                for h in H:
                    z = h["row"][2:-1] if k == "same" else got[name, i, h["key"]][k]
                    if z:
                        O[k].writerow([*head, "hunter", h["key"][0], *z, h["row"][-1]])
        print(dep, len(rows), "newcomers", flush=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:])
