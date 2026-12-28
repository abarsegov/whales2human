"""Reads other years of Clayoquot Slope as 2024 was read, whole years in the order of plan.md. Prints counts only, never a drift.

    python3 read.py ROOT CURRENT JOBS YEAR [YEAR ...]       ROOT/YEAR/CQSH holds sets.json of ../pacific-boxes/hear.py index. Goes on where it stopped

A year has 52 weeks from 1 January, the one or two days after them belong to none. Weeks without a single set of files are left out, so 2020 begins in September.
weeks.py would stop inside a year at 48 runs of dates. That stop is taken out here: a year is read to its end, and its table counts only if every week of it is in weeks.txt.
After each year the current of its dates with whales in company is fetched. Then: runs of dates that have pairs and a current of the hour, over all years. Stops with ENOUGH of them. Whether to go on depends on nothing but this count."""
import datetime as dt
import json
import sys
from pathlib import Path

import beyond as B                                                           # finds ../pacific-boxes
import current as C
import weeks

ENOUGH = 48
every_week = weeks.order


def order(place, year):
    """the weeks of weeks.py in its order, those without a set of files left out"""
    days = {k[:8] for k in json.loads((place / "sets.json").read_text())["sets"]}
    return [w for w in every_week(year) if any((w + dt.timedelta(d)).strftime("%Y%m%d") in days for d in range(7))]


def whole(place, year):
    done = place / "weeks.txt"
    return done.exists() and set(done.read_text().split()) == {str(w) for w in order(place, year)}


def main(root, current, jobs, *years):
    tables, weeks.ENOUGH = [], 10 ** 9
    for y in map(int, years):
        place, table = Path(root) / str(y) / "CQSH", Path(root) / str(y) / "tracks.csv.gz"
        if not table.exists():
            weeks.order = lambda year: order(place, year)
            weeks.main(Path(root) / str(y), int(jobs), 52, y, ("CQSH",))
            if not whole(place, y):
                raise SystemExit(f"{y} is not read to its end")
            print(weeks.run("together.py", "write", table, place), flush=True)
        if not whole(place, y):
            raise SystemExit(f"the table of {y} was written before the year was read to its end")
        tables.append(str(table))
        C.get(current, table)                                                # only dates with whales in company, prints no drift
        r, run = B.pairs(tables, current)
        n = run[-1] + 1 if len(run) else 0
        print(f"{', '.join(years[:len(tables)])}: {len(order(place, y))} weeks in {y}. {len(r)} pairs on {n} runs of dates with a current of the hour", flush=True)
        if n >= ENOUGH:
            print("enough", flush=True)
            return


if __name__ == "__main__":
    main(*sys.argv[1:])
