"""SXR-03. Seal OLM decisions for the fixed early schedule at 16 kHz."""
from collections import Counter
import csv
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from bpf_audio import load, save
from sxp_forecast import forecasts
from sxr_audio import schedule
from sxr_input import date, roster


def read_audit(cal, audit):
    _, rec = roster(cal)
    with audit.open(newline="") as fp:
        rows = list(csv.DictReader(fp))
    assert [r["recording"] for r in rows] == list(rec)
    frames = {}
    for r in rows:
        f = r["recording"]
        assert rec[f][0] == r["site"]
        if r["native_frames"]:
            n = int(r["native_frames"])
            assert n == rec[f][3] and int(r["cutoffs"]) == len(schedule(n))
            frames[f] = n
    return rec, frames


def main(cal, audit, folder, dest):
    rec, frames = read_audit(cal, audit)
    totals, out, dig = Counter(), [], sha256()
    for f, n in frames.items():
        times = schedule(n)
        assert json.loads((folder/(f+".json")).read_bytes()) == dict(native=n, times=times)
        if not times:
            continue
        totals["scheduled files"] += 1
        snapshots = {}
        for t in sorted(set(times) | {t-120 for t in times}):
            path = folder/f"{f}.{t}.json"
            dig.update(path.read_bytes())
            snapshots[t] = load(folder, f, t)
            totals["snapshots"] += 1
        for t in times:
            out += list(forecasts(f, t, snapshots[t-120], snapshots[t], totals))
    keys = {tuple(r["key"]) for r in out}
    assert len(keys) == len(out)
    print("Source files, verified", len(rec), len(frames))
    print("Prefix SHA256", dig.hexdigest())
    for key in ("scheduled files", "snapshots", "cutoffs", "current tracks",
                "ambiguous early tracks", "linked", "focal rates", "decisions", "same single"):
        print(key, totals[key])
    print("Forecast files, slots, dates", len({q[0] for q in keys}), len({(q[0], q[2]) for q in keys}),
          len({date(q[0]) for q in keys}))
    print("By issue", sorted(Counter(q[2] for q in keys).items()))
    save(dest, out)
    print("Forecast SHA256", sha256(dest.read_bytes()).hexdigest())


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    main(*(Path(p) for p in sys.argv[1:]))
