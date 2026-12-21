# Why the 2018 restart estimate changes with the caller filter

The audio filter adds 43 exclusions. Their timing removes just one observed exposed start but **7.93 expected** under the own-cycle reference. This accounts for about 83% of the rise in log hazard ratio between [#1059's two analyses](https://github.com/DenisSergeevitch/whales2human/pull/1059). Keeping the worksheet exclusions where audio is unreliable still gives HR 0.948. Missing measurements alone are a poor explanation of the shift.

This is an exploratory decomposition of a published result on the same recordings. I froze the [plan](caller-switches-plan.md) after seeing both endpoint fits, the band sweep and the authors' per-tag random-removal check. No new caller assignments are available.

## What changed

I replayed #1059 using the same 244 silences and 234 starts on 19 clips from two May 2018 dates. The hazard ratio compares the wearer's rate of restarting in the two seconds after an eligible other coda ends with the rate outside that window at the same point in its own pause, adjusting for other and own activity. O counts exposed starts. E is the sum of exposed fractions in their risk sets under the own-cycle reference. It is distinct from the adjusted hazard model. I held the starts, risk sets and history covariates fixed.

Of 241 complete other codas, 82 are excluded by both filters. Starting from the worksheet rule, change the following three sets.

- **A** excludes 43 codas within 0.10 ms of the wearer by audio only.
- **R** restores six worksheet exclusions measured reliably outside that band in audio.
- **U** restores 11 worksheet exclusions with no reliable audio estimate.

| Changes from worksheet | Exclusions | O | E | Adjusted HR |
|---|---:|---:|---:|---:|
| None | 99 | 20 | 27.5021 | 0.644397 |
| A | 142 | 19 | 19.5686 | 0.891950 |
| R | 93 | 22 | 28.4134 | 0.688016 |
| U | 88 | 22 | 29.5023 | 0.653493 |
| A + R | 136 | 21 | 20.4798 | 0.948124 |
| A + U | 131 | 21 | 21.5687 | 0.885179 |
| R + U | 82 | 24 | 30.4135 | 0.693981 |
| A + R + U (audio) | 125 | 23 | 22.4800 | 0.936875 |

Across all six switch orders the mean changes in log HR are +0.31242 for A (83.48%), +0.06095 for R (16.29%) and +0.00086 for U (0.23%). They sum to +0.37423 before rounding. These describe contributions to the contrast between two fitted estimates. They do not quantify the fraction of calls misidentified.

The clip jackknife intervals reproduce #1059 to six places, 0.510207–0.813880 on worksheets and 0.635473–1.381229 on audio. I checked all eight sets of cue flags against direct time comparisons and verified additivity on O, E and log HR.

## Was A unusually placed?

I kept the 82 common exclusions and both restorations fixed. Among other calls that had reliable audio and were outside the worksheet band, I randomized the locations of A's 43 exclusions. Each clip kept its own exclusion count. A second control also preserved counts for each exact coda length in clicks within clip. This is a narrower question than #1059's per-tag randomization of all 125 exclusions.

| Match | Calls in strata allowing a swap | Possible allocations | Median HR | Central 95% of HRs | HR ≥ observed | Plus-one fraction |
|---|---:|---:|---:|---:|---:|---:|
| Clip | 62 | 21,455,941,478,400 | 0.91795 | 0.78429–1.07682 | 410/999 | 0.411 |
| Clip and click count | 53 | 116,964,207,360 | 0.91119 | 0.80615–1.03639 | 343/999 | 0.344 |

The corresponding log HR quantiles (2.5%, median, 97.5%) are −0.24298, −0.08561, +0.07402 and −0.21549, −0.09301, +0.03574. Both comparisons miss the planned ≤0.05 criterion by a wide margin. The 43 calls drive the estimate but many other placements move it as far. Similar reception, caller, bout or rhythm within clips could violate exchangeability. These are placement checks, with no causal interpretation.

## Sensitivity to calls and recordings

Restoring worksheet status for one of the 60 discordant calls at a time from the audio endpoint gave HR 0.88211–0.99780. Five single changes cross below #1059's descriptive 0.90 threshold. Rows are one-based in the first worksheet, including its header.

| File stem | Row | Switch undone | HR |
|---|---:|---|---:|
| sw140b_Coda_25 | 4 | A | 0.88704 |
| sw140b_Coda_25 | 6 | A | 0.89863 |
| sw140b_Coda_25 | 11 | U | 0.88903 |
| sw143a_Coda_2 | 7 | A | 0.88211 |
| sw143a_Coda_7 | 36 | A | 0.89589 |

These five calls are influential for a point threshold. There is no independent evidence here for changing their labels.

For the following checks I removed silences from evaluation and rebuilt risk sets and coefficients. I held the original caller signatures and histories fixed. All retained comparisons had cue variation and both exposed and unexposed starts.

| Omitted | Starts left | Worksheet HR | Audio HR |
|---|---:|---:|---:|
| sw140a | 215 | 0.67386 | 0.93583 |
| sw140b | 124 | 0.66511 | 0.97590 |
| sw143a (all of 23 May) | 129 | 0.59875 | 0.90004 |
| Both 20 May tags | 105 | 0.77783 | 0.97606 |

Across individual clips the worksheet HR ranged from 0.61339 to 0.68513 and audio from 0.86493 to 1.07951. Dropping sw140b 12, sw143a 1 or sw143a 5 took the audio estimate below 0.90. Eighteen clips contributed silences. The nineteenth (sw140a 15) has no retained silence, so omitting its intervals under this fixed-history check leaves both full estimates unchanged. Only two dates are represented, making a population reading especially uncertain.

## Reproduce

Use Python 3.12, NumPy 2.3.5, SciPy 1.16.3, soundfile 0.13.1 and xlrd 2.0.2. Preserve the source bytes. With these directories beside the checkout, run from its root, replacing the directory names with their paths.

- P1059 contains [audio_caller_check.py](https://github.com/lemonleks/whales2human/blob/73d9a8b6de7b0ddff9c64facbc9ecdb46b3392d7/experiments/audio_caller_check.py) at 73d9a8b6 and the sibling inputs.sha256, sensor-shape.sha256 and may-audio.sha256.
- P738 contains [own_cycle_2018.py](https://github.com/lemonleks/whales2human/blob/b9d73c0ab9e337f28db918db73f612f02e9b163f/experiments/own_cycle_2018.py) and its inputs.sha256 and sensor-shape.sha256.
- P465 contains [own_cycle.py](https://github.com/Takexito/whales2human/blob/82356744f9dd2a83442171f62051976493ed624e/experiments/own_cycle.py). P1056 contains [remote_shortage.py](https://github.com/lemonleks/whales2human/blob/8dc0d7c48c4c6517f0078c5dd71e05dbd3cd84b7/experiments/remote_shortage.py).
- DATA/S04 contains the 30 worksheets and 19 FLACs in [the source inventory](https://github.com/lemonleks/whales2human/blob/73d9a8b6de7b0ddff9c64facbc9ecdb46b3392d7/experiments/audio-caller-check-files.tsv). The program checks the four source scripts and uses the original loaders to verify the data.

```sh
python -I experiments/caller_switches.py P1059 P738 P465 P1056 DATA
```

Credit to Guy Gubnitsky, Yaly Mevorach, Shane Gero, David F. Gruber and Roee Diamant for [the May 2018 data and annotations](https://doi.org/10.1038/s41598-025-97009-z). See [S04 and access terms](https://github.com/lemonleks/whales2human/blob/73d9a8b6de7b0ddff9c64facbc9ecdb46b3392d7/SOURCES.md#s04-may-recordings). Thanks to @lemonleks for #1059, #1056 and #738 and @Takexito for #465. No recordings or worksheets redistributed.
