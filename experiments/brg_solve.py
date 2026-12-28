"""Run the locked trajectory search, omissions and timing diagnostics."""
import csv
import json
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from brg_core import C, FS, RADII, all_paths, chain, error, geometry, location_a


def certificate(row, g, path, H, limit):
    k, offset, ids = path
    R = float(RADII[k])
    az = float(g["bearing"]+offset)
    aa, ae = location_a(row["a_dirs"])
    h = g["alt"][k,ids]
    dist = np.hypot(h,R)
    times = g["time"][ids]-dist/C
    assert np.all(np.diff(times)>0) and row["b_tick"]/FS-dist[-1]/C > times[-1]
    speeds = abs(np.diff(h))/np.diff(times)
    angles = [error(row["a_dirs"],aa,ae)]
    for alt,j in zip(h,ids,strict=True):
        el = np.rad2deg(np.arctan2(alt,R))
        image = np.rad2deg(np.arctan2(2*H-alt,R))
        anchor = row["anchors"][j]
        angles.extend([error(anchor["direct"],az,el),error(anchor["image"],az,image)])
    angles.append(error(row["b_dirs"],az,el))
    assert max(angles) <= 5 and np.max(speeds, initial=0) <= limit+1e-10
    return dict(phase=row["phase"],index=row["index"],H=H,speed_limit=limit,cap=5,
                radius=R,azimuth=az,ids=ids,altitudes=h.tolist(),a_az=aa,a_el=ae,
                max_speed=float(np.max(speeds,initial=0)),max_error=max(angles))


def solve(data):
    rng = np.random.default_rng(440028)
    records, certs = [], []
    totals = {lim:np.zeros(200,int) for lim in (20,5)}
    assert len(data) == len({(r["phase"],r["index"]) for r in data}) == 12
    for row in sorted(data,key=lambda r:(r["phase"],r["index"])):
        n = len(row["anchors"])
        assert n >= 4
        orders = [np.arange(n)]+[np.r_[0,rng.permutation(np.arange(1,n-1)),n-1]
                                 for _ in range(199)]
        item = {k:row[k] for k in ("phase","index","day","file")}
        item["n"] = n
        both = {lim:np.ones(200,bool) for lim in (20,5)}
        for H in (868,900):
            g = geometry(row,H)
            for lim in (20,5):
                fits, path = all_paths(g,lim,orders)
                assert bool(fits[0]) == (path is not None)
                both[lim] &= fits
                if path is None:
                    path = chain(g,lim)
                count = 0 if path is None else len(path[2])
                assert (count == n) == fits[0]
                item[f"kept_{H}_{lim}"] = count
                if path is not None:
                    certs.append(certificate(row,g,path,H,lim))
            assert item[f"kept_{H}_5"] <= item[f"kept_{H}_20"]
        assert not np.any(both[5] & ~both[20])
        for lim, passed in both.items():
            totals[lim] += passed
            least = min(item[f"kept_{H}_{lim}"] for H in (868,900))
            item[f"all_{lim}"] = int(passed[0])
            item[f"majority_{lim}"] = int(2*least>n)
            item[f"shuffled_{lim}"] = int(passed[1:].sum())
        records.append(item)
    return records, certs, totals


def describe(rows, certs, totals):
    days = sorted({r["day"] for r in rows})
    print("Cases, dates, files, pairs:",len(rows),len(days),len({r["file"] for r in rows}),
          sum(r["n"] for r in rows))
    print("Nonempty trajectories supplied for independent verification:",len(certs))
    for lim, counts in totals.items():
        def tally(kept):
            full = [r for r in kept if r[f"all_{lim}"]]
            return (len(full),len({r["day"] for r in full}),
                    sum(r[f"majority_{lim}"] for r in kept))
        all_n, dates, majority = tally(rows)
        assert all_n == counts[0]
        print(f"Speed {lim} m/s: full {all_n} on {dates} dates, strict majority {majority}")
        for H in (868,900):
            k = [r[f"kept_{H}_{lim}"] for r in rows]
            print(f"  H={H} retained {sum(k)}, nonempty {sum(x>0 for x in k)},",
                  "full",sum(x==r["n"] for x,r in zip(k,rows,strict=True)))
        if lim == 20:
            print("Primary threshold reached:",all_n >= 6 and dates >= 4)
        s = counts[1:]
        print("  Shuffle full passes (both depths) min/median/max, ties or above:",
              int(s.min()),float(np.median(s)),int(s.max()),int((s>=all_n).sum()),"of",len(s))
        print("  Shuffle frequencies (total passes, number of draws):",
              sorted((int(v),int((s==v).sum())) for v in np.unique(s)))
        print("  Omit date, remaining windows, full, full dates, majority")
        for d in days:
            kept = [r for r in rows if r["day"] != d]
            print(" ",d,len(kept),*tally(kept))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    measurements, output, certificates = map(Path,sys.argv[1:])
    rows, certs, totals = solve(json.loads(measurements.read_text(encoding="ascii")))
    with certificates.open("x",encoding="ascii") as f:
        json.dump(certs,f,separators=(",",":"),allow_nan=False)
    with output.open("x",encoding="ascii",newline="") as f:
        w = csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    describe(rows,certs,totals)
