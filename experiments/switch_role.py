"""edaf43a1. python -I switch_role.py coda_context.py S19A.csv pr1170 data"""
from collections import Counter
from contextlib import redirect_stdout
from hashlib import sha256
from itertools import product
from io import StringIO
from pathlib import Path
import sys

import numpy as np
import soundfile as sf
import xlrd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import switch_may as sm
import switch_scores as ss

A, B = sm.DISPUTED
AUDIO = {A: "d3edd51e6ef61723d626b478cb50713821feb881e2262722135ead9908221ed0",
         B: "3aecb39d9218477a42153c017d31fa514a5a0923df82f20452b76c459148277d"}


def complete(src, rows, tok):
    """Replay the original vector predictions, preserving the fitted weights."""
    saved = {}
    old = sm.recount

    def capture(rows, targets, tok, test, weights):
        saved.update(weights)
        return old(rows, targets, tok, test, weights)

    try:
        sm.recount = capture
        with redirect_stdout(StringIO()):
            result = sm.predict(src, rows, tok)
    finally:
        sm.recount = old
    return result, saved


def stats(files, gap, sw, gain):
    result = {}
    for key in sorted(set(files)):
        sel = (files == key) & sw
        late = sel & (gap >= 250000000)
        result[key] = np.array([sel.sum(), gain[sel, 0, 2].sum(), gain[sel, 1, 2].sum(),
                                late.sum(), gain[late, 0, 2].sum(), sum(files == key)])
    return result


def rebuild(src, rows, tok, weights, rec, flip):
    """Keep training counts fixed. Rebuild histories within a single recording."""
    subset = [i for i, r in enumerate(rows) if r["day"] != "may" or r["rec"] == rec]
    part = [dict(rows[i]) for i in subset]
    for r in part:
        if r["rec"] == rec and (flip == "all" or r["row"] == flip):
            r["who"] = 1-r["who"]
    labels = [tok[i] for i in subset]
    ts = ss.sample(src, part, True)
    use = [i for i, t in enumerate(ts) if t["B"] and t["day"] == "may"]
    pred = sm.recount(part, ts, labels, use, weights)
    sw = np.array([labels[ts[i]["k"]] != labels[ts[i]["own"][-1]] for i in use])
    gap = np.array([round(part[ts[i]["k"]]["t"]*1e9)-round(part[ts[i]["par"][-1]]["end"]*1e9)
                    for i in use])
    gain = np.stack([ss.gains(sw, np.column_stack((pred[k], pred["full"])).T)[:, :3]
                     for k in ("count", "own")], axis=1)
    return stats(np.repeat(rec, len(use)), gap, sw, gain)[rec], pred


def compare(src, rows, tok):
    (dates, files, gap, sw, _, gain), w = complete(src, rows, tok)
    assert (len(sw), sw.sum()) == (408, 172)
    base = stats(files, gap, sw, gain)
    keys = sorted({r["rec"] for r in rows if r["day"] == "may"})
    for key in keys:
        base.setdefault(key, np.zeros(6))
    sides = []
    for rec, n in zip((A, B), (84, 32)):
        ids = [r["row"] for r in rows if r["rec"] == rec]
        assert len(ids) == n == len(set(ids))
        same, ref = rebuild(src, rows, tok, w, rec, None)
        swap, inv = rebuild(src, rows, tok, w, rec, "all")
        assert np.max(abs(base[rec]-same)) < 1e-10 and np.array_equal(same, swap) and ref == inv
        cases = {0: same}
        for i in ids:
            cases[i] = rebuild(src, rows, tok, w, rec, i)[0]
        check = [dict(r, who=1-r["who"]) if r["rec"] == rec and r["row"] == ids[0] else r
                 for r in rows]
        (_, fi, gp, ch, _, gn), new = complete(src, check, tok)
        assert all(np.max(abs(w[k]-new[k])) < 1e-12 for k in w)
        assert np.max(abs(stats(fi, gp, ch, gn)[rec]-cases[ids[0]])) < 1e-10
        sides.append(cases)
        print(rec, "global inversion unchanged, flipped rows", n, "complete replay", ids[0])
    totals = [sum(v for k, v in base.items() if k.startswith("sw"+d)) for d in sm.DATES]
    rest = np.stack([totals[0]-base[A], totals[1]-base[B]])
    assert abs((rest[:, 1]/rest[:, 0]).mean()-.1161409) < 1e-7
    board, best = [], []
    for j, cases in enumerate(sides):
        ranking = []
        for i, v in cases.items():
            row = rest[j]+v
            ranking.append((row[1]/row[0], i, int(row[0]), int(row[5])))
        print("date", sm.DATES[j], "original / minimum / maximum (score,row,changes,eligible)",
              *[(round(float(v), 8), i, n, e) for v, i, n, e in
                (ranking[0], min(ranking), max(ranking))])
        best.append(max(ranking[1:])[1])
    for i, j in product(*sides):
        z = np.stack([sides[0][i], sides[1][j]])
        all_rows = rest + z
        primary = all_rows[:, 1] / all_rows[:, 0]
        checks = [min(all_rows[:, 0]) >= 10, primary.mean() >= .05, np.all(primary > 0),
                  all_rows[:, 1].sum() > 0, (all_rows[:, 2]/all_rows[:, 0]).mean() > 0,
                  (rest[:, 1]/rest[:, 0]).mean() > 0, min(all_rows[:, 3]) >= 1 and
                  (all_rows[:, 4]/all_rows[:, 3]).mean() > 0]
        drops = []
        for key in keys:
            t = all_rows.copy()
            side = int(key.startswith("sw143"))
            t[side] -= z[side] if key in sm.DISPUTED else base[key]
            assert min(t[:, 0]) >= 1
            drops.append((t[:, 1]/t[:, 0]).mean())
        checks.append(min(drops) > 0)
        board.append([i, j, primary.mean(), min(drops), *checks, all(checks)])
    arr = np.array(board)
    assert len(arr) == 2805 and abs(arr[0, 2]-.0183090) < 1e-7
    for name, mask in [("all", np.ones(len(arr), bool)), ("one total", (arr[:, :2] != 0).sum(1) == 1),
                       ("one each", (arr[:, :2] != 0).sum(1) == 2)]:
        v = arr[mask]
        print(name, len(v), "range for mean and worst omission", ss.fmt(v[:, 2:4].min(0)),
              ss.fmt(v[:, 2:4].max(0)))
        print("passes n threshold both pooled own undisputed gap250 omissions entire",
              *v[:, 4:].sum(0).astype(int))
    print("most favorable single flips", *best)
    return best, arr


