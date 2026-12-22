"""HS-02. python -I hawaii_followup.py /path/to/T1539/experiments"""
from itertools import product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hawaii_selection as hs


def panel(data):
    tables = hs.prepare(data)
    output = Path(__file__).with_name("hawaii-selection-output.txt").read_text()
    saved = {tuple(line.split()[:2]) for line in output.splitlines() if line.startswith("2017-")}
    certified = set()
    cases = []
    for row in data[0]:
        key = row["encounter"]
        if len(key) <= 10 or "endfire" in row["flags"]:
            continue
        counts = hs.check(row, tables)
        if isinstance(counts, str):
            continue
        start, end = map(float,(row["start"], row["end"]))
        minute, = [m for m in tables[key] if m[0]+3.0002 < start and end < m[0]+56.9998]
        t = minute[2] - (end-minute[0])
        offsets = abs(minute[3][(t > .0002) & (t < 1.9998)] - float(row["delay_ms"]))
        near = int((offsets < .999).sum())
        away = int((offsets > 2.001).sum())
        assert near == counts["short"]
        side = data[2][key]
        status = "kept"
        if counts["below"]:
            status = "out"
            if counts["up"]:
                assert counts["possible"]
                certified.add((key, row["start"]))
                status = "add"
            elif counts["possible"]:
                status = "maybe"
        cases.append(dict(status=status, part=side["by_encounter"], clear=not row["flags"],
                          field=side["encounter"], local3=near>=3, local1=near>=1, away3=away>=3))
    assert len(cases) == 262 and certified == saved and len(saved) == 20
    return cases


def report(label, cases):
    old, add, maybe = ([r for r in cases if r["status"] == k] for k in ("kept","add","maybe"))
    print(label, "all kept add maybe", len(cases),len(old),len(add),len(maybe))
    if not old:
        print("no baseline")
        return
    for metric in ("local3","local1","away3"):
        den = len(old)
        hits = sum(r[metric] for r in old)
        baseline = hits/den
        base = old + add
        known = sum(r[metric] for r in base)
        values = []
        for include in product((False, True), repeat=len(maybe)):
            extra = [x for x, yes in zip(maybe, include) if yes]
            values.append((known+sum(x[metric] for x in extra))/(len(base)+len(extra)))
        # Direct extrema. Adding all optional failures minimizes the proportion.
        successes = sum(x[metric] for x in maybe)
        assert min(values) == known/(len(base)+len(maybe)-successes)
        assert max(values) == (known+successes)/(len(base)+successes)
        print(" ", metric, "hits", hits, "of", den,
              "original %.3f range %.3f %.3f change pp %+.3f %+.3f" %
              tuple(100*v for v in (baseline, min(values), max(values),
                                    min(values)-baseline, max(values)-baseline)))


def main(root):
    rows = panel(hs.read(root))
    test = [r for r in rows if r["part"] == "held out"]
    dev = [r for r in rows if r["part"] == "development"]
    assert (len(test), len(dev)) == (235,27)
    report("held", test)
    report("development", dev)
    report("pooled", rows)
    report("held clean", [r for r in test if r["clear"]])
    for f in sorted({r["field"] for r in test if r["status"] in {"add","maybe"}}):
        report("without "+f, [r for r in test if r["field"] != f])


if __name__ == "__main__":
    main(Path(sys.argv[1]))
