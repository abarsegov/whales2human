"""SXR-01. Identify 16 kHz sample objects without consulting movement estimates."""
from base64 import b64decode
from collections import Counter
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from sxq_inventory import blocks, data, date, rows


def candidates(cal, verbose=False):
    all_files = data(cal)
    sq = {date(r["recording"]) for r in rows(ROOT/"sxq-coverage.csv", "60d958c61cc123bb5c8f367e26fc068ee34a5fa2")}
    bp = {date(r["recording"]) for r in rows(ROOT/"dia-gate.csv", "f12c995e8c2a2238cef475a9afee97a09c89bf05")
          if r["recording"].startswith("AMAR705.")}
    active = {}
    high = {f:v for f,v in all_files.items() if not v["low"]}
    assert len(high) == 112
    if verbose:
        print("Roster sample, one-object, SXQ dates, BPF dates", len(all_files), len(high), len(sq), len(bp))
        print("Array n registry station-fit season-date SXQ-date BPF-date break retained dates blocks bytes")
    for k in sorted({v["dep"] for v in high.values()}):
        tally = Counter()
        names = []
        for f, v in high.items():
            if k != v["dep"]:
                continue
            tally["n"] += 1
            r, = v["parts"]
            site = v["site"]
            station = site+"/adeon_"+site+"_"+f.split(".")[0].lower()+".1-2-3-4.16"
            cfg = v["cal"]
            valid = v["valid"] and r["name"] == f"adeon/audio/{station}/audio/{f}"
            valid = valid and len(b64decode(r["md5"], validate=True)) == 16
            match = cfg.get("station") == station and all(field in cfg for field in ("up","T"))
            flags = (v["date_a"] or v["date_b"], date(f) in sq, date(f) in bp, k == "wil532")
            tally["good"] += int(valid)
            tally["fit"] += int(match)
            tally.update(i for i, flag in enumerate(flags) if flag)
            if valid and match and not any(flags):
                names.append(f)
                active[f] = v
                tally["bytes"] += int(r["size"])
        if verbose:
            print(k, tally["n"], tally["good"], tally["fit"], *(tally[i] for i in range(4)),
                  len(names), *blocks(map(date, names)), tally["bytes"])
    if verbose:
        print("Retained files dates blocks bytes", len(active), *blocks(map(date, active)),
              sum(int(v["parts"][0]["size"]) for v in active.values()))
    return dict(sorted(active.items()))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    candidates(sys.argv[1], True)
