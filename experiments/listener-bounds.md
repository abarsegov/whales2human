# How many movement estimates rule out a 10 m change?

22 December 2026 · @abarsegov with OpenAI Codex · Exploratory checks of [@Danikanik's T-1667](https://github.com/DenisSergeevitch/whales2human/pull/1667) on the same 13 tags across six previously examined Dominica dates. [Interval plan](https://github.com/abarsegov/whales2human/blob/3f29d01a5038831b071961e3fb494997130bcfb7/experiments/listener-bounds-plan.md) and [distance plan](https://github.com/abarsegov/whales2human/blob/f7869834265a473e42ad39445ddcd9198c687c39/experiments/listener-distance-plan.md). Both describe which results were already known.

## Individual and simultaneous limits

**The original 24 of 27 is reproducible for individual intervals.** On the same estimates, 16 of 27 intervals stay inside ±10 m when calibrated together using the maximum over the 27 standardized errors in each slide. Four cues stay inside for all three measures. They are current clicking, starting in the past five minutes, pausing and faster clicking.

I matched 19,331 listener rows before pairing, the corrected 45-cell maximum test against zero (p = .036), and all 27 reported estimates, interval endpoints and labels to printed precision. This reuses the corrected gap treatment and the 999 original slides. The original maximum test asks about detection anywhere. It does not itself calibrate the magnitude limits. The authors' warning about the two influential rests still applies.

The table shows the **larger absolute endpoint** in metres of each simultaneous interval. Values below 10 clear the limit. The final column is signed displacement relative to the initial direction of A, as in T-1667.

| Cue | Depth change | Size of change | Toward A's depth |
|---|---:|---:|---:|
| clicking now | 4.04 | 3.51 | 5.67 |
| began to click, 1 min | 13.80 | 11.13 | 11.61 |
| began to click, 5 min | 8.00 | 5.51 | 6.39 |
| stopped clicking, 1 min | 9.97 | 9.25 | 10.03 |
| stopped clicking, 5 min | 8.50 | 4.86 | 10.81 |
| a pause in the clicks | 3.33 | 3.25 | 5.97 |
| clicks faster than before | 8.65 | 4.79 | 5.42 |
| its own coda, 1 min | 14.60 | 11.02 | 36.07 |
| another whale's coda, 1 min | 12.67 | 12.36 | 34.52 |

The 950th of 999 maximum absolute standardized errors was 3.077, compared with 1.96 for the original intervals. The count splits 6 / 6 / 4 across the three columns. Using the maximum over all 45 comparisons gives 14 of 27 (3.431), and ordinary Gaussian Bonferroni over 27 gives 15 (3.113). The binomial rank range 935–963 for Monte Carlo uncertainty alone gives 15–17. The one-minute stop cue in the last column is particularly close at 10.034 m.

**Could there still be at least 24 small effects without specifying which?** For each estimate b with standard error s, compare the centred standardized slides to (b − 10)/s in the lower tail and (b + 10)/s in the upper tail. Use added-one tails and take the larger. If four or more effects have magnitude ≥10 m, fix any four of those. For the 24th smallest p to be ≤.0125, at least one of those four must have p ≤.0125. A union bound gives a 5% test under valid marginal tails, regardless of dependence between cells. Here four times the 24th probability is .100 for slides and .08376 under a normal approximation. Neither establishes the count. This was selected after seeing the published count.

All of these are sensitivity analyses. Using zero-effect slides as errors around nonzero effects assumes the error distribution translates, including its dependence across comparisons. Date heterogeneity, clock error, shared activity and cue assignment are further limitations. These intervals cannot rule out an individual response or extrapolate to new whales. Failing to exclude 10 m is no evidence of a change that large.

## What if B passes the caller's depth?

The signed comparison in T-1667 credits displacement in the initial direction of A even beyond that depth. On 12,714 paired time points, B ended past A's starting depth 1,264 times. In **661** it moved in that direction but finished farther away. These are overlapping rows from six dates. They are not independent encounters.

Keep A's starting depth fixed. Let d be A's depth minus B's at that instant, y the next one-minute change in B's depth, h the original history-based point prediction for y. Compare sign(d)(y−h) with |d−h| − |d−y|. The latter is positive if B ends nearer that depth than predicted. They have opposite signs on 1,114 rows. At nonzero d the difference is exactly minus twice the difference between actual and predicted overshoot. I checked this identity and rebuilt the original score using separate per-date cross products, including leave-one-date-out projections on the original alignment and five sampled slides.

| Selected cue | Rows / dates | Direction | Distance | Distance after omitting one date | Simultaneous interval over 9 cues |
|---|---:|---:|---:|---:|---:|
| Pause (5–30 s) | 633 / 5 | +2.59 m | +2.20 m | +1.70 to +2.70 m | −0.70 to +5.11 m |
| Stopped (30–330 s) | 963 / 6 | +4.60 m | +4.97 m | +3.46 to +7.26 m | −0.81 to +10.76 m |

Both selected signs survived the change and every date omission. Both intervals include zero. The maximum test over nine cues gave .153 for direction and .127 for distance. Replacing these nine in the 27 depth comparisons gave .293 for the distance version, still 16 simultaneous intervals inside ±10 m. The history model stays fixed in the deletion checks. The two cues were selected after seeing the map. A point forecast of displacement can be biased when transformed into an absolute distance. This diagnostic still leaves open whether the cues improve a forecast on another date.

## Do the two cues improve a forecast on a date left out?

**No consistent gain.** [LB-03](https://github.com/abarsegov/whales2human/blob/56262d7eea7573e851cb3ccd85fb6eef31972b38/experiments/listener-forecast-plan.md) predicts the actual reduction of the absolute gap to A's starting depth over the next minute. A ridge regression uses both animals' depth and velocity histories, the gap and direction, B's projected closing at five time scales and B's own click history where available. The second model adds the two flags for A. Both require steady earlier clicking for A's flags (at least 100 clicks in 300 seconds ending with the last click). Train on all but one complete date, standardizing on training data only. Give each date equal weight in fitting and scoring. This measures what the two cues add together. The selected cues and the dates have been studied previously.

I issued every 10 seconds on the common clock with both depths ≥200 m, sufficient history and complete depth lags. I dropped no forecast on the basis of a later dive or turn. For a suspected shared sequence starting on A within 330 s of issue, wait for all five clicks on both tags to confirm it before excluding the window. This retained 12 more of 15,772 eligible rows than flagging a match from its first click offline. There were 13,836 issued and 18 without B follow-up. A prefix ending before the first click triggered an input error on the initial run. The corrected reader gives all six indicators zero for this empty history. Prefix and full-sequence flags agree at the sampled times. Predictions from an augmented least-squares solve agree to within 0.000001 m.

| Date group | Rows | Pause / stop | History MSE (m²) | With cues (m²) |
|---|---:|---:|---:|---:|
| 119 | 3,280 | 94 / 234 | 598.10 | 600.99 |
| 061 | 2,020 | 132 / 150 | 716.47 | 709.10 |
| 078 | 2,612 | 128 / 227 | 613.78 | 617.21 |
| 090 | 2,976 | 174 / 156 | 669.92 | 661.84 |
| 091 | 2,886 | 163 / 242 | 535.40 | 528.68 |
| 133 | 44 | 3 / 17 | 4,522.81 | 4,665.57 |
| **Mean over dates** | **13,818** total | | **1,276.08** | **1,297.23** |

Error grew 1.66%, improving on three of six dates. With forecasts only at whole minutes it grew 4.06%. Where A also had coverage and passed the confirmation filter at ±700 s, the MSE savings were −2.01% at the real time, +0.76% earlier and −0.57% later. Both forecasts use the same A and B motion histories for those comparisons. The shifted flags are diagnostic controls only. The later ones require future data.

### The strongest counterexample

Group 133 consists of only 44 rows, all with B's click history missing. These made up 0.37–0.42% of training rows when scoring the other dates, but carried 20% of training weight. Omitting its test score alone changes the loss to a **0.506% gain**. [LB-04](https://github.com/abarsegov/whales2human/blob/75c5e379d53ac6351c87170af218267de481662b/experiments/listener-leverage-plan.md) then excluded that date from both fitting and scoring.

| Analysis | MSE saved, equal dates | MSE saved, pooled rows |
|---|---:|---:|
| Six dates | −1.657% | +0.384% |
| Five dates, refit | +0.306% | +0.276% |
| Six dates without B's click terms | −1.392% | −0.214% |
| Five dates without B's click terms | +0.165% | +0.141% |
| Six dates with equal training weight per row | −1.541% | +0.189% |

On the five dates with both lists, the gain stayed positive when omitting each remaining test contribution (+0.215% to +0.440%) and at whole minutes (+0.490%). On common coverage the real cues (+0.346%) beat both wrong clocks (−0.007% and −0.088%). Yet the primary five-date gain fell below 0.5% and helped on only three dates, short of four. The sparse date, history availability and encounter conditions cannot be separated. Equal dates address a typical deployment and pooled rows emphasize long records. Neither analysis establishes that B heard A. A comparable new encounter with both click lists would be especially valuable.

## Replay and limits

Use Python 3.12 with NumPy and SciPy from this fork's `experiments` directory. Set D to your data directory outside the repository. Read [the T-1667 replay notes](https://github.com/Danikanik/whales2human/blob/919c3f4e089c5614cd8f88d2d15cb638f74811de/experiments/README.md#listener-map) and obtain the 13 pressure files in `S06`, `clall.txt` and the retagged CSV as `retag.csv` from the credited sources under their terms. The six upstream files below are verified by Git blob ID, the 15 data files by SHA-256. Only aggregate results are included here.

```sh
set -eu
: "${D:?Set D to your input directory}"
U=$(mktemp -d)
base=https://raw.githubusercontent.com/Danikanik/whales2human/919c3f4e089c5614cd8f88d2d15cb638f74811de/experiments/listener-map
for f in listener_map.py gap.py data.py inputs.sha256 output.txt own.json
do
  curl -fsSL "$base/$f" -o "$U/$f"
done
for program in listener_bounds.py listener_distance.py listener_forecast.py listener_leverage.py
do
  python -I "$program" "$U" "$D/clall.txt" "$D/retag.csv" "$D/S06"
done
```

The programs also accept several S06 directories in order if the files are stored separately. Replay [bounds](listener_bounds.py) against [LB-01 output](lb1c.txt), [distance](listener_distance.py) against [LB-02 output](lb2.txt), [forecast](listener_forecast.py) against [LB-03 output](lb3b.txt) and [date leverage](listener_leverage.py) against [LB-04 output](lb4.txt). The first setup attempt lacked the binary forecast's `own.json`, now pinned above. A [separate scalar check](check_bounds.py) by another Codex agent initially compared shifts in metres to standardized cutoffs. It now compares metre distances to metre errors. A synthetic check uses non-unit variance with 10 of 999 draws in each tail. Both implementations agree on the observed count, multiplier and both tests of 24. This verifies arithmetic under the stated assumptions.

Source credit goes to Ellen Jacobs and colleagues ([S06](../SOURCES.md#s06-depth-and-posture), CC BY 4.0), Tiago A. Marques and the original tagging and annotation teams ([S429C](../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)), Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant ([S19A](../SOURCES.md#s19a-retagged-deployment)) and the Dominica Sperm Whale Project. Credit @Danikanik for the map, analysis code and corrected gap treatment, and @yesetsissenov for identifying the recording gap. No paper or discovery verdict is changed here.
