"""S43 synthetic cross-view repeatability, after the forecast is scored."""
from pathlib import Path
from hashlib import sha256
import csv
import io
import json
import numpy as np

ROOT = Path(__file__).resolve().parent
ARMS = ("H-R", "H-S", "A-U", "H-U")
CASES = ("Binary", "M0", "M2", "Uniform", "Random", "Drift", "Wave", "Spin", "Noise", "Flip")
VIEWS = ("A", "B", "E", "F")
STEP = 1536 * 16000
SAMPLE_TICKS = 88200
FIELDS = ("case", "draw", "arm", "n", "sync", "shift", "excess")
SUMMARY_FIELDS = ("case", "arm", "median_sync", "median_shift", "median_excess", "positive", "beats_U", "beats_S")


def digest(name):
    return sha256((ROOT / name).read_bytes()).hexdigest()


def verify_chain():
    ledger = json.loads((ROOT / "s43-ledger.json").read_text(encoding="utf8"))
    assert digest("s43-forecast-lock.json") == ledger["forecast_lock"]
    forecast = json.loads((ROOT / "s43-forecast-lock.json").read_text(encoding="utf8"))
    assert digest("s43-proposed.json") == forecast["proposal_lock"]
    proposed = json.loads((ROOT / "s43-proposed.json").read_text(encoding="utf8"))
    assert digest("s43-lock.json") == proposed["lock"]
    locked = json.loads((ROOT / "s43-lock.json").read_text(encoding="utf8"))
    assert digest("s43-tracks.npz") == locked["predictions"]


def correlation(x, y):
    x = np.asarray(x, dtype=np.float64)
    y = np.asarray(y, dtype=np.float64)
    assert len(x) >= 2 and len(x) == len(y)
    assert np.isfinite(x).all() and np.isfinite(y).all()
    xc, yc = x - x.mean(), y - y.mean()
    denominator = np.sqrt(np.dot(xc, xc) * np.dot(yc, yc))
    assert np.isfinite(denominator) and denominator > 0
    result = float(np.dot(xc, yc) / denominator)
    independent = float(np.corrcoef(x, y)[0, 1])
    assert np.isfinite(result) and np.isfinite(independent)
    assert abs(result - independent) <= 1e-10
    return result


def write_or_verify(name, fields, rows):
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    data = stream.getvalue().encode("utf8")
    path = ROOT / name
    if path.exists():
        assert path.read_bytes() == data, f"existing {name} differs"
    else:
        path.write_bytes(data)


def main():
    verify_chain()
    with np.load(ROOT / "s43-tracks.npz", allow_pickle=False) as z:
        pred, raw_keep, ticks = z["pred"], z["keep"], z["ticks"]
        assert tuple(map(str, z["arms"])) == ARMS
        assert pred.shape == (960, 4, 460, 2) and raw_keep.shape == (960, 4, 460)
        assert ticks.shape == (4, 460) and np.issubdtype(ticks.dtype, np.integer)
        assert np.all((raw_keep == 0) | (raw_keep == 1))
        keep = raw_keep.astype(bool)
        assert len(z["draw"]) == len(z["case"]) == len(z["view"]) == 960
        index = {}
        for i, (draw, case, view) in enumerate(zip(z["draw"], z["case"], z["view"])):
            key = (int(draw), str(case), str(view))
            assert key not in index
            index[key] = i
        assert set(index) == {(d, c, v) for d in range(24) for c in CASES for v in VIEWS}
        # Both views must lie on the same native grid relative to their crop origins.
        # Centers lie one half-hop from the native crop origin.
        phases = []
        for vn, origin in ((1, 16000), (2, 9000)):
            t = ticks[vn]
            assert np.all(t >= -1)
            valid = t[t != -1]
            grid=origin*SAMPLE_TICKS+(2*np.arange(575)+1)*768*16000
            assert np.array_equal(valid,grid[(grid>=32000*SAMPLE_TICKS)&(grid<160000*SAMPLE_TICKS)])
            assert len(np.unique(valid)) == len(valid) and np.all(np.diff(valid) == STEP)
            assert np.all(t[:len(valid)] == valid) and np.all(t[len(valid):] == -1)
            phase = (valid - origin * SAMPLE_TICKS) % STEP
            assert np.all(phase == phase[0])
            phases.append(int(phase[0]))
        assert phases[0] == phases[1] == STEP // 2
        rows = []
        for case in ("Random", "Noise"):
            for draw in range(24):
                ib, ie = index[(draw, case, "B")], index[(draw, case, "E")]
                for ai, arm in enumerate(ARMS):
                    assert not np.any(keep[ib, ai] & (ticks[1] == -1))
                    assert not np.any(keep[ie, ai] & (ticks[2] == -1))
                    b = np.flatnonzero(ticks[1] >= 0)
                    e = np.flatnonzero(ticks[2] >= 0)
                    relation = np.abs(ticks[1, b, None] - ticks[2, e][None, :]) <= STEP // 2
                    assert np.all(relation.sum(axis=0) <= 1) and np.all(relation.sum(axis=1) <= 1)
                    bi, ei = np.where(relation)
                    assert len(np.unique(bi)) == len(bi) and len(np.unique(ei)) == len(ei)
                    assert len(bi)==len(ei)==459 and np.all(ticks[1,b[bi]]-ticks[2,e[ei]]==3000000)
                    x = pred[ib, ai, b[bi], 1]
                    y = pred[ie, ai, e[ei], 1]
                    sync = correlation(x, y)
                    shift = correlation(x, np.roll(y, len(y) // 2))
                    rows.append(dict(case=case, draw=draw, arm=arm, n=len(x), sync=sync,
                                     shift=shift, excess=sync - shift))
    assert len(rows) == 192
    lookup = {(r["case"], r["draw"], r["arm"]): r for r in rows}
    summary = []
    for case in ("Random", "Noise"):
        for arm in ARMS:
            group = [lookup[case, d, arm] for d in range(24)]
            excess = [r["excess"] for r in group]
            summary.append(dict(case=case, arm=arm,
                                median_sync=float(np.median([r["sync"] for r in group])),
                                median_shift=float(np.median([r["shift"] for r in group])),
                                median_excess=float(np.median(excess)),
                                positive=sum(x > 0 for x in excess),
                                beats_U=sum(r["excess"] > lookup[case, r["draw"], "H-U"]["excess"] for r in group),
                                beats_S=sum(r["excess"] > lookup[case, r["draw"], "H-S"]["excess"] for r in group)))
    joint = sum(lookup["Random", d, "H-R"]["excess"] > max(0, lookup["Random", d, "H-U"]["excess"],
                                                                     lookup["Random", d, "H-S"]["excess"])
                for d in range(24))
    median = next(r["median_excess"] for r in summary if r["case"] == "Random" and r["arm"] == "H-R")
    write_or_verify("s43-repeat.csv", FIELDS, rows)
    write_or_verify("s43-repeat-summary.csv", SUMMARY_FIELDS, summary)
    print("PASS 192 paired correlations")
    print(f"Random H-R joint count: {joint}/24; median excess: {median:.6f}; "
          f"repeatability diagnostic: {'PASS' if joint >= 20 and median >= .10 else 'FAIL'}")
    for r in summary:
        if r["case"] == "Noise":
            print(f"Noise {r['arm']}: median sync={r['median_sync']:.6f}, "
                  f"shift={r['median_shift']:.6f}, excess={r['median_excess']:.6f}, "
                  f"positive={r['positive']}, beats_U={r['beats_U']}, beats_S={r['beats_S']}")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    main()
