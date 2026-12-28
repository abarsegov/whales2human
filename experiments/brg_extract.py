"""Recover every direction and lag for the published, fixed set of twelve windows."""
from collections import Counter
import json
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parent/"before-reply"
sys.path.insert(0, str(ROOT))
import rebuild as r
from inputs import HEIGHT, external, verify, table
from signals import FS, Recorder


def key(row):
    return row["phase"], int(row["index"])


def observations(data):
    cases = {key(z):z for z in table(ROOT/"boxes.csv") if z["passed"] == "1"}
    old = {key(z):z for z in table(ROOT/"positions.csv")}
    assert len(cases) == 12 and cases.keys() == old.keys()
    idx, _ = r.sectors.inventory(data)
    roster, _ = r.sectors.roster(data, idx)
    assert len(roster) == 427
    panel = {key(row):row for row in roster if key(row) in cases}
    assert panel.keys() == cases.keys()
    root = data/"raw/experiments/whale-minutes"
    meta = {z["recorder"]:z for z in table(root/"recorders.csv")}
    changes = table(root/"moved.csv")
    rows, events, files = [], set(), set()
    with r.duckdb.connect(":memory:", config=r.sectors.CFG) as db:
        for k in sorted(cases):
            row, expected = panel[k], cases[k]
            rec, stamp, t = row["rec"], row["stamp"], row["epoch"]
            events.add(row["mark"]["buzz"])
            files.add((rec, stamp))
            assert rec == expected["device"] and stamp[:8] == expected["day"]
            points = r.paths.peaks(db, data, stamp, rec)
            by_tick = {round(v[0]*FS):v[1:4] for v in points}
            assert len(by_tick) == len(points) and HEIGHT[rec] == 868
            sensor = Recorder(data/"raw/sound"/(rec+"_"+stamp+".flac"), meta, changes, rec, stamp)
            first = row["target"][0]
            tick = round(first*FS)
            beam = [int(row["mark"][f"late{i}_us"]) for i in range(1,5)]
            a = sensor.views(round(t*FS), sensor.direction(beam), True)
            b = sensor.views(tick, by_tick[tick])
            timing = a.compare(b, first-t)
            assert a.valid and b.valid and not any(r.witness.clipped(sensor,v) for v in (a,b))
            for name in ("A100","B100","Z100","min_ms","ceiling"):
                assert int(expected[name]) == timing[name], (k,name)
            raw, _ = r.earlier_pairs(points, t, row["center"], HEIGHT[rec])
            checks = r.witness.check(sensor,a,b,raw,by_tick,first-t,timing["ceiling"]+52)
            for field in ("fits868","fits900","central_rail","anchor_rails"):
                assert int(old[k][field]) == int(checks[field]), (k,field)
            assert checks["central_rail"] == checks["anchor_rails"] == 0

            def angles(v):
                return [[float(az),float(el)] for az,el in r.witness.local(sensor,v)]

            pairs, triplets = [], []
            for i,j,_,_ in raw:
                x, y = (sensor.views(u, by_tick[u]) for u in (i,j))
                if x.valid and y.valid:
                    assert i < j <= (t-1)*FS and tick > j
                    pairs.append(dict(tick=int(i), echo_tick=int(j), direct=angles(x), image=angles(y)))
                    triplets.append((int(x.height), int(y.height), int((tick-i+15)//16+1)))
            assert triplets == [tuple(map(int,x.split("/"))) for x in expected["triplets"].split()]
            assert len(pairs) == int(expected["anchors"]) and len(pairs) >= 4
            rows.append(dict(phase=k[0],index=k[1],day=stamp[:8],file=int(expected["file"]),
                             a_dirs=angles(a),b_dirs=angles(b),b_tick=int(tick),anchors=pairs))
    print("All triplets, current angles, ceilings and original individual counts match")
    print("Windows, A references, files, dates, anchors",len(rows),len(events),len(files),
          len(set(z["day"] for z in rows)),sum(len(z["anchors"]) for z in rows))
    print("By date", sorted(Counter(z["day"] for z in rows).items()))
    return rows


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    out = external(sys.argv[2])
    rows = observations(verify(sys.argv[1]))
    with out.open("x", encoding="ascii") as stream:
        json.dump(rows, stream, separators=(",",":"), allow_nan=False)
