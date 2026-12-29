"""ID29-03. Raw XML workbook check, then withhold the catalogue numbers."""
import csv
from collections import Counter, defaultdict
from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_EVEN
import hashlib
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET
from zipfile import ZipFile


def digest(path, h):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == h


def raw_excel(path):
    with ZipFile(path) as z:
        strings = ["".join(t.text or "" for t in s.findall(".//{*}t"))
                   for s in ET.fromstring(z.read("xl/sharedStrings.xml"))]
        xml = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
        for cells in xml.findall(".//{*}sheetData/{*}row")[1:]:
            line = {}
            for c in cells.findall("{*}c"):
                value = c.findtext("{*}v")
                if c.get("t") == "s":
                    value = strings[int(value)]
                line[re.sub("[0-9]", "", c.get("r"))] = value
            yield (date(1899,12,30) + timedelta(days=int(line["P"])),
                   int(line["B"]), line["C"], [line[i] for i in "DEFGHIJKL"],
                   line["O"], line["M"])


def csv_file(path):
    with path.open(encoding="utf-8-sig", newline="") as src:
        for r in csv.DictReader(src):
            d,m,y = re.split(r"[-/]", r["Date"])
            m = {"מרץ":"3", "מאי":"5"}.get(m,m)
            yield (date(int(y),int(m),int(d)), int(r["nClicks"]), r["Duration"],
                   [r["ICI"+str(i)] for i in range(1,10)], r["IDN"], r)


def bucket(rows, length):
    out = defaultdict(list)
    for r in rows:
        vals = ([r[2]] if length else []) + r[3]
        # Round to the nearest 0.1 ms, with ties going to the even integer.
        code = tuple(int((Decimal(v)*10000).to_integral_value(rounding=ROUND_HALF_EVEN))
                     for v in vals)
        out[(r[0],r[1],code)].append(r)
    return out


def historical(cat, old, length):
    left = bucket(cat, length)
    right = bucket(old, length)
    assert sum(len(x) for x in right.values()) == 4116
    assert all(len(left[k]) == len(v) for k,v in right.items())
    multi = [k for k,v in right.items() if len(v) > 1]
    print("historical length", length, "distinct keys", len(right),
          "nonunique groups/rows", len(multi), sum(len(right[k]) for k in multi))
    shared = Counter()
    for k, records in right.items():
        if len(records) > 1:
            continue
        x, y = left[k][0][4], records[0][4]
        if x in {"59871", "6070/6068", "59871?", "5981/5978"} or (x == "0" and y != "0"):
            shared[x, y] += 1
    print("unique special and zero to labelled", sorted(shared.items()))
    assert shared == {("59871","59871"):4, ("6070/6068","6070/6068"):14,
                      ("59871?","0"):1, ("5981/5978","0"):1, ("0","6070/6068"):146}
    pure = sum(len({r[4] for r in left[k]+right[k]}) == 1 for k in multi)
    print("nonunique groups with one common label on both sides", pure)
    # Different labels may have the same timing signature. Count matches
    # under every admissible ordering without selecting a preferred pairing.
    from itertools import permutations
    for k in sorted(multi):
        x, y = [sorted(r[4] for r in source[k]) for source in (left,right)]
        assert len(x) <= 7
        matches = [sum(a == b for a,b in zip(x,p)) for p in permutations(y)]
        print("  group size", len(x), "distinct labels", len(set(x)), len(set(y)),
              "same multiset", x == y, "agreements", min(matches), max(matches),
              "all labelled", "0" not in x+y)


def check_figure(old):
    # Typed columns read directly from Gero et al. supplement Fig S4.
    # The workbook encodes the subscript in 1+3₂ as the final 2.
    table = {
        "Antigone": {"4R1":2,"1+32":1},
        "Jocasta": {"4R1":1,"5R1":33,"5R2":5,"1+1+3":22,"6D":1,"8I":2},
        "Laius": {"5R2":1,"1+1+3":76},
        "Sophocles": {"1+32":1,"5R1":23,"5R2":7,"1+1+3":54,"2+3":3,"8I":2,
                      "8D":1,"9I":3,"9D":1},
        "Oedipus": {"1+32":1,"4D":1,"1+1+3":130},
    }
    by_id = defaultdict(Counter)
    for r in old:
        if r[4] != "0" and r[5] != "NOISE":
            by_id[r[4]][r[5]] += 1
    for name, target in table.items():
        match = [k for k, v in by_id.items() if v == target]
        print("S4 typed profile", name, match)
        assert len(match) == 1
        if name in ("Antigone","Jocasta"):
            assert match == [{"Antigone":"59871","Jocasta":"5987"}[name]]


def no_number(cat, new):
    # The early join used duration and intervals. The newer CSV has
    # unrounded duration, so compare the count and nine intervals only.
    a, b = bucket(cat, False), bucket(new, False)
    for target in ("9999","0","other"):
        c = Counter()
        for k, subset in a.items():
            for r in subset:
                if r[0].year < 2014 or (r[4] if r[4] in ("0","9999") else "other") != target:
                    continue
                if k not in b:
                    c["absent"] += 1
                elif len(subset) != 1 or len(b[k]) != 1:
                    c["ambiguous"] += 1
                else:
                    u = b[k][0]
                    if r[5]["codaNUM2018"] != u[5]["codaNUM2018"]:
                        c["different-number"] += 1
                    elif r[4] != u[4]:
                        c["different-IDN"] += 1
                    else:
                        c["agree"] += 1
                        if target == "9999":
                            v = u[5]
                            assert (v["Tag"],v["Name"],v["Whale"],v["Focal"]) == (
                                "sw103a","UNID","1","1.0")
        print("without number 2014-16", target, sorted(c.items()))


def main(d, roles):
    digest(d/"DominicaCodas.csv","53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45")
    digest(d/"Gero.xlsx","832718e7a5802bfcd050b1146c04efff6baa59dd752018847f8c37b57d6ad6bc")
    digest(roles,"17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    cat, old, new = list(csv_file(d/"DominicaCodas.csv")), list(raw_excel(d/"Gero.xlsx")), list(csv_file(roles))
    assert (len(cat),len(old),len(new)) == (8719,4116,3933)
    assert sum(r[4] == "0" for r in old) == 2415
    assert all(r[4] for r in old + cat)
    for length in (True, False):
        historical(cat, old, length)
    check_figure(old)
    no_number(cat, new)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
