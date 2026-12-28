"""Reads other years of Clayoquot Slope exactly as 2024 was read, whole years in the order of plan.md. Prints counts only, never a drift.

    python3 read.py ROOT CURRENT JOBS YEAR [YEAR ...]       ROOT/YEAR/CQSH holds sets.json of ../pacific-boxes/hear.py index. Goes on where it stopped

After each year: runs of dates that have pairs and a current of the hour, over all years. Stops with ENOUGH of them. Whether to go on depends on nothing but this count."""
import sys
from pathlib import Path

import beyond as B                                                           # finds ../pacific-boxes
import weeks

ENOUGH = 48


def main(root, current, jobs, *years):
    tables = []
    for y in years:
        place, table = Path(root) / y / "CQSH", Path(root) / y / "tracks.csv.gz"
        if not table.exists():
            weeks.main(Path(root) / y, int(jobs), 52, int(y), ("CQSH",))
            print(weeks.run("together.py", "write", table, place), flush=True)
        tables.append(str(table))
        r, run = B.pairs(tables, current)
        print(f"{', '.join(years[:len(tables)])}: {len(r)} pairs on {run[-1] + 1 if len(run) else 0} runs of dates with a current of the hour", flush=True)
        if len(run) and run[-1] + 1 >= ENOUGH:
            print("enough", flush=True)
            return


if __name__ == "__main__":
    main(*sys.argv[1:])
