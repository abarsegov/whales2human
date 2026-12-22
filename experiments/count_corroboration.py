"""Count-blind timing links at the fixed return triples, plan da6f71c5."""
from argparse import ArgumentParser
from collections import defaultdict
import csv
from hashlib import sha256
from math import fsum
from pathlib import Path
import sys
from typing import NamedTuple

import xlrd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import return_destination as rd

ALIGN = "902299feba039924574ecadc2dd09c26db8537b2ec8dfefff5c39f87d49b3959"
MANIFEST = "eafbf73d631ded17b92aed2ff31c1438aa707f1bd9c700850bd39706a88de23c"


class Start(NamedTuple):
    row: tuple
    time: float


def index(args):
    # These times, recording identities and row addresses are all that is
    # passed into the linker. No lengths of individual codas are used there.
    counts, times = {}, {}
    with args.retagged.open(encoding="utf-8-sig", newline="") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            key = (r["Tag"][2:], r["REC"], i)
            times[key] = float(r["TsTo"])
            counts[key] = int(r["nClicks"])
    assert sha256(args.manifest.read_bytes()).hexdigest() == MANIFEST
    sheets = [line.split() for line in args.manifest.read_text().splitlines()
              if line.endswith(".xls")]
    assert len(sheets) == 30
    for digest, rel in sheets:
        path = args.s04 / Path(rel).name
        assert sha256(path.read_bytes()).hexdigest() == digest
        sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
        for i in range(1, sheet.nrows):
            values = [t for t in sheet.row_values(i)[4:] if t != ""]
            if values:
                key = (path.stem[2:6], path.stem, i+1)
                times[key] = float(values[0])
                counts[key] = len(values)
    return counts, times


def windows(times):
    recs, result = defaultdict(list), defaultdict(list)
    for key, t in times.items():
        recs[key[:2]].append(Start(key, t))
        result[key[0]]
    for (tag, rec), starts in recs.items():
        starts.sort(key=lambda a: (a.time, a.row))
        for i in range(2, len(starts)-2):
            five = starts[i-2:i+3]
            gaps = [b.time-a.time for a, b in zip(five, five[1:])]
            if min(gaps) <= 0 or max(gaps) > 12 or min(gaps[1:3]) <= .020:
                continue
            result[tag].append(five)
    return result


def links(api, win, primaries):
    found = {}
    centers = set()
    for tag in sorted(primaries):
        views = [t for t in win if t != tag and t[:3] == tag[:3]]
        left = win[tag]
        alt = [w for t in views for w in win[t]]
        other = [w for t in win for w in win[t] if tag[:3] != t[:3]
                 and (t[:3] in ("140", "143")) == (tag[:3] in ("140", "143"))]
        raw = api.pairs(left, alt)
        pairs = api.unique_links(raw)
        decoy = api.pairs(left, other)
        print("links", tag, len(left), len(alt), len(raw), len(pairs),
              len(left)*len(other), len(decoy))
        found.update(pairs)
        if views:
            centers.update(w[2].row for w in left)
    return found, centers


def key(c):
    return c.rec[2:6] if c.tag in ("140", "143") else c.tag, c.rec, c.row


def trip(e):
    return e.p, e.a, e.b


def run(args):
    assert sha256(args.align.read_bytes()).hexdigest() == ALIGN
    sys.path.insert(0, str(args.align.parent.resolve()))
    import tempo_view_agreement as api
    assert Path(api.__file__).resolve() == args.align.resolve()
    _, s01, _ = api.inventory(args.dialogues)
    real, wrong, _, sample = api.matches(s01)
    assert len(real) == 225 and not wrong and sample[1:] == (61280, 0, 3007159)
    print("S01 check", len(real), sample)
    rc, rows, n, streak, _ = rd.inputs(args)
    counts, times = index(args)
    marks = {c for e in rows for c in trip(e)}
    assert all(counts[key(c)] == n[c] and abs(times[key(c)]-c.start/rc.S) < 1e-8 for c in marks)
    win = windows(times)
    print("links tag centers altCenters raw unique controlComparisons controlHits")
    alt, attempted = links(api, win, {key(c)[0] for c in marks})
    changed = {c: counts[alt[key(c)]] for c in marks if key(c) in alt}
    copy = n.copy()
    copy.update(changed)
    g, updated = {}, {}
    for d in rc.DAYS:
        train = [e for e in rows if e.b.tag in rc.EARLY and e.b.tag != d]
        base = rd.fit(train, n, streak)
        transfer = d in rc.LATER + rc.PANELS[2]
        if transfer:
            # Only change counts for this test day, fixing every training mark.
            test = n.copy()
            test.update({c: k for c, k in changed.items() if c.tag == d})
            revised = rd.fit(train, test, streak)
        for e in rows:
            if e.b.tag == d:
                g[e] = base(e, n[e.a])
                if transfer:
                    updated[e] = revised(e, test[e.a])

    def full(e):
        return all(c in changed for c in trip(e)) and len({alt[key(c)][:2] for c in trip(e)}) == 1

    for panel, name, expected in zip(rc.PANELS, rd.NAMES, (-.903817, 2.286372, 1.989183, .167923)):
        arm = [e for e in rows if e.b.tag in panel]
        assert abs(fsum(g[e] for e in arm)-expected) < 1e-6
        used = {c for e in arm for c in trip(e)}
        linked = used.intersection(changed)
        print(name, "used centersWithAltTag linked sameCount", len(used),
              sum(key(c) in attempted for c in used), len(linked),
              sum(changed[c] == n[c] for c in linked))
        can = [e for e in arm if n[e.p] != n[e.b] and n[e.a] != n[e.p]]
        for label, sub in (("all", arm), ("eligible", can), ("hit", [e for e in can if n[e.b] == n[e.a]])):
            triples = [e for e in sub if full(e)]
            print(label, "returns any full agree", len(sub), sum(any(c in changed for c in trip(e)) for e in sub),
                  len(triples), sum(all(changed[c] == n[c] for c in trip(e)) for e in triples))
        for e in can:
            if full(e):
                print("full switch", name, e.b.tag, "rows", *(c.row for c in trip(e)),
                      "vs", *(alt[key(c)][2] for c in trip(e)),
                      "counts", *(n[c] for c in trip(e)), "vs", *(changed[c] for c in trip(e)))
        if name in ("later", "May"):
            for e in arm:
                if g[e] == max(g[z] for z in arm):
                    print("maximum", name, e.b.tag, e.b.rec, e.b.row,
                          "P A B counts", *(n[c] for c in trip(e)),
                          "eligible centers", *(int(key(c) in attempted) for c in trip(e)),
                          "alt counts", *(changed.get(c, "-") for c in trip(e)), "full", full(e))
            print("transfer", name, "touched rescored oldBits newBits",
                  sum(any(copy[c] != n[c] for c in trip(e)) for e in arm),
                  sum(abs(updated[e]-g[e]) > 1e-12 for e in arm),
                  f"{fsum(g[e] for e in arm):+.8f}", f"{fsum(updated[e] for e in arm):+.8f}")


if __name__ == "__main__":
    parser = ArgumentParser()
    for arg in ["code", "retagged", "s01", "s04", "align", "dialogues", "manifest"]:
        parser.add_argument("--"+arg, type=Path, required=True)
    run(parser.parse_args())
