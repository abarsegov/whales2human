#!/bin/bash
# Barkley node, the sets of 2022 and 2023 whose four files start apart, see plan.md. Prints counts only, never a pace.
#   bash apart.sh ROOT KNOWN JOBS          after years.sh has looked through the year. KNOWN: together.pkl of 2021. Goes on where it stopped
set -e
here=$(cd "$(dirname "$0")" && pwd); box=$here/../pacific-boxes; root=$1; known=$2; jobs=$3
for y in "2022-01-01 2023-01-01" "2023-01-01 2024-01-01"; do
  set -- $y; w=$root/${1:0:4}a; seek=$root/${1:0:4}/seek.csv
  [ -f "$w/sets.json" ] || python3 "$box/apart.py" index BACNH "$1" "$2" "$w"
  [ -f "$w/clocks.csv" ] || python3 "$box/apart.py" clocks "$w" "$seek" "$known" "$jobs"
  [ -f "$w/cases.csv" ] || { python3 "$box/apart.py" detect "$w" "$seek" "$jobs" | tail -1; python3 "$box/together.py" track "$w" 4; python3 "$here/next_dive.py" cases "$w" "$w/cases.csv"; }
  date -u +"%d %H:%M UTC"
  python3 "$here/next_dive.py" count "$root"/*/cases.csv
done
