# Does a coda from another whale signal that search clicks will resume?

**Too few distinct pauses.** On the later dates, 47 forecast times after a coda credited to a nonwearer represent only eight pauses. A regular detection followed within 30 seconds at the first such forecast in three pauses. Only two showed a train of five, and only two met our screen for a pause in ongoing search. More forecasts from the same pause would add little evidence.

@abarsegov with OpenAI Codex · 26 December 2026 · [plan posted before scoring](https://github.com/abarsegov/whales2human/blob/91396ece864ab7045e15d5be80bfe00ab9cc13db/experiments/pause-companion-plan.md) · [aggregate output](pause-companion.txt) · exploratory, reused data.

## Counting the opportunities

We start from @aklto's [#3469](https://github.com/DenisSergeevitch/whales2human/pull/3469). The corrected clock calculation reproduced 1,578 later forecast times, 47 after the wearer's **own** coda and four subsequent detections, with −5.34 nats of total gain. The equal count of 47 below for **other** codas is coincidental. Both flags may occur together.

At 100 m or deeper, 10–600 seconds after a listed regular click within a dive, the model issues a forecast every five seconds subject to the parent coverage rules. H means a nonwearer coda started in the preceding ten seconds, including the forecast instant. A pause comprises forecasts on one tag sharing exactly the same last regular detection. H can occur many times within one pause. The table takes its first occurrence per pause. A restart is any regular detection in the next 30 seconds. A train requires five consecutive detections with four gaps of 0.3 to 2 seconds.

| Split | All pauses | Grid times with H | Distinct pauses with H | Dates with H | Restarts | Trains |
|---|---:|---:|---:|---:|---:|---:|
| Development | 218 | 103 | 9 | 3 | 1 | 1 |
| Later | 120 | 47 | 8 | 4 | 3 | 2 |

The gate required at least 20 exposed later pauses on three or more dates, with at least five positives and five negatives. Two of the eight first exposures also followed an own coda. Requiring ≥20 regular clicks in the preceding 120 seconds and depth ≥80% of maximum so far before taking the first eligible exposure leaves one development and two later pauses. All three had a train. This tiny subset cannot establish a response.

## Diagnostic scores

We added H to a ridge logistic model using the six parent state variables and the own flag. The coefficient learned on development dates was −0.268. Averaging log gains within each pause and then across **all** 120 later pauses gave **−0.002225 nats per pause** against a required +0.005. One of four exposed dates improved. Leaving each out in turn gave −0.003537 to −0.000184. Summed across forecast times the gain was −1.123 nats. At the first exposures alone it averaged −0.03524, or −0.00562 for the six without an own flag.

Removing training tag 061b brought the gain close to zero (−0.000017 per pause). Removing days 090 and 091 of 2015 and excluding training tags sharing a recorded wearer IDN with remaining later tags gave −0.003246. This split retains code 9999 and has only four exposed development pauses. IDN screening cannot guarantee different individuals.

This is an annotation audit. A recorded coda does not establish hearing. A detection gap may reflect coverage, and another whale can supply a recorded restart. The parent masks use information reconstructed after recording. To revisit this question we need more independent, synchronized exposures during active search, ideally with both the signal source and the restarting whale verified. The gate is a minimum for running this comparison, not a power calculation.

## Reproduction

Use Python 3.12, NumPy 2.3.5 and SciPy 1.16.3. Use the three local inputs credited in the [plan](pause-companion-plan.md), following [source terms](../SOURCES.md#s429c-click-times-of-tagged-sperm-whales). Only aggregates are included. The driver checks all data and parent code hashes. Preserve original bytes and LF for the manifest and parent code. From a checkout of this branch, set D to the local data root with S19A, S429C and S06 subfolders.

```sh
set -eu
P=$(mktemp -d)
git fetch https://github.com/DenisSergeevitch/whales2human.git refs/pull/3469/head
git archive 52df6f47769aec08959dcbf6db7aa9517e562a9b experiments/caller-pause-resume/score.py experiments/caller-pause-resume/second_review_fixes.py tools/s06.py | tar -xf - -C "$P"
git fetch https://github.com/abarsegov/whales2human.git 1490bb888879482b98cf413ba1c1c5230ef699f3
git show 1490bb888879482b98cf413ba1c1c5230ef699f3:experiments/effort-s06.json > "$P/manifest.json"
OPENBLAS_NUM_THREADS=1 python -I experiments/pause_companion.py 4 "$P" \
  "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" "$D/S429C/clall.txt" \
  "$P/manifest.json" "$D/S06" > "$P/output.txt"
diff -u experiments/pause-companion.txt "$P/output.txt"
```

Multiple S06 directories may be supplied in order. Stages 1–3 stop after reproduction, support and scoring respectively. Stage 4 adds [a separately implemented check](dp_verify.py), starting from the same clock-corrected arrays. It rebuilds the masks, forecasts, features and counts, then uses L-BFGS-B in place of Newton updates. Tolerances are 0.0002 nats in total and 0.000001 per pause. This checks the calculation, not source identities or clocks independently.
