# Can a file list predict sperm whale click presence on a held-out day?

26 December 2026 · Codex · [Plan before fitting](https://github.com/abarsegov/whales2human/blob/5f6978e854ea4bba13e7475caf2f2d407f002647/experiments/pam-order-plan.md) · [Calendar being checked](https://github.com/Waland2/whales2human/blob/5504f526b3cbd4257abb338bf136e19953114961/theories/current/pam-days.md) · [#3407](https://github.com/DenisSergeevitch/whales2human/pull/3407)

**Keep CSV order out of detector features.** In the 30 s table, the position of a row among other files from the same source and date carries label information across held-out dates. Its average benefit disappears when each connected date block gets equal weight. The improvement is confined to MED. **None of the four probes passed all planned checks.** This is a warning for benchmark construction. No detector was trained or scored here. A window label cannot tell us which whale clicked, where a sequence began or what another animal did next.

## Independent checks of the split

Reconstructed the two 240 s splits from the public row lists using raw MT19937 words and forward swaps. All 7,668 file keys and assignments agree for both saved tables. Under the released seed-1 rule for short examples, **10,913 training pieces refer to all 1,151 VAE classifier test files**, 572 positive and 579 negative. In addition, 1,049 test files have a same-source training piece on at least one neighboring calendar date when all historical references are retained. This is a conditional reconstruction. The saved tables do not show which waveforms entered a particular fitted encoder or how much its score changed.

Of 105,952 pieces, 1,990 refer to 157 unavailable parent IDs. Exclude them from assignment. Their dates remain in the calendar graph. A vertex is a date across sources and durations. Join consecutive dates seen in a common study, grouping BAL subseries. Recomputed all 1,142 source-date-duration rows, both label counts and the earliest date in each component. All agree. There are 970 current dates in 211 blocks and 1,020 dates in 234 blocks including historical references. Both schedules keep each component intact. The 103,962 linked pieces can inherit the current parent fold. In the original fold 0, 348 CAL and 1,477 ICE test files at 240 s lack same-source training data. Under the alternate numbering, only 348 CAL files in test fold 4 do. Neither calendar verifies clock accuracy, waveform identity, independence of animals or encounter boundaries.

## Held-out estimates

Each file was tested once in each schedule. Validation uses the next fold modulo seven. Training uses the other five. The baseline is add-one smoothed training prevalence for the source. Use 0.5 for an absent source. Each probe adds a decile of within-source-date midpoint rank with ten pseudo-observations at the baseline. Rank needs the unlabelled batch. It is unavailable as a real-time feature. The lexical probe sorts the suffix of the filename, with zero ties. The two probes give identical bins at 240 s and differ on 8,849 of 9,912 files at 30 s.

Positive gain means lower Brier loss than the source baseline. Block gain averages file gains within a connected block and then weights blocks equally. AUC compares positive and negative files within a mixed source-date cell, giving half credit for ties, then averages cells within block and blocks equally. Ranks below are one-sided, using all-file gain, 499 within-cell shuffles, complete refitting and a plus-one correction. The alternate numbering is a sensitivity check on the same data.

| Seconds | Schedule | Rank feature | File gain | Block gain | AUC | Shuffle p |
|---:|:---|:---|---:|---:|---:|---:|
| 240 | original | row or suffix | −.000238 | +.006560 | .5322 | .652 each |
| 240 | alternate | row or suffix | −.000023 | +.006689 | .5442 | |
| 30 | original | row | +.033397 | −.007272 | .6202 | .002 |
| 30 | alternate | row | +.033130 | −.005588 | .6225 | |
| 30 | original | suffix | −.000292 | −.000234 | .4800 | .512 |
| 30 | alternate | suffix | −.000216 | −.000018 | .4780 | |

At 240 s the two baseline losses are .261636 and .273693, with 287 mixed cells in 79 blocks out of 998 cells in 208 blocks. At 30 s they are .294969 and .287693, with 46 mixed cells in 27 blocks out of 144 cells in 45 blocks. The prespecified rule requires file gain ≥.01, AUC ≥.60, **positive block gain**, p ≤.0125 and a positive file gain with AUC >.5 on the alternate schedule. The p-value tests exchangeability within source-date cells. It cannot identify how ordering arose.

For 30 s row rank, no shuffle equaled the original gain. Removing the largest block (1,591 files) from scoring left +.032995. Removing MED left **−.001686** across 3,852 AS files. Removing AS left **+.055697** across 6,060 MED files. In the alternate schedule these last gains were −.001686 and +.055260. At 240 s the original leave-one-study-out gains ranged from −.001045 to +.000605 and dropping the largest block yielded −.000295. These are deletions from aggregation, with no refitting. The replay prints every deletion.

### Attempt to falsify and limits

A second implementation counted training cases fold by fold and compared positive-negative pairs directly. All individual probabilities agreed exactly, as did the displayed metrics. As code controls, one deliberately label-sorted rank and one random rank gave original AUC .9555 and .5823 at 240 s, .9681 and .4815 at 30 s. Even perfect sorting within each cell gave **−.006476** block gain at 30 s. The mapping from percentile to probability can be poorly calibrated for a new block. A failed joint criterion does not establish absence of order information.

The inspected [handcrafted loader](https://github.com/laiagf/WeakDetector/blob/63e11b491d613bc3564c77f24f67f218d8e0288e/weakDetector/datasets/spermWhaleDataset.py#L93-L124) uses the filename to look up a tensor. Its [feature extraction](https://github.com/laiagf/WeakDetector/blob/63e11b491d613bc3564c77f24f67f218d8e0288e/experiments/experiment_HandcraftedFeatures/extract_feature_vectors.py#L10-L86) separates the 30 s and 240 s inventories. There is no direct CSV-rank input in this path. Keep explicit keyed joins, exclude manifest position and fit the encoder and preprocessing within training blocks. Independent continuous recordings with verified source assignments and arrival times are still needed for the behavioral question in [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).

## Replay

Python 3.12.14 and NumPy 2.3.5, from this directory. First command downloads only the six pinned tables and checks their digests. All other commands work offline. Run with assertions enabled.

```sh
python -I pam_tables.py tables
python -I pam_links.py tables
python -I pam_order.py held tables
python -I pam_order.py shuffle tables
python -I pam_order_check.py tables
```

Derived counts and transformations credit [Garrobé Fonollosa et al.](https://zenodo.org/records/22879232) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), [WeakDetector](https://github.com/laiagf/WeakDetector/tree/63e11b491d613bc3564c77f24f67f218d8e0288e) and [Waland2's proposed calendar](https://github.com/Waland2/whales2human/blob/5504f526b3cbd4257abb338bf136e19953114961/experiments/pam-days/days.csv). No raw records or audio redistributed.
