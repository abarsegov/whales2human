#!/bin/bash
# Barkley node, whole years in the order of plan.md, read as the development year was. Prints counts only, never a pace.
#   bash years.sh ROOT JOBS          goes on where it stopped, and stops after the first year with 32 runs of dates or more in all
set -e
here=$(cd "$(dirname "$0")" && pwd); box=$here/../pacific-boxes; root=$1; jobs=$2
for y in "2022-01-01 2023-01-01" "2023-01-01 2024-01-01" "2025-01-01 2026-01-01" "2026-01-01 2026-12-01"; do
  set -- $y; w=$root/${1:0:4}
  [ -f "$w/sets.json" ] || python3 "$box/hear.py" index BACNH "$1" "$2" "$w"
  [ -f "$w/seek.csv" ] || { python3 "$box/seek.py" BACNH "$1" "$2" 3 "$w/seek.tmp" > "$w/seek.log"; mv "$w/seek.tmp" "$w/seek.csv"; }
  [ -f "$w/cases.csv" ] || { python3 "$box/hear.py" detect "$w" "$w/seek.csv" "$jobs" | tail -1; python3 "$box/together.py" track "$w" 4; python3 "$here/next_dive.py" cases "$w" "$w/cases.csv"; }
  date -u +"%d %H:%M UTC"
  python3 "$here/next_dive.py" count "$root"/*/cases.csv | tee "$root/count.txt"
  if [ "$(sed 's/.* in \([0-9]*\) runs.*/\1/' "$root/count.txt")" -ge 32 ]; then echo enough; break; fi
done
