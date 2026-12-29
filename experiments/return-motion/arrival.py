"""Post hoc bounds from model positions. Output contains aggregates only."""
import csv
import gzip
import math
from collections import defaultdict
import sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from nested import selection, forecast, cases_at, rows, arrays, read_inputs
from panel import cases

SHA = "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d"


def positions(rdata, other):
    read_inputs.verify(other, SHA)
    with gzip.open(rdata, "rb") as handle:
        _, origin = read_inputs.events(handle)
    out = {a: defaultdict(set) for a in ("186a", "186b")}
    for t in out:
        assert t in origin
    with open(other, encoding="utf-8-sig", newline="") as fh:
        for row in csv.DictReader(fh):
            full = row["ind"]
            if not full.startswith("sw17_") or full[5:] not in out or row["label"] not in ("BUZZ", "RC"):
                continue
            k = full[5:]
            try:
                d, t, lat, lon = [float(row[x]) for x in ("duration", "sfromtot", "Lat_whale", "Lon_whale")]
            except ValueError:
                continue
            if not all(np.isfinite([d,t,lat,lon])) or d <= 0:
                continue
            assert -90 <= lat <= 90 and -180 <= lon <= 180
            out[k][origin[k]+round(t*1000)].add((row["label"], math.radians(lat), math.radians(lon)))
    return out


def geometry(table, q):
    a, b = table[q.a], table[q.b]
    first = [t for t in a if abs(t-q.r) <= 1 and any(l == "RC" for l, _, _ in a[t])]
    if not first:
        return "no matching A start"
    if len(first) != 1:
        return "ambiguous A start"
    ta = first[0]
    tb = min(b, key=lambda t: (abs(t-q.t), t), default=None)
    if tb is None or abs(tb-q.t) > 120000:
        return "no B within 120 s"
    loc_a, loc_b = [{(x,y) for _,x,y in loc} for loc in (a[ta], b[tb])]
    if len(loc_a) != 1 or len(loc_b) != 1:
        return "conflicting locations"
    (p, l), (r, m) = next(iter(loc_a)), next(iter(loc_b))
    hav = math.sin((p-r)/2)**2 + math.cos(p)*math.cos(r)*math.sin((l-m)/2)**2
    lower = 12600000*math.sqrt(hav)

    def xyz(phi, lon):
        return np.array([math.cos(phi)*math.cos(lon), math.cos(phi)*math.sin(lon), math.sin(phi)])
    alternate = 6300000*np.linalg.norm(xyz(p,l)-xyz(r,m))
    assert abs(alternate-lower) < .001
    return ta, tb, lower


def ruled_out(record, z, deadline, epsilon):
    ta, tb, length = record
    room = length - 20*(abs(ta-z)+abs(tb-deadline))/1000 - 2*epsilon
    by_time = 1550*((deadline-z)/1000 + 2)
    test = room-by_time > .001
    # Independent backward propagation of the earliest feasible receiver time.
    earliest = z - 2000 + (room-.001)*1000/1550
    assert test == (earliest > deadline)
    return test


def examine(data, lookup, db, places, reference, total):
    mask = data[3] == "186"
    assert mask.sum() == total
    v, _, _ = selection(data, "186")
    fit, p, _ = forecast(data)
    base = ((data[1] - fit[:,2]) @ v)[mask]
    end = base - (data[2]-p)[mask]
    delta = base**2-end**2
    gains = np.maximum(delta, 0)
    gain = 100*delta.sum()/(base@base)
    assert abs(gain-reference) <= .00001 and gains.sum() > 0
    print("\nheld 186", total, "gain%", f"{gain:.6f}", "sum D", f"{delta.sum():.6f}",
          "positive D", f"{gains.sum():.6f}")
    keys = [(a,t) for a,t in zip(data[4][mask], data[5][mask])]
    stamps, records = [], []
    for k in keys:
        q = lookup[k]
        triple = cases.triplets(db[q.a].clicks, q.r)[0]
        stamps.append((int(triple[0]), int(triple[2]), q.r+3000, q.t))
        assert triple[0] >= q.r and triple[2] < q.r+3000 <= q.t-15000
        records.append(geometry(places, q))
    known = np.array([not isinstance(r, str) for r in records])
    print("covered", known.sum(), "of", total, "unknown D", f"{delta[~known].sum():.6f}")
    for reason in sorted({r for r in records if isinstance(r, str)}):
        print(" ", reason, records.count(reason))
    if known.any():
        offsets = [abs(r[1]-s[-1])/1000 for r,s in zip(records,stamps) if not isinstance(r,str)]
        print("B time displacement s, median and max", f"{np.median(offsets):.3f}", f"{max(offsets):.3f}")
    print("cue error_m deadline_s excluded excluded_D positive_D_share% upper_with_missing% retained_n retained_gain%")
    for idx, name in enumerate(("first", "third", "end3s")):
        for epsilon, extra in ((0,0), (2000,0), (5000,0), (2000,60000)):
            late = np.array([not isinstance(r,str) and ruled_out(r, s[idx], s[3]+extra, epsilon)
                             for s,r in zip(stamps, records)])
            keep = known & ~late
            pct = 100*gains[late].sum()/gains.sum()
            ceiling = 100*gains[late | ~known].sum()/gains.sum()
            denom = base[keep] @ base[keep]
            retained = f"{100*delta[keep].sum()/denom:.6f}" if denom > 0 else "-"
            print(name, epsilon, extra//1000, late.sum(), f"{delta[late].sum():.6f}",
                  f"{pct:.5f}", f"{ceiling:.5f}", keep.sum(), retained)
            if name == "third" and epsilon == 2000 and not extra:
                primary = pct, ceiling
    return primary


def main(rdata, clicks, other):
    db = read_inputs.read(rdata, clicks)
    panel, _, _ = cases_at(db)
    data, lost = arrays(db, panel)
    assert not lost
    idx = {(v.issue.a, v.issue.t): v.issue for v in panel}
    assert len(panel) == len(idx)
    places = positions(rdata, other)
    answer = [examine(rows(data, data[3] != "244"), idx, db, places, 23.355295, 35),
              examine(rows(data, data[6] == "clear"), idx, db, places, 27.346759, 31)]
    print("majority beyond deadline:", "yes" if min(x for x,y in answer)>50 else
          "no" if max(y for x,y in answer)<=50 else "unresolved")


if __name__ == "__main__":
    main(*sys.argv[1:])
