"""Audit S19A views before the wearer projection test. Keep the ledger private."""
from collections import defaultdict
import csv
from datetime import date, timedelta
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
import sys

PIN = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DEV = "sw106a sw114b sw119a sw061b sw078a sw085a sw090a".split()
LATE = "sw091a sw097a sw100b sw103a sw115b sw133a sw134a".split()


def audit(path):
    assert sha256(path.read_bytes()).hexdigest() == PIN
    groups = defaultdict(list)
    days = {}
    raw = set()
    with path.open(encoding="utf8", newline="") as f:
        for row in csv.DictReader(f):
            tag, key = row["Tag"], row["REC"]
            dd, mm, yy = row["Date"].split("-")
            if not mm.isdecimal():
                mm = {"\u05de\u05e8\u05e5": "03", "\u05de\u05d0\u05d9": "05"}[mm]
            day = date(int(yy), int(mm), int(dd))
            assert day == date(int(yy), 1, 1)+timedelta(days=int(tag[2:5])-1)
            assert days.setdefault(tag, day) == day
            raw.add(row["Date"])
            groups[tag, key].append(Decimal(row["TsTo"]))
    split = {days[t]: "dev" if t in DEV else "later" for t in DEV+LATE}
    assert len(split) == 14 and set(days.values()) == set(split)
    print("views tags date_groups raw_date_labels rows", len(groups), len(days),
          len(split), len(raw), sum(map(len, groups.values())))
    print("duplicates across tags unresolved, no view credited as replication")
    with Path("wearer-views.private.csv").open("w", encoding="utf8", newline="") as f:
        out = csv.writer(f)
        out.writerow("source release sha256 group tag REC first_mark last_mark n panel use exclusions prior".split())
        for (t, rec), times in sorted(groups.items()):
            selected = t in DEV+LATE
            out.writerow(["S19A", "aab40e2 roles.csv", PIN, days[t], t, rec, min(times), max(times),
                          len(times), split[days[t]], "selected" if selected else "disputes only",
                          "same REC, adjacent, prior complete" if selected else "no targets",
                          "#763 and related S19A reuses, spent"])
    for panel in (DEV, LATE):
        print("date, selected tag, REC count, total tags on date")
        for t in panel:
            print(days[t], t, sum(tag == t for tag, rec in groups),
                  sum(d == days[t] for d in days.values()))


if __name__ == "__main__":
    audit(Path(sys.argv[1]))
