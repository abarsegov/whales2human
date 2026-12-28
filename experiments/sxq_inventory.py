"""SXQ. Reconstruct the original sample inventory before looking for any early forecasts."""
from collections import Counter, defaultdict
import csv
from datetime import datetime
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from sxp_input import check, date, GEO

SAMPLE = ROOT/"depth-elsewhere/from-sound/sample.csv"
OBJECTS = ROOT/"depth-elsewhere/from-sound/sound.csv"
MINUTES = ROOT/"adeon/corrected/season-minutes.csv"
DIVES = ROOT/"adeon/corrected/season-dives.csv"


def rows(path, pin):
    return csv.DictReader(check(path, pin).decode("utf-8-sig").splitlines())


def blocks(dates):
    d = sorted({datetime.strptime(s, "%Y%m%d").toordinal() for s in dates})
    return len(d), int(bool(d))+sum(b-a > 1 for a, b in zip(d, d[1:]))


def data(cal):
    config = json.loads(check(Path(cal), GEO))
    sample, parts, aliases = {}, defaultdict(list), set()
    for r in rows(SAMPLE, "d9fa8de3ae6a4103dd58ebedaa2ec331eaee70cd"):
        k = r["deployment"], r["file"]
        assert k not in sample
        sample[k] = r
    for r in rows(OBJECTS, "6f8ce04fe24fd6d925091582d107a42faba6ae41"):
        if r["use"] != "sample":
            continue
        assert r["name"] not in aliases
        aliases.add(r["name"])
        parts[r["deployment"], r["file"]].append(r)
    assert sample.keys() == parts.keys()
    a = {r["recording"] for r in rows(DIVES, "a59e9e9e4763121c5c33a7f931a57b7a0a26510e")}
    b = {r["recording"] for r in rows(MINUTES, "9c74a7ffa75b37951199c2294f5cb76cac800de0")}
    dates_a, dates_b = set(map(date, a)), set(map(date, b))
    out = {}
    for k in sorted(sample):
        dep, stamp = k
        site, rec = dep[:3], "AMAR"+dep[3:]
        assert site in ("wil", "sav")
        f = f"{rec}.{stamp}Z.flac"
        assert f not in out
        z = sorted(parts[k], key=lambda r: r["name"])
        cfg = config.get(site+rec, {})
        valid = sum(int(r["size"]) for r in z) == int(sample[k]["size"])
        valid = valid and all(int(r["size"]) > 0 and re.fullmatch("[0-9a-f]{64}", r["sha256"]) for r in z)
        low = len(z) == 4
        good = False
        if low:
            station = site+"/adeon_"+site+"_"+rec.lower()
            for i, r in enumerate(z, 1):
                tag = f"/audio/{rec}.{i}.{stamp}Z.flac"
                assert r["name"] in {"adeon/audio/"+station+f".{i}"+s+tag for s in ("", "tr")}
            good = (cfg.get("station") == station and cfg.get("snr") == 9 and cfg.get("loose") == 1.5)
        else:
            assert len(z) == 1 and z[0]["name"].endswith("/audio/"+f)
        out[f] = dict(dep=dep, group=sample[k]["group"], site=site, low=low, valid=valid,
                      cal=cfg, good=good, parts=z, in_a=f in a, in_b=f in b,
                      date_a=date(f) in dates_a, date_b=date(f) in dates_b)
    return out


def census(cal):
    rec = data(cal)
    print("All sample files, groups", len(rec), sorted(Counter(v["group"] for v in rec.values()).items()))
    print("Deployment, total, verified registry, 8k fit, exact dive/minute overlaps, date overlaps, outside names, outside dates, dates, blocks, bytes")
    for dep in sorted({r["dep"] for r in rec.values()}):
        take = {f:v for f,v in rec.items() if v["dep"] == dep}
        outside = [f for f,v in take.items() if v["valid"] and v["good"] and not (v["in_a"] or v["in_b"])]
        distinct = [f for f in outside if not (rec[f]["date_a"] or rec[f]["date_b"])]
        print(dep, len(take), *(sum(bool(v[k]) for v in take.values())
              for k in ("valid","good","in_a","in_b","date_a","date_b")), len(outside),
              len(distinct), *blocks(map(date, distinct)), sum(int(r["size"]) for f in distinct for r in rec[f]["parts"]))
    pool = [f for f,v in rec.items() if v["valid"] and v["good"] and not (v["date_a"] or v["date_b"])]
    print("Eligible names, dates, blocks, sites", len(pool), *blocks(map(date,pool)),
          sorted(Counter(rec[f]["site"] for f in pool).items()))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    census(sys.argv[1])