def stamps(path):
    sh = xlrd.open_workbook(str(path)).sheet_by_index(0)
    return {j+1: np.rint([v*1e9 for v in sh.row_values(j)[4:] if v != ""]).astype(np.int64)
            for j in range(1, sh.nrows)}


def match(folder, parent):
    src = stamps(folder / (A+".xls"))
    alt = {}
    for line in (parent / "experiments" / "inputs.sha256").read_text().splitlines():
        digest, key = line.split()
        if key.startswith("S04/sw140a_") and key.endswith(".xls"):
            path = folder / Path(key).name
            assert sha256(path.read_bytes()).hexdigest() == digest
            alt[path.stem] = stamps(path)
    assert len(alt) == 4
    matches = Counter()
    for train in src.values():
        hits = sum(len(t) == len(train) and len(t) > 1 and np.all(abs(np.diff(t)-np.diff(train)) < 2000000)
                   for calls in alt.values() for t in calls.values())
        matches[len(train), int(hits)] += 1
    print("140a calls", sum(map(len, alt.values())), "(clicks, matches) frequencies", sorted(matches.items()))
    print("143a has no second recorder")


def audio(rows, folder, rec, best):
    path = folder / (rec+".flac")
    assert sha256(path.read_bytes()).hexdigest() == AUDIO[rec]
    info = sf.info(str(path))
    assert (info.samplerate, info.channels, info.subtype) == (60000, 1, "PCM_16")
    x, hz = sf.read(str(path), dtype="int16")
    dx = abs(np.diff(x.astype(np.int32), prepend=0))
    times = stamps(folder / (rec+".xls"))
    marks = {i: np.rint(t*hz/1e9).astype(int) for i, t in times.items()}
    roles = {r["row"]: r["who"] for r in rows if r["rec"] == rec}
    assert roles.keys() == marks.keys()
    all_marks = [(i, t) for i, samples in marks.items() for t in samples]
    ratios = {}
    for i, t in all_marks:
        around = dx[max(1, t-120):t+121]
        flanks = np.r_[dx[max(1, t-1500):max(1, t-599)], dx[t+600:t+1501]]
        assert len(around) > 0 and len(flanks) > 0
        ratios[i, t] = around.max()/max(1., np.median(flanks))
    for clean in (False, True):
        scores = {}
        used = 0
        for i, samples in marks.items():
            good = [ratios[i, t] for t in samples if not clean or
                    all(i == j or abs(t-u) > 600 for j, u in all_marks)]
            if good:
                scores[i] = np.median(good)
                used += len(good)
        a, b = [np.array([s for i, s in scores.items() if roles[i] == role]) for role in (0, 1)]
        delta = b[:, None]-a
        print(rec, "clean", clean, "clicks", used, "/", len(all_marks), "rows", len(a), len(b),
              "median0 median1 separation", ss.fmt([np.median(a), np.median(b),
                                                     (delta > 0).mean()+.5*(delta == 0).mean()]))
        if best in scores:
            v = np.array(list(scores.values()))
            print("row role ratio below tied total", best, roles[best], round(float(scores[best]), 4),
                  sum(v < scores[best]), sum(v == scores[best]), len(v))
        else:
            print("row role", best, roles[best], "no retained clicks")


def main(code, table, parent, data):
    with redirect_stdout(StringIO()):
        src, rows, tok = sm.load(code, table, parent, data)
    best, _ = compare(src, rows, tok)
    match(data/"S04", parent)
    for name, row in zip(sm.DISPUTED, best):
        audio(rows, data/"S04", name, row)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
