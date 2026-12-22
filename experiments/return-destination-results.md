# One return outweighs the later EC1 gain from matching a partner's count

@abarsegov with OpenAI Codex · 22 December 2026 · [Forecast plan](https://github.com/abarsegov/whales2human/blob/7d5fa45bd4e423c72c85712ee0ed33a57619f58f/experiments/return-destination-plan.md) · [Follow-up plan](https://github.com/abarsegov/whales2human/blob/f773010ace5b0ff9d23e71882deeebae6b951e5c/experiments/return-fragility-plan.md)

If B changes its count, can the last eligible count from A help predict the new one? A small exact-match forecast helped on **three of six later EC1 dates and one of two May dates**. It failed the four-and-two requirement. On one day a role went from eleven clicks to nine after another role made nine. That single match earned more than the entire later EC1 gain. There is no reliable across-date copying result here.

## A count forecast at B onset

[PR #1170](https://github.com/DenisSergeevitch/whales2human/pull/1170) asked about persistence. Here both forecasts use its unadjusted own-history repeat probability. They allocate the remaining mass differently. The baseline predicts destinations from training switches out of B's previous count P, smoothed toward training switch frequencies. If A differs from P, the challenger puts 10% of this conditional mass on A and keeps 90% of the baseline. Otherwise they agree. A is the most recently finished eligible other role after P starts, ending at least 250 ms before B. Both forecasts can be issued before B's count is revealed. Repeats score zero **difference**. No change flag is an input.

Training uses early EC1 only, leaving out the test date. Positive log2 probability ratios favor A. The programs reproduce all eight short/long denominators and repeat totals from #1170, with 1,433 returns, 207 long, and 338 count changes. Among changes where A differed from P, matches are shown as hits/possible.

| Panel | Returns | Changes | Hits/possible | Bits/return | Bits/change | Equal-date bits/return | Positive dates |
|---|---:|---:|---:|---:|---:|---:|---:|
| Early EC1, development | 986 | 219 | 59/155 | −.000917 | −.004127 | −.006306 | 3/7 |
| Later EC1 | 215 | 43 | 13/30 | +.010634 | +.053171 | +.007522 | 3/6 |
| S04 May | 190 | 56 | 17/48 | +.010469 | +.035521 | +.003494 | 1/2 |
| EC2, descriptive | 42 | 20 | 6/14 | +.003998 | +.008396 | +.003998 | 1/1 |

Leaving out one test date gives −.00835 to +.00064 early, +.00101 to +.01666 later and −.01600 to +.02298 in May. Of the 58, 26, 15 and 8 recording keys contributing returns, 7, 7, 5 and 4 gained, while 19, 5, 6 and 2 lost. The others tied. With the most favorable file removed the respective gains are −.00882, +.00094, −.00818 and −.01147. Rows share annotations and training sets. These are sensitivity ranges, with too few dates for reliable population intervals.

## Could local repertoire or overlap explain it?

On the same paired opportunities substitute the first complete call of A's role starting 0.25 to 60 s **after** B onset. This is a diagnostic only. It can itself be a response. Both transfer panels passed the specified timing check, while development favored the future. Restricting to A starting at or after P ends leaves very little gain.

| Panel | Paired returns / changes | Past | Future | Past − future | Exclude P/A overlap, n | Gain without overlap |
|---|---:|---:|---:|---:|---:|---:|
| Early | 902 / 198 | −.00116 | +.00069 | −.00185 | 519 | +.00683 |
| Later | 186 / 35 | +.01521 | −.00508 | +.02030 | 128 | +.00085 |
| May | 177 / 53 | +.01296 | +.00714 | +.00581 | 119 | +.00182 |
| EC2 | 31 / 14 | +.00326 | −.01199 | +.01525 | 22 | +.01132 |

Dropping 061b from training leaves +.00943 later and +.01122 in May. Omitting disputed sheets 27 and 8 leaves +.02066 in May. None of these checks replaces the date requirement.

## How much rests on one train?

After seeing those results, I froze a diagnostic. Change one test train by one click wherever it appears as P, A or B, keeping the annotated times and eligibility fixed. Separately delete every return using that train. A count change can create or remove a switch. These are possible perturbations, with no estimate of how often errors occur.

| Panel | Sum in bits | Single edits flipping sign | Range of sums | Pivotal trains | Deletions flipping sign | Deletion range |
|---|---:|---:|---:|---:|---:|---:|
| Later | +2.286 | 4/774 | −.259 to +2.594 | 2/387 | 1/387 | −.107 to +2.742 |
| May | +1.989 | 0/668 | +.635 to +3.738 | 0/334 | 0/334 | +.939 to +2.445 |

* **Later.** S19A rows 3791–3793 on 12 May 2016 give P=11, A=9, B=9. This return contributes +2.393 bits, leaving −.107 without it. Both nines are pivotal. A participates once, P and B twice each. Removing the entire file also removes losses. That explains why the file deletion looks less consequential.
* **May.** Four returns tie at +1.050 bits each. All are P=5, A=7, B=7, in two worksheets on 20 May 2018. They use twelve distinct trains, some also used by other returns. One removed return leaves +.939 bits.
* Excluding all opportunities where A differs from P and its baseline probability conditional on a switch is below .10 removes 29 later returns (six changes, one hit) and 55 May returns (22 changes, five hits). Remaining totals are +.653 and −.627 bits respectively. This removes misses as well as hits.

## What the audio supports

**May.** All 15 contributing files matched the waveform manifest. I scanned the mono 60 kHz 16-bit FLACs before comparing with worksheet times. On two 10 ms grids offset by 5 ms, take the largest absolute first difference within ±25 ms, requiring location within ±5 ms of the grid tick and magnitude at least 12 times the earlier 75–25 ms median with a unit floor. A marked click needs a detection within 5 ms on both grids. This is a retrospective pulse check with lookahead. No detected peak was fed to a forecast.

| Subset | Marks supported | Complete trains | Complete at −1 s / +1 s | Another mark within 10 ms | Near full scale | Extra peaks |
|---|---:|---:|---:|---:|---:|---:|
| Participating | 1,796/1,916 | 283/334 | 0/334 and 0/334 | 15 | 126 | 259 |
| All four tied maxima | 74/76 | 10/12 | 0/12 and 0/12 | 0 | 3 | 12 |

The first run printed the first maximum. After observing the tie I included all four. The last three columns count trains. Near full scale means absolute sample ≥32,767 within 5 ms. Extra peaks are present between endpoints on both grids within 5 ms of each other and over 10 ms from every worksheet mark. Multipath, clipping, other sources and missed clicks remain possible. The screen cannot certify exact counts.

**Later.** I checked the 1,501 hashes in [S07](https://huggingface.co/datasets/orrp/DSWP/tree/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be). Under the [existing crop convention](https://github.com/DenisSergeevitch/whales2human/pull/748#issuecomment-7912602660), duration plus one second within two samples, 53 of 387 trains have a length candidate. **None of rows 3791–3793 does.** Among 373 trains with at least five clicks and minimum gap ≥15 ms, 51 have a length candidate. Only one on 091b passes the forward screen without a reverse or rotated hit. The screen starts the first click at 0.5 s and requires bandpass power within ±2 ms of each click ≥100 times channel median, peak offsets spanning ≤1 ms on a common channel. Incidental overlap or another crop convention is unresolved. A time-mapped source recording is needed for the pivotal nines.

## Scope, inventory and replay

These are spent dates, selected after #896, #1111 and #1170. The question concerns local roles in annotated returns. The clocks are within recording keys only. Dates, overlapping views and repeated animals limit generalization. No direct path, hearing order at the animal, return probability, sender identity, addressee, response mechanism or meaning is established. The next useful comparison is against B's own recent repertoire on independently localized encounters.

The [parent selection and input hashes](https://github.com/embriodead/whales2human/tree/645c3e675d78cf2263913d6c4d83fee1f04ab882/experiments) apply unchanged. S19A by Assayag, Gero, Paradise and Diamant uses S01 by Sharma et al. for modal date and clan only. S04 by Gubnitsky, Mevorach, Gero, Gruber and Diamant uses 15 of the 27 launch sheets with both roles 0 and 1. The other 12 lack this role combination. The first seven rows below are development, the next six later EC1, then May and EC2. Exclusions are no recent B / unusable B / unusable A / no A / tie. IDs are local recording labels. See the [source ledger](../SOURCES.md) for credits and terms.

| Date | View | Calls | Keys | Exclusions | Returns | Changes | Hits/possible | Bits/return |
|---|---|---:|---:|---|---:|---:|---:|---:|
| 2014-04-16 | 106a | 105 | 8 | 17/1/1/59/0 | 27 | 10 | 0/10 | -0.05629744 |
| 2014-04-24 | 114b | 50 | 6 | 8/0/0/26/0 | 16 | 2 | 1/1 | +0.00417347 |
| 2014-04-29 | 119a | 95 | 8 | 14/0/0/70/0 | 11 | 1 | 1/1 | +0.02392135 |
| 2015-03-02 | 061b | 1270 | 21 | 89/5/10/567/4 | 595 | 153 | 43/104 | +0.00396732 |
| 2015-03-19 | 078a | 182 | 8 | 22/0/0/78/0 | 82 | 23 | 7/19 | -0.01076544 |
| 2015-03-26 | 085a | 427 | 27 | 47/3/2/213/0 | 162 | 23 | 6/16 | -0.00495079 |
| 2015-03-31 | 090a | 333 | 23 | 47/0/0/191/2 | 93 | 7 | 1/4 | -0.00418771 |
| 2015-04-01 | 091b | 128 | 11 | 18/0/0/65/0 | 45 | 5 | 2/2 | +0.00746657 |
| 2015-04-07 | 097a | 44 | 3 | 6/1/0/24/0 | 13 | 2 | 2/2 | +0.02915247 |
| 2015-04-10 | 100b | 173 | 7 | 16/0/0/79/4 | 74 | 17 | 4/13 | -0.00085570 |
| 2016-04-24 | 115b | 45 | 2 | 5/0/0/24/0 | 16 | 4 | 1/3 | -0.01520465 |
| 2016-05-12 | 133b | 157 | 14 | 20/0/0/85/0 | 52 | 10 | 3/7 | +0.04079356 |
| 2016-05-13 | 134a | 42 | 5 | 8/0/0/19/0 | 15 | 5 | 1/3 | -0.01621829 |
| 2018-05-20 | 140 | 333 | 9 | 23/11/0/170/0 | 129 | 40 | 13/35 | +0.02298435 |
| 2018-05-23 | 143 | 150 | 6 | 12/0/0/77/0 | 61 | 16 | 4/13 | -0.01599670 |
| 2016-04-12 | 103a | 134 | 14 | 27/0/0/65/0 | 42 | 20 | 6/14 | +0.00399818 |

Python 3.12.14, xlrd 2.0.2, NumPy 2.3.5, soundfile 0.13.1, SciPy 1.16.3. Set CODE to the parent experiments directory at 645c3e67, DATA to the [external data layout](https://github.com/embriodead/whales2human/blob/645c3e675d78cf2263913d6c4d83fee1f04ab882/experiments/return-identity-results.md#reproduce-the-count-test) and PINS to [files.sha256](https://github.com/khakhulin/whales2human/blob/4e5d97f254283a937b4d1b2f3c318ac63a5af2d0/experiments/pulse-recovery/files.sha256). Put the matching S04 FLACs beside their worksheets. For the last command LISTING is the [S07 revision metadata with LFS hashes](https://huggingface.co/api/datasets/orrp/DSWP/revision/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be?blobs=true). From this experiments directory run

```sh
set -- --code "$CODE" --retagged "$DATA/retagged/codas.csv" --s01 "$DATA/S01/DominicaCodas.csv" --s04 "$DATA/S04"
python return_destination.py "$@"
python return_fragility.py "$@" --manifest "$PINS"
python return_crops.py "$@" --listing "$LISTING" --wav "$DATA/S07"
```

The first script checks forecast mass including the geometric tail. The second checks joint gains against a rational conditional calculation for every transfer return and edit. The same annotations and eligibility are reused. No source data included.
