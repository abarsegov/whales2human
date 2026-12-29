"""FL29-03. Hold matched sets fixed before checking post-call availability."""
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean
import math
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import independent
from match import avg, byrow, matched, read_cache, residuals, support


def keys(pairs):
    return {(m.row,m.d):tuple((q.j,q.d) for q in qs) for m,qs in pairs.items()}


def complete(pairs):
    return {m:qs for m,qs in pairs.items()
            if m.yflag=="ok" and all(q.yflag=="ok" for q in qs)}


def equal_encounter(values):
    d = defaultdict(list)
    entries = byrow(values)
    for e,r in {(m.e,m.row) for m in values}:
        d[e].append(entries[r])
    return mean(mean(g) for g in d.values())


def sensitivity(label,pairs):
    support(label,pairs)
    if not pairs:
        return
    values = residuals(pairs)
    overall = avg(values)
    print("  Y gap by start / encounter",f"{overall:+.8f}",f"{equal_encounter(values):+.8f}")
    drops = []
    for e in sorted({m.e for m in values}):
        keep = {m:x for m,x in values.items() if m.e!=e}
        if keep:
            drops.append(avg(keep))
            print("  omit",e,"starts",len(byrow(keep)),"Y",f"{drops[-1]:+.8f}")
    eligible = len(byrow(values))>=27 and len({m.e for m in values})>=8
    print("  at least +0.0155 and positive omissions with support",
          bool(eligible and overall>=.0155 and drops and min(drops)>0))


def main(folder):
    data = read_cache(folder)
    future = matched(data,"before")
    original = [m for rows in data.values() for m in rows if not m.j]
    assert len({m.row for m in original})==69
    support("all eligible on past alone",original)
    support("matched on past alone",future)
    # Hide both C and the availability flags. No re-use of a post-conditioned roster.
    blind = {r:[m._replace(C=None,yflag="hidden") for m in g] for r,g in data.items()}
    assert keys(future)==keys(matched(blind,"before"))
    del blind
    print("masking all later outcomes preserved matched directions")
    for category in ("ok","sparse","jump"):
        obs = {m:int(m.yflag==category) for m in future}
        ref = {m:mean(q.yflag==category for q in controls) for m,controls in future.items()}
        print(category,"counts actual/control",sum(obs.values()),
              sum(q.yflag==category for qs in future.values() for q in qs),
              "rates by start actual/control/difference",
              *(f"{v:+.8f}" for v in (avg(obs),avg(ref),avg(obs)-avg(ref))))
    primary = matched(data,"primary")
    level = matched(data,"level")
    frozen = complete(future)
    secondary = {m:qs for m,qs in primary.items() if m.site in ("BLE2018-384","BLE2019-705")}
    sensitivity("primary",primary)
    sensitivity("pulse-supported deployments",secondary)
    sensitivity("past-only choices, all four outcomes usable",frozen)
    chosen,differences = independent.verify(folder/"directions.csv")
    for mode,pairs in (("primary",primary),("level",level),("before",future)):
        assert keys(pairs)==chosen[mode], mode
        selected = complete(pairs)
        if selected:
            assert abs(avg(residuals(selected))-differences[mode])<1e-12
        else:
            assert differences[mode] is None
        print("independent match keys and gap verified",mode,len(pairs))


if __name__=="__main__":
    main(Path(sys.argv[1]))
