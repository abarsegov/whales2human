"""SXP-02. Seal OLM decisions for the fixed early schedule at 8 kHz."""
from collections import Counter
import csv
from fractions import Fraction as Q
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from bpf_audio import load, save, FS
from bpf_forecast import edges, match, models, row
from olm_verify import check_memory
from sxp_audio import schedule
from sxp_input import date, roster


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
            assert int(r["cutoffs"]) == len(schedule(n))
            frames[f] = n
    return rec, frames


def forecasts(f, t, old, new, count):
    a, b = old["tracks"], new["tracks"]
    former, current = edges(old), edges(new)
    pairing, ambiguous = match([x["ids"] for x in a], [x["ids"] for x in b], (t-126)*FS)
    count["cutoffs"] += 1
    count["current tracks"] += len(b)
    count["ambiguous early tracks"] += len(ambiguous)
    count["linked"] += len(pairing)
    for i, j in sorted(pairing.items()):
        if not ("v" in a[i] and "v" in b[j] and "previous" in b[j]):
            continue
        count["focal rates"] += 1
        if not (former[i] and current[j]):
            continue
        past = row(a[i], a, former[i])
        now = dict(row(b[j], b, current[j]), rate_before=f"{b[j]['previous']:.4f}")
        fresh, projected, history, memory = map(Q, models(now, past))
        measured, own = check_memory(now, past)
        assert memory == measured
        dz = Q(past["neighbours_depth_m"])-Q(past["depth_m"])
        dv = Q(past["neighbours_rate"])-Q(past["last_rate"])
        assert measured-own == Q("0.000256")*dz + Q("0.010")*dv
        same = len(former[i]) == len(current[j]) == 1 and pairing.get(former[i][0]) == current[j][0]
        count["decisions"] += 1
        count["same single"] += int(same)
        yield dict(key=[f, j, t], earlier=i, old_set=former[i], new_set=current[j],
                   single=same, range_m=b[j]["distance"], prior=past, current=now,
                   predicted=list(map(str, [own, memory, history, projected, fresh])))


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
