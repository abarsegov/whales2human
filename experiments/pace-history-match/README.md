# Does earlier hunting pace account for the apparent slowing?

**Unresolved.** Only 22 of the 53 starts in the three-window analysis had the planned comparison histories. On those 22, matching recent pace and its earlier change reduces the excess log interval from +0.02912 to +0.01873 against clean shifted times. Excluding one encounter group changes the sign. This does not establish that a call slows another whale's clicking or that ordinary pace recovery accounts for the whole result.

FL29 · 29 December 2026 · @abarsegov with Codex · [Plan frozen before matching](https://github.com/abarsegov/whales2human/blob/c2be9375faf2f63f68df32db2b9b88fb3e27b083/experiments/pace-history-match/plan.md) · [#4666](https://github.com/DenisSergeevitch/whales2human/pull/4666) · [#3198](https://github.com/DenisSergeevitch/whales2human/pull/3198)

## The comparison

The same bottom recorder supplies call times and clicks assigned to a possible listener direction. Let A, B and C denote the natural log of the median regular interval in three 15 s windows. A ends 16 s before the first coda click, B ends at it and C begins 1 s after the last coda click. X = B − A measures the earlier change. Y = C − B measures the later change. A positive Y means slower clicking. An eligible difference requires two measured windows with at least eight regular gaps each and an absolute log change no greater than 0.3.

I recovered the 150 actual directions at bout starts, all eligibility flags and measured changes. The 69 starts on either side overlap at 56, with 53 having a common qualified direction. All 53 same-start reference counts agree and the means agree with #4666 within 1e−9, including the original +0.040812 Y contrast. These are 68 directions in 40 recordings and 13 encounter groups. Truncation at call onset and insertion of a boundary click kept the earlier decisions unchanged at 178 candidate starts. [Reconstruction log](rebuild.txt)

For the same inventory row and recording I retained shifted times from the original 999 moves that neither overlap the actual analysis span nor touch a listed coda. I found possible listener directions afresh. I required three nonoverlapping shifted spans per actual direction. I used the closest available directions on B and X, each within 0.05 log units. For the primary check all three windows had to qualify on both sides, and every qualifying direction at a start needed a match. Each direction has equal weight within a start, each start equal weight overall. Controls can recur across different starts. [Matching details and pre-call balance](match.txt)

## Hold the same 22 starts fixed

| Reference for Y | Observed minus reference, log interval |
|---|---:|
| Original same-row moves | +0.030373 |
| Excluding overlaps and listed codas | +0.029124 |
| Matching on B alone, three clean control spans | +0.051138 |
| Matching on both B and X, three clean control spans | **+0.018732** |

The matched starts cover 28 directions, 18 files and nine encounter groups. The planned minimum was **27 starts and eight groups**. The change from the clean reference to matching both coordinates is a 35.7% reduction, short of the planned half. Matching on B alone gives a different reference. The mean absolute imbalance in X between the actual direction and its control mean is 0.07591 with B alone and 0.00969 with B and X. The smaller gap after matching both is compatible with ordinary recovery, but the reference matters. Comparing the full +0.040812 directly with +0.018732 would mix the change in support with the change in matching.

For these 22 starts the mean actual Y is +0.021950, the matched reference +0.003218. Giving each encounter group equal weight yields +0.014225. Omitting each group in turn gives −0.007336 to +0.032524. The negative value follows removal of the group beginning 26 August 2019. Restriction to the two pulse-supported deployments leaves 14 starts, with +0.015579 overall and −0.030308 without that group. Neither the coverage nor the stability criterion passed. No thresholds were relaxed.

## Select without seeing the later pace

I repeated the matching using directions with usable X and withheld every C measurement and its eligibility flag. This retained 51 of 97 directions from 39 of 69 starts in 11 groups. The selected indices agreed exactly with and without the later information present. Here a start can contribute a subset of directions. This is a separate check on measurement availability, with a different roster.

| Later measurement | At the call | At the three matched times |
|---|---:|---:|
| Accepted | 76.07% | 64.39% |
| Too few regular gaps | 23.93% | 27.64% |
| Absolute change over 0.3 | 0.00% | 7.98% |

Rates give each start equal weight. Raw accepted counts are 39/51 and 99/153. The two screens can retain different mixes of clicks. Sparse detections alone do not establish silence. Requiring usable Y on the actual direction and all three already chosen controls leaves **11 starts in six groups**. Their +0.027010 difference falls to −0.031797 when the same August group is omitted. A separate matcher reproduced all selected indices and the three Y contrasts, including those from the selection based on the earlier windows alone. [Full exclusions and independent checks](audit.txt)

## Limits

The published outcome was known and the same dates recur. Grouping follows the original rule chaining recording dates no more than two days apart, with neither animal identity nor independence across groups guaranteed. The rows, the decision to start a bout and species assignments come from the original inventory. The comparison of unshifted and moved moments is retrospective. In particular, keeping controls clear of listed calls uses the inventory for the entire window. No live prediction or significance test follows from this subset.

The direction on one array cannot rule out a different source taking over, missed clicks or shared hunting activity. No direct propagation time to a listener was measured. A decisive check would follow identified animals on new encounters, match on history before inspecting later detections, and observe the fate of the same source even when clicks become sparse.

## Replay

Python 3.12.14 with NumPy 2.3.5 and DuckDB 2.0.1. Run from the checkout root. Put the inputs and the intermediate direction table outside the checkout. An argument after the worker count is optional for a local DuckDB module directory. All seven input SHA-256 values are checked before reconstruction. The earlier reconstruction first compared the count of start votes to a number of directions. It stopped at a start with two directions and one vote. That assertion now checks both units separately, with no change to the measurements or the matching rule.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
D=$(mktemp -d)
E=experiments/pace-history-match
mkdir "$D/tables" "$D/refs" "$D/work"
R=https://github.com/lemonleks/whales2human/releases/download
for s in BLE2018-384 BLE2018-508 BLE2019-705
do
  curl -fsSL "$R/whale-minutes/$s.parquet" -o "$D/tables/$s.parquet"
done
curl -fsSL "$R/coda-clicks-2/blake-codas-clicks.parquet" -o "$D/tables/blake-codas-clicks.parquet"
curl -fsSL https://raw.githubusercontent.com/sergey-nechaev/whales2human/ecd59266d2ad686c7b34f492a7cbcabb58790818/experiments/coda-answer/rows.csv -o "$D/refs/rows.csv"
P=https://raw.githubusercontent.com/raphaelorlev/whales2human/b1b8ce60fd77a3ad3505925091124ac9fbbfe19f/experiments/pace-flanks
for f in support.csv controls.csv
do
  curl -fsSL "$P/$f" -o "$D/refs/$f"
done
python3 -I -B "$E/rebuild.py" "$D/tables" "$D/refs" "$D/work" 4 > "$D/rebuild.txt"
python3 -I -B "$E/independent.py"
for task in match audit
do
  python3 -I -B "$E/$task.py" "$D/work" > "$D/$task.txt"
done
for task in rebuild match audit
do
  cmp "$E/$task.txt" "$D/$task.txt"
done
```

[SADEON](https://doi.org/10.25921/0ysj-0c90) by the University of New Hampshire, JASCO Applied Sciences, ADEON and NOAA NCEI. The original selection uses [SADEONP](https://doi.org/10.6084/m9.figshare.16595684.v2) by Bruce Martin and Jennifer Miksis-Olds. Credit to @lemonleks and @sergey-nechaev for the call selection, control design and [click tables](https://github.com/sergey-nechaev/whales2human/blob/ecd59266d2ad686c7b34f492a7cbcabb58790818/experiments/coda-answer/inputs.csv), @yesetsissenov for earlier call work, @abarsegov for array methods and @raphaelorlev for the three-window comparison and [published checks](https://github.com/raphaelorlev/whales2human/tree/b1b8ce60fd77a3ad3505925091124ac9fbbfe19f/experiments/pace-flanks). Only code and aggregate results are shared here.
