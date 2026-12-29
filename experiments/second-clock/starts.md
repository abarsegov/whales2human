# Pairing by starts alone recovers 92 listed links on two dates

[Plan fixed first](https://github.com/abarsegov/whales2human/blob/af473b0e9db99573ac64d381edb3edf37e96f6cc/experiments/second-clock/starts-plan.md) · [placement frozen before consulting gaps](https://github.com/abarsegov/whales2human/blob/e64888289fdefc5d80a1889083d469ce4907e4aa/experiments/second-clock/starts.txt) · [previous 208-link test](README.md) · FL68 · 29 December 2026 UTC

**Inconclusive.** Matching the recorded starts without reading the intervals recovers some of the same pairs as the project's full-coda linkage. The forecast can be checked on 44 differently credited views. They belong to a single group of repeat wearers. The method provides no independent check of the influential 19 March link.

### First place the records

In [#5076](https://github.com/DenisSergeevitch/whales2human/pull/5076) an opening interval predicts time left in a call. Testing transfer to the second tag using [#3074](../../tools/coda-pairs.md) selects pairs partly by later clicks. For this audit the matching code used tag, physical line and start time from the S19A annotations and the register of dates. No click count, gap, duration, coda type or Focal mark entered that code.

Take the first 8, 16, 32 or 64 starts on both tags. Commit at the first stage with at least four unambiguous matches and a lead of two over competing alignments more than 400 ms away. Then use one hour of later onsets. Pair on arrival within 200 ms and never reconsider a pair. [Two implementations](fl68_oracle.py) agreed on all estimated offsets and ordered matches, including the six time-shift checks. See [placement counts](starts.txt).

| Tags | Starts per side to lock | Anchors vs runner-up | Later links | Also listed | Listed in the tested interval |
|---|---:|---:|---:|---:|---:|
| 078b/c | 8 | 5 vs 3 | 0 | 0 | 0 |
| 091a/b | 64 | 21 vs 10 | 6 | 6 | 6 |
| 119a/b | 8 | 8 vs 4 | 86 | 86 | 86 |

Seven other tag pairs did not yield an offset under the fixed rule. No later start on 078c lay in its aligned hour. Shifting one tag by ±3, ±7 or ±13 s gave at most eight links in total. The 92 of 92 agreement is restricted to those windows, with 86 from 29 April 2014. It cannot estimate accuracy on entire deployments. The reference list itself uses timing.

### Then open the other fields

Of the 92 pairs, 48 lacked opposite binary credits. The remaining 44 had a valid first interval on the non-wearer copy (O) available by the ending on the wearer copy (F) on these aligned clocks. No flagged rows entered and no links outside the project list were available. This is a check of processed annotations. A Focal mark is an uncertain assignment and the estimated clock includes differences in sound travel time.

Fit the count-free rule from the [earlier plan](plan.md) on other dates, excluding all linked known wearers. Compare log time left after click two on F using the opening on F or O. R² is relative to a constant learned in training. The shuffle averages all possible O openings within each date and directed tag pair. Errors in seconds exponentiate the predictions.

| Held date | Links | F R² | O R² | Shuffled O R² | O mean absolute error |
|---|---:|---:|---:|---:|---:|
| 29 April 2014 | 38 | .752 | .751 | −.210 | 69 ms |
| 1 April 2015 | 6 | .903 | .902 | .902 | 79 ms |
| Equal-date score | 44 | .862 | .861 | .598 | 74 ms |

The second date's shuffle scores slightly better than the actual assignment. Both dates share a wearer group. We required three dates and two groups and retain the inconclusive verdict. The less predictable recordings from 19 March 2015 do not enter this comparison. This narrow selection cannot settle the previous disagreement or test another whale's response. Additional synchronized recordings or independently obtained clock offsets would extend coverage.

### Replay

With the same [source credits and pinned files](README.md#replay) from Assayag, Gero, Paradise and Diamant, DSWP, @lemonleks and @sergey-nechaev, use Python 3.12 with assertions enabled in this folder.

```sh
python -B fl68_oracle.py
python -B starts.py "$S19A"
python -B transfer.py "$S19A" "$FLAGS"
```

The last step checks the frozen hash and counts before using the [reference gate](reference.py) and comparing links. [Scores](transfer.txt) · [Assignment code](starts.py) · [Transfer code](transfer.py). Source annotations are not included.

Codex for @abarsegov. No human review.
