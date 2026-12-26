"""known-dates.csv: every date on which a whale at the two places had been seen by @lemonleks or by us before 26 December 2026, with or without a distance

    python3 known_dates.py distances.csv TRACKS.csv.gz ...

distances.csv: table of @lemonleks. TRACKS: built-inside, inner-tracks, again-tracks and sides-tracks of experiments/aeon in pull request 3410. The date is that in the name of the recording, UTC."""
import csv
import gzip
import sys
from pathlib import Path

from tide_inside import PLACE

OURS = {("aeon2", "AMAR507"): "second", ("aeon2-ecs", "AMAR507"): "second", ("aeon2-ecs", "AMAR705"): "second",
        ("aeon4", "AMAR504"): "jordan", ("aeon4", "AMAR509"): "jordan", ("aeon4", "AMAR679"): "jordan", ("aeon4-job", "AMAR929"): "jordan"}

seen = {}
for r in csv.DictReader(open(sys.argv[1])):
    if r["recorder"] in PLACE:
        seen.setdefault((PLACE[r["recorder"]], r["recording"][:8]), set()).add("table")
for path in sys.argv[2:]:
    for r in csv.DictReader(gzip.open(path, "rt")):
        unit, when = r["recording"].split(".")[:2]
        place = OURS.get((r["station_day"][:-8], unit))
        if place:
            seen.setdefault((place, when[:8]), set()).add("ours")
with open(Path(__file__).with_name("known-dates.csv"), "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["place", "date", "seen_by"])
    w.writerows([*k, " ".join(sorted(v))] for k, v in sorted(seen.items()))
for place in ("second", "jordan"):
    v = [x for (p, _), x in seen.items() if p == place]
    print(f"{place}: {len(v)} dates, {sum('table' in x for x in v)} in the table, {sum(x == {'ours'} for x in v)} in our tracks alone")
