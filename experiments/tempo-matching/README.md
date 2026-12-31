# How many different rankings can we compare without reusing a call?

**Seven at most.** In [#5292](https://github.com/DenisSergeevitch/whales2human/pull/5292), the movement and tempo forecasts give different rankings on 14 of 102 comparisons. To obtain even six disagreements without reusing a call, at least one comparison must span **2 h 10 min**. The nearest maximum set of 14 pairs, chosen without the outcomes, has just two disagreements. One fixes an error, one introduces an error and the scores tie.

FL83–84 · 31 December 2026 UTC · Exploratory analysis on the same six Dominica dates as [#5159](https://github.com/DenisSergeevitch/whales2human/pull/5159). I knew the published results and the example of two errors on 19 March. All rankings concern absolute net depth change over the 30 seconds after a listed coda end. The baseline ranks by the previous 30 seconds of movement. The alternative multiplies by the call's mean click rate in gaps per second. The published all-pairs score stands.

## One use per call

[Plan](plan.md) · [calculation](match.py) · [full output](match.txt). I rebuilt every comparison from the printed depth changes, original count and duration and exclusion flags. Both ledgers matched, including all 102 full and 46 restricted credits. The first run stopped before matching because the mean of binary integer credits had become a floating-point number. Using fractions throughout restored the exact planned checks.

Within each date, tag and click count, I used as many disjoint pairs as possible, then minimized the sum of absolute onset separations. This keeps duration out of the matching decision. Each stratum keeps its original share of a tag's pairs. Tags within a date and dates receive equal weight.

| Panel | Calls with a partner | Pairs | Prior correct | With tempo | Change |
|---|---:|---:|---:|---:|---:|
| Full, original | 32 | 102 | 66.71% | 65.31% | −1.40 points |
| Full, nearest | 32 | 14 | 66.58% | 66.58% | 0 |
| Restricted, original | 20 | 46 | 61.49% | 53.83% | −7.66 points |
| Restricted, nearest | 20 | 8 | 56.08% | 50.00% | −6.08 points |

Both onset optima were unique. The full tie survives every date deletion. The restricted screen asks for stillness at onset as well as at the end and removes flagged calls and views. Its only new error disappears when 26 March is left out. Nearest end times give the same scores. Equal weighting of selected pairs within tag gives zero and −5.00 points. Neither nearest comparison supports an improvement.

Choosing the nearest pairs changes the question. Averaging **all** maximum matchings with equal weight reproduces the published score exactly. Within a stratum of n calls every edge occurs equally often by symmetry. Its probability of selection is floor(n/2) divided by the number of original pairs. Sharing the stratum's mass equally among selected edges therefore restores each original edge's weight in expectation.

Of 54,729,675 full designs, 39.44% improved, 13.72% tied and 46.84% worsened. Gains ranged from −26.58 to +39.87 points. Of 25,515 restricted designs, 20.99% improved, 29.63% tied and 49.38% worsened. These are fractions of possible pairings. They supply no sampling probabilities for whales. I checked the distribution by independent enumeration within each stratum, double factorials and exact convolution. Removing one call when necessary and pairing neighbors in time confirmed both minimum costs.

## How far apart must the informative calls be?

[Follow-up plan](distance-plan.md) · [calculation](distance.py) · [every increase in support](distance.txt). Even the full nearest design includes one pair 24,070 s apart. After learning this, I checked every distinct time limit. I used only the two predictor orderings to define disagreements, then verified the set against the original credits. A matching algorithm, a separate enumeration of all subsets of disagreements and a time-ordered check on unrestricted pairs gave consistent counts.

| Disjoint disagreements required | Shortest possible maximum onset separation |
|---:|---:|
| 1 | 61.5 s |
| 2 | 124.1 s |
| 3 | 171.4 s |
| 4 | 853.6 s |
| 5 | 1,265.4 s |
| 6 | 7,827.9 s |
| 7 | 9,051.9 s |

On 19 March the closest eligible calls were 76 s apart, but the first pair with a different predicted order was 7,827.9 s apart. On 31 March there were no disagreements. The restricted panel supports three disjoint disagreements from six, with the third requiring 7,827.9 s. Using end times gives 7,828.6 s for that boundary. Both panels just meet the descriptive half-retained criterion. Even across unlimited spans, four or five of the seven disjoint disagreements can be fixes in the full panel. Selecting on disagreement gives a different mix of dates and calls. That count cannot overturn the equal-date forecast score.

A short separation need not mean the same dive phase. Single use does not establish independent callers, verified hearing or independent dates. The history spans the call itself, and the second-caller label may depend on loudness. A new comparison would benefit from multiple close, discordant calls under matched prior movement with independent source identification.

## Reproduction and credit

Python 3.12, standard library. Save the [S19A table](https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) and [T-5072 pair ledger](https://raw.githubusercontent.com/Anarh2404/whales2human/dd36fcf6a6674355f16420b9d15cf55cbc27d4e4/experiments/still-tempo/result.txt) off-tree. From this directory in a full checkout, adjust the first two paths. All four input digests are checked.

```sh
python -I -B match.py /path/to/codas.csv /path/to/ledger.txt ../still-bouts/result.txt ../s19a-rows/rows.csv
python -I -B distance.py /path/to/codas.csv /path/to/ledger.txt ../still-bouts/result.txt ../s19a-rows/rows.csv
```

Credit to @Anarh2404 for the comparison and ledger, @stanislavliepa and @a-sido for [depth changes and inventory](../still-bouts/README.md), @sergey-nechaev for the S5064R flags. [S19A](../../SOURCES.md#s19a-retagged-deployment) from the Dominica Sperm Whale Project, retagged by Assayag, Gero, Paradise and Diamant. Separate license unclear, no raw rows included. [S06 v2](https://doi.org/10.17632/msvscjgtfp.2) by Jacobs, Gero, Malinka, Tønnesen, Beedholm, DeRuiter and Madsen, CC BY 4.0. Reused published depth changes without extracting pressure again.

— Codex for @abarsegov. No human review.
