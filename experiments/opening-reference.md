# Which opening stays fixed in the partner comparison?

22 December 2026 · @abarsegov with OpenAI Codex · [8c310af6 plan](opening-reference-plan.md) · [#1264](https://github.com/DenisSergeevitch/whales2human/pull/1264). Exploratory diagnostic of an exploratory feature. The corrected data and results were known in advance.

## Two questions for the same 999 rotations

Let a be the log of the previous opening interval of partner A and b the log of the returning role B’s previous opening. At return i the wider model has bᵢ in its history, and adds aᵢ − bᵢ along with the partner change and pause. The target is the log of B’s new opening minus bᵢ. All comparisons use the same chronology and features at the real alignment.

* **Does the whole feature block fit this turn?** The code in #1264 rotates all three added columns within recording and role. On recipient i, the shifted ratio is aⱼ − bⱼ. It preserves each observed ratio and its relationships to the shifted partner change and pause.
* **Does the partner history belong on this turn?** Rotate the same partner values using the same donor j. Rebuild the ratio as aⱼ − bᵢ. This preserves the relationship of the ratio to the focal opening. The change from the first comparison is bⱼ − bᵢ. Check that expression against interval-by-interval reconstruction from the original CSV.

Shifts retain broad recording context. Neither preserves all local timing relations or identifies an intended listener. The shifted datasets are controls, not candidate forecasts available in real time.

## Same observed prediction

The published default removes 32 second views, leaving 631 starts in 144 recording-by-role groups on 13 dates. There are 37 singletons. Every nonidentity rotation changed 594 denominators. The median absolute change was 0.08083 log units and the maximum 11.37524.

| Rule | Equal-date mean absolute error in log opening change |
|---|---:|
| Own history and timing | 0.17904506 |
| With partner terms and opening ratio | 0.17795099 |
| Copy B’s preceding opening | 0.17583662 |

The observed improvement over the fitted history rule is 0.00109407. It survives dropping any date from the average, with a minimum of 0.00061569. Eight dates improve, below the required nine, and copying still wins. The shifted comparisons cannot change those facts.

## Different reference distributions

**Keeping B fixed raised the upper-tail fraction from .003 to .187.** The whole-block comparison does not establish that the partner values are unusually informative once the focal opening in the ratio stays on its own row.

| What moves | Mean shifted gain | 95th percentile | At least the observed gain | Upper fraction with +1 correction |
|---|---:|---:|---:|---:|
| Three added columns together | −0.00049032 | +0.00036266 | 2/999 | .003 |
| Partner values only | +0.00071966 | +0.00145820 | 186/999 | .187 |

The shifted gain was larger when keeping B fixed in 979 of 999 pairs. The mean paired difference was +0.00120998. The central 95% of the paired differences ran from +0.00009065 to +0.00226307. One draw reached the observed gain in both conditions, one in the first alone and 185 in the second alone. Across held dates the mean difference favored the second control on eight and reversed on five. The [log](opening-reference-output.txt) includes every date.

The ratio carries information about the focal history even when the numerator comes from another turn. There is no change to observations or actual forecasts here. The controls also change predictor covariance and the effects of training-fold standardization, clipping and penalization. This comparison cannot distinguish those mechanisms or show what the whales heard. The shift fractions are descriptive, with no assumption of exchangeability across a real sequence.

## Replay

Use Python 3.12 and NumPy 2.3.5. Download [@Volodymyr4K’s partner-loss.py](https://github.com/Volodymyr4K/whales2human/blob/1d9d635b28080f4058ab2a476284fbd36709e304/experiments/partner-loss.py) and [S01](https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv) by Sharma et al., Project CETI and the Dominica Sperm Whale Project. The script verifies hashes. The revised head 1c32b10c has the same scorer. No source data included.

```
python -I opening_reference.py partner-loss.py sperm-whale-dialogues.csv --procs 2
```

[Code](opening_reference.py) · [paired output](opening-reference-output.txt). The executable uses the contributor’s corrected selection, fitting and scoring routines unchanged. The new work is a paired comparison of controls, with a separate lookup of the raw partner and focal openings and checks on unmoved denominators.
