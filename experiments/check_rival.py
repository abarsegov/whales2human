"""Independent recount of ambiguous predecessor paths for witness 74494b68."""
from pathlib import Path
import sys
import numpy as np

RATE = 48000
T, D1, R1, D4, R4, D5, R5 = 1, 3, 4, 5, 6, 7, 8


def read_rows(root):
    fs = sorted((root / "witness-cache").glob("*.npy"))[:18]
    if len(fs) != 18:
        raise RuntimeError(f"expected 18 witness files, found {len(fs)}")
    got = []
    for i, f in enumerate(fs, 1):
        a = np.load(f)
        if a.ndim != 2 or a.shape[1] != 8:
            raise RuntimeError(f"{f.name}: expected 8 columns, got {a.shape}")
        a = a.copy()
        a[:, 0] += 60 * (i - 1)
        got.append(np.column_stack([np.full(len(a), i), a]))
    out = np.concatenate(got)
    out = out[np.argsort(np.rint(out[:, T] * RATE).astype(np.int64), kind="stable")]
    out[:, T] = np.rint(out[:, T] * RATE).astype(np.int64)
    return out, fs


def assign(rows):
    """Greedy delay-only tracks; retain the pre-update rival candidates."""
    alive, tracks, events = [], [], []
    for row in rows:
        if abs(row[R4]) < .7 or abs(row[R5]) < .7 or max(abs(row[D4]), abs(row[D5])) >= 18:
            continue
        now = int(row[T])
        alive[:] = [k for k in alive if now - k["last"][T] <= 25 * RATE]
        matches = []
        for k in alive:
            wait = (now - k["last"][T]) / RATE
            miss = max(abs(row[D5] - k["d5"]), abs(row[D4] - k["d4"])) / (.35 + .03 * wait)
            if wait <= 25 and miss < 1:
                matches.append((miss, k))
        matches.sort(key=lambda z: z[0])
        if matches:
            chosen = matches[0][1]
            rivals = [x[1] for x in matches[1:]]
            events.append((row.copy(), chosen["id"], chosen["last"].copy(),
                           [(k["id"], k["last"].copy()) for k in rivals]))
            chosen["rows"].append(row)
            chosen["last"] = row
            chosen["d5"] = .6 * chosen["d5"] + .4 * row[D5]
            chosen["d4"] = .6 * chosen["d4"] + .4 * row[D4]
        else:
            chosen = {"rows": [row], "last": row, "d5": row[D5], "d4": row[D4]}
            chosen["id"] = len(tracks)
            tracks.append(chosen)
            alive.append(chosen)
    retained = set()
    for k in tracks:
        a = np.asarray(k["rows"])
        if len(a) >= 25 and np.median(a[:, D5]) > -10:
            retained.add(k["id"])
    return events, retained


def score(events, retained, threshold, subset):
    ambiguous = both = over2 = decisive = chosen_wins = rival_wins = ties = neither = 0
    for target, chosen_id, cp, rivals in events:
        if chosen_id not in retained or not rivals:
            continue
        # A rival is kept only if it was live at this click and qualifies by miss.
        rival_id, rp = rivals[0]
        if int(cp[0]) != int(target[0]) or int(rp[0]) != int(target[0]):
            continue
        lagc, lagr = int(target[T] - cp[T]), int(target[T] - rp[T])
        if not (int(.4 * RATE) <= lagc <= int(5 * RATE) and int(.4 * RATE) <= lagr <= int(5 * RATE)):
            continue
        if min(abs(target[R1]), abs(cp[R1]), abs(rp[R1])) < threshold:
            continue
        y, prior, other = [round(r[D1]*48) for r in (target, cp, rp)]
        if subset == "retained" and rival_id not in retained:
            continue
        if subset == "separated" and abs(prior-other) <= 96:
            continue
        ambiguous += 1
        if rival_id in retained:
            both += 1
        delta = abs(prior-other) / 48
        if delta > 2:
            over2 += 1
        ec, er = abs(y-prior)/48, abs(y-other)/48
        hc, hr = ec <= 1, er <= 1
        if hc and hr:
            ties += 1
        elif hc:
            decisive += 1
            chosen_wins += 1
        elif hr:
            decisive += 1
            rival_wins += 1
        else:
            neither += 1
    return ambiguous, both, over2, decisive, chosen_wins, rival_wins, ties, neither


def main():
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent
    rows, fs = read_rows(root)
    events, retained = assign(rows)
    print(f"files={len(fs)} rows={len(rows)} tracks_retained={len(retained)} events={len(events)}")
    for threshold, subset in ((.70, "all"), (.70, "retained"), (.70, "separated"), (.85, "all")):
        a, b, over2, dec, ch, rh, tie, neither = score(events, retained, threshold, subset)
        print(f"{subset} corr={threshold:.2f} ambiguous={a} both_retained={b} >2ms={over2} decisive={dec} chosen_unique={ch} rival_unique={rh} ties={tie} neither={neither}")


if __name__ == "__main__":
    main()
