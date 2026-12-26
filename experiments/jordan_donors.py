"""JS-01. Validate the external slope table and local bearing inputs."""
from collections import Counter
import csv
from hashlib import sha256
from pathlib import Path
import re
import sys
from types import SimpleNamespace
from urllib.request import urlopen

import numpy as np

# Clean repository replay uses same folder. A scratch run can use the archived experiments subfolder.
HERE = Path(__file__).resolve().parent
ROOT = HERE if (HERE / "jordan_current.py").exists() else HERE / "experiments"
sys.path.insert(0, str(ROOT))
import jordan_current as jc

URL = "https://raw.githubusercontent.com/lemonleks/whales2human/5c181ceb9070a4a042b1e5d9072797b36b088180/experiments/whale-minutes/speeds.csv"
DIGEST = "7c1452cd35e6893d624a58ad68dd075508bd5b9bb4284d87f16bb2676b1d9564"


def donors(path, fetch=False):
    if fetch and not path.exists():
        with urlopen(URL, timeout=40) as resp:
            data = resp.read()
        assert sha256(data).hexdigest() == DIGEST
        with path.open("xb") as out:
            out.write(data)
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Unexpected speed table version")
    with path.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 3198 == len({(r["recorder"], r["recording"], r["whale"]) for r in rows})
    use = [r for r in rows if int(r["minutes"]) >= 5
           and max(float(r["along_error"]), float(r["across_error"])) <= .15]
    assert len(use) == 368
    a, b, dist, seconds = np.array([[float(r[k]) for k in ("along", "across", "range", "seconds")]
                                     for r in use]).T
    assert np.all(np.isfinite(a+b+dist+seconds)) and min(dist) > 0
    total = np.hypot(a,b)
    for value, goal in [(total, [.37,.58,.84,1.06,1.29]), (abs(b), [.10,.24,.46,.72,.97])]:
        q = np.percentile(value,[10,25,50,75,90])
        print("quantiles m/s", jc.fmt(q))
        assert [f"{v:.2f}" for v in q] == [f"{v:.2f}" for v in goal]
    recs = [r["recorder"] for r in use]
    sites = np.array([re.split(r"20[0-9]{2}", r)[0] for r in recs])
    dates = np.array([r["recording"][:8] for r in use])
    recordings = Counter((r["recorder"],r["recording"]) for r in use)
    print("rows selected dates station-dates recordings max per recording",len(rows),len(use),
          len(set(dates)), len(set(zip(sites,dates))),len(recordings), max(recordings.values()))
    print("by recorder", sorted(Counter(recs).items()))
    print("by site",sorted(Counter(sites.tolist()).items()))
    print("range m / span s min Q1 Q2 Q3 max", jc.fmt(np.percentile(dist,[0,25,50,75,100])),
          jc.fmt(np.percentile(seconds,[0,25,50,75,100])))
    return SimpleNamespace(along=a, across=b, total=total, dist=dist, dates=dates, sites=sites)


def jordan(water):
    p = jc.make(jc.pairs(ROOT))
    assert round(p.obs, 8) == .29020642
    print("Jordan pairs, alignment, quartiles", len(p.c), f"{p.obs:.8f}", jc.fmt(p.quartiles))
    return p, jc.flow(p, water)


if __name__ == "__main__":
    donors(Path(sys.argv[1]), "--fetch" in sys.argv)
    jordan(Path(sys.argv[2]))
