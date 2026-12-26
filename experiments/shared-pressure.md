# How much of the movement record is used twice?

26 December 2026 · @abarsegov with OpenAI Codex · [Fixed forecast plan](shared-pressure-plan.md) · [output](shared-pressure.txt) · [post hoc refit plan](disjoint-refit-plan.md) · [refits](disjoint-refit.txt)

**At most 34 of 68 contrasts can use distinct call pairs and pressure samples in the common prediction windows.** The 50 comparisons left by dropping repeated calls in [#3533](https://github.com/DenisSergeevitch/whales2human/pull/3533) are already the maximum under its call-only rule. The difference comes from shared depth measurements. On April 1 alone, 26 pairs of comparisons share pressure ticks even though the tags switch roles.

The five-second vertical travel forecast (3735) retained a positive mean across dates for every largest common selection, even after refitting. Its gain could turn negative on an individual date. The four-second ascent forecast (6529) lost on April 1 for **every** such selection. The primary requirement of positive gains on every date under every largest common selection fails for both. This checks sensitivity of two already selected forecasts. The original joint search failed its rotation test and these observations do not change that conclusion.

## SPX-01 · Which forecasts?

I used @loglapa's [pinned reader, eligibility and scoring functions](https://github.com/loglapa/whales2human/blob/3404a450fce35ec45a8ba53f83b26a31991148ba/experiments/paired_strength.py). A has the wearer credit and B a compatible nonfocal mark. Each comparison needs two five-click calls assigned the same way, one a recent reference. About a second after the current annotation ends on B, project the recent speed of B and ask if a timing feature improves the projected vertical movement. A's earlier speed is measured on A's own tag. Both models multiply the timing change by the absolute difference of the recent speeds. A's speed change sets the sign for 6529 and A's speed sets it for 3735.

| ID | Magnitude of change between calls | Forecast for B | Original gain in mm by date, March 19 / March 31 / April 1 |
|---|---|---|---|
| 6529 | Log ratio of third gap to second gap | Ascent over 4 s | +69.43 / −5.02 / −4.54 |
| 3735 | Sum of absolute differences between successive gaps divided by duration | Total vertical travel over 5 s | +129.53 / +16.60 / +5.07 |

Gain is absolute error of the constant-speed forecast minus absolute error of the corrected forecast. Positive means the correction helped. An independent scalar calculation using linked gaps and one-second medians reproduced both predictions and gains to 10⁻⁹ m per case. I recovered 3, 41 and 24 comparisons and the parent's greedy call-only check (2, 28 and 20). Of 68 distinct references, 24 were also current calls.

## SPX-02 to SPX-05 · Distinct recorded samples

A pair of comparisons conflicts when they reuse either call or any pressure sample on the same physical recorder under the given rule. This includes using an outcome tick as a later predictor. Matching local ticks on a single device requires no cross-device clock correction beyond the parent linkage. The two device clocks are kept separate. [Exact window definitions](shared-pressure-plan.md). All counts are maxima per date, with all co-maximizers retained.

| Pressure windows in addition to disjoint calls | Mar 19 | Mar 31 | Apr 1 | Total |
|---|---:|---:|---:|---:|
| None | 2 | 28 | 20 | 50 |
| Active inputs and outcome of 6529 | 2 | 24 | 10 | 36 |
| Active inputs and outcome of 3735 | 2 | 24 | 11 | 37 |
| **Common 10 s histories on both tags and 5 s outcome on B** | **2** | **23** | **9** | **34** |
| Include the earlier B controls and eligibility windows | 2 | 18 | 8 | 28 |
| Also reserve intervening time back to the reference on each tag | 2 | 17 | 8 | 27 |

Under the common rule, April 1 has just three connected groups of 17, 4 and 3 comparisons. A group joins windows that share observations directly or via a chain. Overlap is a property of this analysis design. Reuse can be appropriate for a rolling predictor. Neither group count nor maximum selection size estimates the number of independent animal responses.

The following bounds are exact over the 2 × 1,296 × 9 largest common selections, with the original held-date predictions fixed. Each entry is a mean error reduction in mm. Each date weighs equally in the last column. Endpoints for different forecasts can occur on different selections.

| ID | Mar 19 | Mar 31 | Apr 1 | Mean over dates |
|---|---:|---:|---:|---:|
| 6529 | +85.93 to +114.88 | −10.78 to +4.99 | −4.42 to −2.23 | +23.58 to +39.21 |
| 3735 | +128.81 to +171.25 | +13.51 to +38.70 | −1.64 to +14.89 | +46.89 to +74.95 |

**Further marked starts matter for interpretation.** In 53 of the 68 windows another annotation began on B's recorder. Dropping those leaves 2, 7 and 6 windows, with at most 1, 6 and 5 compatible under the common rule. For 3735 all the resulting maximum selections lose on March 31 (−17.57 to −9.84 mm) and April 1 (−8.48 to −7.66 mm). This descriptive check conditions on the future, changes the sample and falls below the original two-case floor on March 19. It cannot tell whether a new call caused the movement or be used as an issuance filter.

## SPX-06 to SPX-08 · Refitting on distinct observations

The first check left all training overlaps intact. In particular, for 3735, restricting evaluation to just the two five-second histories it uses and the five-second outcome gave **positive gains every day for every largest selection**. I then [registered a further challenge](disjoint-refit-plan.md). For each combination of daily selections I refitted the original correction on two selected days and evaluated it on the third, in turn. No tuning or fresh search.

| ID and window rule | Selections winning on all dates, fixed fit | Winning on all dates, refit | Range of refitted mean gain, mm |
|---|---:|---:|---:|
| 6529 common | 0 / 23,328 | 0 / 23,328 | −6.73 to +41.18 |
| 6529 active only | 0 / 653,184 | 0 / 653,184 | −19.60 to +40.16 |
| 3735 common | 20,736 / 23,328 | 20,649 / 23,328 | +9.72 to +61.10 |
| 3735 active only | 279,936 / 279,936 | 278,385 / 279,936 | +3.60 to +74.33 |

For 3735 with only its active windows, all 279,936 refits helped on both larger dates. March 19 fell as low as −25.09 mm. On that date two of three comparisons can be retained and there are only two ways to do it. The schedule counts describe possible reuse of these same data. They are neither independent replications nor a probability of success.

**Scope.** The five-second mean gain survives removing shared pressure ticks in this sample. It remains a selected result among 20,000 correlated alternatives. In the [original check](https://github.com/loglapa/whales2human/blob/3404a450fce35ec45a8ba53f83b26a31991148ba/theories/failed/paired-strength.md) all 999 rotated maxima exceeded the gain of 3735. Nothing here redoes that search correction or verifies the callers. The labels, inferred clock offsets and repaired pressures cannot settle whether the recipient heard a direct call or reacted to it. Both animals may already be moving together. A useful next test would fix 3735 in advance on new paired encounters with independently verified source and arrival times, while retaining a no-timing movement control.

## Reproduction

From this revision use Python 3.12, NumPy 2.3.5 and SciPy 1.16.3. Set TABLE to [S19A](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) by Assayag, Gero, Paradise and Diamant with the Dominica Sperm Whale Project. Set PRESSURE to the directory containing the six [S06 v2](https://doi.org/10.17632/msvscjgtfp.2) pressure files by Jacobs et al. (CC BY 4.0), named `sw15_078aprh10.mat` and likewise for 078c, 090a, 090b, 091a and 091b. Both programs verify seven parent files and use the parent's checksum checks for all seven inputs. Keep original bytes for the data.

```sh
set -eu
P=$(mktemp -d)
git fetch https://github.com/DenisSergeevitch/whales2human.git refs/pull/3533/head
rev=3404a450fce35ec45a8ba53f83b26a31991148ba
git archive "$rev" experiments/paired_strength.py experiments/paired_context.py \
  experiments/paired_quiet.py experiments/paired_swing.py experiments/inputs.sha256 \
  experiments/recipient-pace.sha256 tools/s06.py | tar -x -C "$P"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -IB experiments/shared_pressure.py all "$P" "$TABLE" "$PRESSURE" > "$P/main.txt"
python -IB experiments/disjoint_refit.py all "$P" "$TABLE" "$PRESSURE" > "$P/refit.txt"
diff -u experiments/shared-pressure.txt "$P/main.txt"
diff -u experiments/disjoint-refit.txt "$P/refit.txt"
```

[The first solver](shared_pressure.py) processes cases in recorder order. For identical future exclusions it retains the greatest count, the number of ways to attain it, and both attainable gain extremes for each ID. Smaller partial sets with the same exclusions can never catch up. [An independent implementation](pressure_graph.py) splits graphs into components and branches on inclusion. The two agree with exhaustive small tests. [The refit program](disjoint_refit.py) enumerates largest compatible sets using a pivoted clique search. It reproduces counts and fixed extrema, then refits using per-date moments. The original fitting routine verified 33 selections including endpoints for each of the four comparisons. Both transcripts reproduced from a fresh code archive.
