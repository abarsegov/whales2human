"""S43 post-lock geometry audit for positive prefix recordings."""
from pathlib import Path
from hashlib import sha256
import csv, io, json
import numpy as np

ROOT = Path(__file__).resolve().parent
CASES = ("Binary", "M0", "M2", "Uniform")
ARMS = ("H-R", "H-S", "A-U", "H-U")
VIEWS = ("A", "B", "E", "F")
TOL = 1536 * 16000
SAMPLE_TICKS = 88200
FIELDS = ("case", "arm", "events", "matched", "missed", "extra", "wrong",
          "positive", "negative", "true_positive", "true_negative",
          "positive_wrong", "negative_wrong", "good_time_draws",
          "good_sign_draws")

def digest(name):
    return sha256((ROOT / name).read_bytes()).hexdigest()

def verify_chain():
    ledger = json.loads((ROOT / "s43-ledger.json").read_text(encoding="utf8"))
    assert digest("s43-truth.csv") == ledger["outputs"]["s43-truth.csv"]
    assert digest("s43-forecast-lock.json") == ledger["forecast_lock"]
    forecast = json.loads((ROOT / "s43-forecast-lock.json").read_text(encoding="utf8"))
    assert digest("s43-proposed.json") == forecast["proposal_lock"]
    proposed = json.loads((ROOT / "s43-proposed.json").read_text(encoding="utf8"))
    assert digest("s43-lock.json") == proposed["lock"]
    locked = json.loads((ROOT / "s43-lock.json").read_text(encoding="utf8"))
    assert digest("s43-tracks.npz") == locked["predictions"]

def read_truth():
    base = {}
    with (ROOT / "s43-truth.csv").open(encoding="utf8", newline="") as stream:
        for row in csv.DictReader(stream):
            if row["case"] not in CASES or row["region"] != "Prefix":
                continue
            key = (int(row["draw"]), row["case"])
            assert key not in base
            samples = [int(x) * SAMPLE_TICKS for x in row["samples"].split()]
            signs = [int(x) for x in row["signs"].split()]
            assert len(samples) == len(signs) and all(x in (-1, 1) for x in signs)
            assert samples == sorted(samples) and len(samples) == len(set(samples))
            base[key] = tuple(zip(samples, signs))
    assert set(base) == {(d, c) for d in range(24) for c in CASES}
    return base

def match(pt, ps, truth):
    tt = np.asarray([x[0] for x in truth], dtype=np.int64)
    ts = np.asarray([x[1] for x in truth], dtype=np.int8)
    relation = np.abs(np.asarray(pt)[:, None] - tt[None, :]) <= TOL
    assert np.all(relation.sum(0) <= 1) and np.all(relation.sum(1) <= 1)
    pi, ti = np.where(relation)
    wrong = np.asarray(ps)[pi] != ts[ti]
    return pi, ti, wrong, ts

def write(rows):
    stream = io.StringIO(newline="")
    csv.DictWriter(stream, fieldnames=FIELDS, lineterminator="\n").writeheader()
    writer = csv.DictWriter(stream, fieldnames=FIELDS, lineterminator="\n")
    for row in rows:
        writer.writerow(row)
    data = stream.getvalue().encode("utf8")
    path = ROOT / "s43-geometry.csv"
    if path.exists():
        assert path.read_bytes() == data, "existing s43-geometry.csv differs"
    else:
        path.write_bytes(data)

def main():
    verify_chain()
    truth = read_truth()
    with np.load(ROOT / "s43-tracks.npz", allow_pickle=False) as z:
        pred, keep, ticks = z["pred"], z["keep"].astype(bool), z["ticks"]
        assert tuple(map(str, z["arms"])) == ARMS
        assert pred.shape == (960, 4, 460, 2) and keep.shape == (960, 4, 460)
        assert len(z["draw"]) == len(z["case"]) == len(z["view"]) == 960
        index = {}
        for i, (d, c, v) in enumerate(zip(z["draw"], z["case"], z["view"])):
            key = (int(d), str(c), str(v)); assert key not in index; index[key] = i
        all_cases = CASES + ("Random","Drift","Wave","Spin","Noise","Flip")
        assert set(index) == {(d, c, v) for d in range(24) for c in all_cases for v in VIEWS}
        rows = []
        for case in CASES:
            for arm_no, arm in enumerate(ARMS):
                total = {k: 0 for k in ("events", "matched", "missed", "extra", "wrong",
                                         "positive", "negative", "true_positive", "true_negative",
                                         "positive_wrong", "negative_wrong")}
                good_time = good_sign = 0
                for draw in range(24):
                    stats = []
                    for vn, view in enumerate(VIEWS):
                        i = index[(draw, case, view)]; mask = keep[i, arm_no]
                        pt = np.asarray(ticks[vn])[mask]
                        ps = np.where(pred[i, arm_no, mask, 1] >= 0, 1, -1)
                        assert np.all(pt[:-1] <= pt[1:])
                        pi, ti, wrong, ts = match(pt, ps, truth[(draw, case)])
                        n, m = len(ts), len(ti)
                        total["events"] += n; total["matched"] += m
                        total["missed"] += n - m; total["extra"] += len(pt) - m
                        total["wrong"] += int(wrong.sum())
                        total["positive"] += int((ps[pi] == 1).sum()); total["negative"] += int((ps[pi] == -1).sum())
                        total["true_positive"] += int((ts[ti] == 1).sum()); total["true_negative"] += int((ts[ti] == -1).sum())
                        total["positive_wrong"] += int((wrong & (ts[ti] == 1)).sum())
                        total["negative_wrong"] += int((wrong & (ts[ti] == -1)).sum())
                        f1 = 2 * m / (n + len(pt)) if n + len(pt) else 0.0
                        accuracy = float((~wrong).sum()) / m if m else 0.0
                        stats.append((f1, m, accuracy))
                    if all(x[0] >= .90 for x in stats): good_time += 1
                    if all(x[1] > 0 and x[2] >= .90 for x in stats): good_sign += 1
                assert total["wrong"] == total["positive_wrong"] + total["negative_wrong"]
                assert total["matched"] == total["positive"] + total["negative"]
                assert total["matched"] == total["true_positive"] + total["true_negative"]
                assert total["events"] == total["matched"] + total["missed"]
                assert total["positive"] == total["true_positive"] - total["positive_wrong"] + total["negative_wrong"]
                rows.append({"case": case, "arm": arm, **total,
                             "good_time_draws": good_time, "good_sign_draws": good_sign})
    assert len(rows) == 16
    write(rows)
    print("PASS 16 geometry summaries")

if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    main()
