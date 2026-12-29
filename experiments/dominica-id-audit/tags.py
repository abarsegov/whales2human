"""ID29-02. Compare printed labels at shared catalogue numbers."""
from collections import Counter
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from history import census, csv_rows, day, pair, workbook, signature


def by_number(r):
    return int(r["codaNUM2018"])


def tagdate(b):
    return day(b["Date"].replace("מרץ", "03").replace("מאי", "05"))


def same_date(a, b):
    return day(a["Date"]) == tagdate(b)


def same_count(a, b):
    return int(a["nClicks"]) == int(b["nClicks"])


def category(v):
    return v if v in ("0", "9999") else "other"


def show(label, rows):
    print(label, "n", len(rows),
          "date-diff", sum(not same_date(a,b) for a,b in rows),
          "count-diff", sum(not same_count(a,b) for a,b in rows),
          "id-diff", sum(a["IDN"] != b["IDN"] for a,b in rows))
    print("  focal/role1/name", census(Counter(
        (b["Focal"] or "missing", int(b["Whale"] == "1"),
         b["Name"] if b["Name"] in ("", "UNID") else "named")
        for _, b in rows)))
    print("  distinct tag/date/name", *(len({tagdate(b) if k == "Date" else b[k] for _, b in rows})
                                        for k in ("Tag", "Date", "Name")))
    if "9999" in label:
        print("  tags", census(Counter(b["Tag"] for _, b in rows)))


def run(d, roles):
    cat = csv_rows(d/"DominicaCodas.csv", "catalogue")
    tags = csv_rows(roles, "tags")
    print("S19A to S01 by number", census(Counter(k for _, _, k in pair(tags, cat, by_number))))
    pairs = list(pair(cat, tags, by_number))
    print("S01 to S19A by number", census(Counter(k for _, _, k in pairs)))
    for group in ("9999", "0", "other"):
        panel = [(a,b) for a,b,k in pairs if k == "unique" and category(a["IDN"]) == group]
        show(group, panel)
        show(group+" date+count", [(a,b) for a,b in panel if same_date(a,b) and same_count(a,b)])
    hist = workbook(d)
    coverage = Counter()
    for (a,b,k), (a2,h,m) in zip(pairs, pair(cat, hist, signature), strict=True):
        assert a is a2
        if a["IDN"] == "0":
            tag = "S19A" if k == "unique" else k
            past = ("S24G-"+("nonzero" if str(h["WhaleID"]) != "0" else "zero")
                    if m == "unique" else m)
            coverage[tag, past] += 1
    print("S01 zeros by unique release match", census(coverage))
    print("S01 zeros by year", census(Counter(day(r["Date"]).year for r in cat if r["IDN"]=="0")))


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]))
