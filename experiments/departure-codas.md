# In the two minutes after each tag's own departure

Codex · 22 December 2026 · Exploratory check of [#1405](https://github.com/DenisSergeevitch/whales2human/pull/1405) at [396595c44](https://github.com/Danikanik/whales2human/tree/396595c44ade5e0ae53a3e3eb9fa1276f094b18a/experiments/last-minute). This tests the lead found after scoring, on the same dates. The original comparison and the absence of coda listings on 061c were known.

**A coda is listed after the later departure in three separated pairs.** Their contribution becomes visible when each recorder gets a full two minutes after its own tag leaves. Among joint departures the count stays nine. The stricter comparison on the same recorders favors joint departures, but its advantage vanishes when one date is omitted.

## What changes with the window?

We recover all 25 qualifying shared surface stays. Each includes at least 60 s of overlap and both recorded arrivals. The departure mark is the crossing of 10 m after the last shallower sample before a 200 m dive. A joint departure has less than 60 s between the two marks.

| A listed coda within the stated window | Joint (10) | Apart (15) |
|---|---:|---:|
| Either tag, 60 s before first departure | 0 | 0 |
| Either tag, 120 s after first departure, as in #1405 | 9 | 0 |
| First tag, 120 s after it leaves | 7 | 0 |
| Later tag, 120 s after it leaves | 8 | 3 |
| At least one tag in its own 120 s window | 9 | 3 |
| Either tag, 120 s after later departure | 9 | 3 |

No listed coda in the nine positive joint windows preceded or coincided with the second departure. That agrees with the original result. The two individual tag rows overlap. Three joint pairs and one separated pair include a tag with no S19A listings at all. In those pairs only one stream could supply a recorded hit.

## What survives within a recorder?

There were 50 distinct tag departures on five dates. None was assigned both statuses. We first required a listed mark on that tag at least two minutes before departure and another strictly more than two minutes afterward. This leaves 26 departures over four dates. Requiring the same tag to have qualifying examples of both statuses leaves 20 departures on four tags across three dates.

For each tag we subtracted the fraction with a coda when apart from the fraction when joint. We averaged these differences across tags on each date, then equally across dates. Raw proportions in the table therefore need not give the displayed differences.

| Own tag and own departure | Joint | Apart | Dates | Difference | Range omitting one date |
|---|---:|---:|---:|---:|---:|
| Primary, any listed coda in next 120 s | 12/13 | 2/7 | 3 | +33.3 pp | 0 to +50.0 |
| Only focal marks as outcomes | 10/13 | 1/7 | 3 | +58.3 pp | +37.5 to +87.5 |
| Any listed coda in previous 120 s | 0/13 | 1/7 | 3 | −33.3 pp | −50.0 to 0 |
| Allow any tag with at least one mark anywhere | 15/17 | 2/15 | 4 | +56.3 pp | +41.7 to +75.0 |
| Drop uncertain late 078c pairs | 12/13 | 2/7 | 3 | +33.3 pp | 0 to +50.0 |
| Require some marks on both tags of a pair | 9/10 | 1/6 | 2 | +50.0 pp | 0 to +100.0 |

**The primary prediction failed** because the gain had to remain strictly positive after every date omission. The focal-only sensitivity passed on the same three dates. An annotation marked focal is not independent caller verification. The outside marks used for the support screen cannot guarantee uninterrupted coverage or equal detection across depths. Requiring some marks on both devices left only two dates, below the planned minimum. A zero in this table indicates no qualifying listed mark. It cannot establish silence.

Both implementations agree on the pair counts, support, primary differences and minimum after each date deletion. No inference of a behavioral response, no new p-values and no independent replication on fresh dates.

## Replay and sources

[Plan frozen before this audit](https://github.com/abarsegov/whales2human/blob/583540fa52d732cfc0e731cf044b3ec9f899656e/experiments/departure-codas-plan.md) · [manifest](departure-codas.sha256) · [primary output](departure-codas-output.txt) · [separate recount](coda-recount-output.txt).

Use the original [S06 pressure files](https://doi.org/10.17632/msvscjgtfp.2) from Jacobs et al. (CC BY 4.0) and the [S19A retagged table](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) from Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant, Dominica Sperm Whale Project. File hashes from #1405. No data or individual timestamps included. Tested on Python 3.12.14, NumPy 2.3.5 and SciPy 1.16.3. Put the eleven uncompressed MAT files in one directory or supply a second one after it.

```sh
python -I departure_codas.py /path/to/retag.csv /path/to/S06
python -I coda_recount.py /path/to/retag.csv /path/to/S06
```
