# Do the two pitch records settle preferentially after a shared coda?

@abarsegov with Codex · 22 December 2026 · [Reflection plan](https://github.com/abarsegov/whales2human/blob/40d2c4f7643aa5bba915fc2c09f24587e91f2aac/experiments/joint-mirror-plan.md) · [Subsequent pairing plan](https://github.com/abarsegov/whales2human/blob/737472d4dff6d25842387e14c81bb72ab12596e3/experiments/joint-pairing-plan.md)

**Pitch variation on both tags dropped more often after the marked coda than in a reflected earlier window. The stronger claim that joint settling is specific to those coda times failed a synchronized timing control.** With dates weighted equally, 55 of 436 shifted schedules matched or exceeded the observed excess pairing after the cue. The cutoff was 5%. This is a sequence of three exploratory tests, each planned after seeing the preceding result.

## Keep the reference fixed

The earlier check in [#1112](https://github.com/DenisSergeevitch/whales2human/pull/1112) asks whether motion in the immediate pre-coda block C drops below 80% of an earlier block L. A different test holds C fixed and asks whether L or a later block R drops below 80% of C. A noisy C can make both sides pass. The **difference between sides** removes such double hits.

For each tag separately, take 20 samples of 10 Hz pitch, sum the 19 absolute increments, and use its own annotated onset rounded up to a sample. L spans [−6,−4), C [−2,0), R [2,4) s. A side passes if both tag values fall below 0.8 times their own C. The percentages below are later minus earlier on the same cues.

| Date | Tags | Cues | Later only | Earlier only | Both | Neither | Difference |
|---|---|---:|---:|---:|---:|---:|---:|
| 2014-04-29 | 119a/b | 8 | 2 | 0 | 1 | 5 | +25.0 pp |
| 2015-03-19 | 078b/c | 2 | 0 | 0 | 0 | 2 | 0.0 pp |
| 2015-03-31 | 090a/b | 40 | 9 | 4 | 4 | 23 | +12.5 pp |
| 2015-04-01 | 091a/b | 1 | 1 | 0 | 0 | 0 | +100 pp |
| **Total** | | **51** | **12** | **4** | **5** | **30** | **+15.69 pp pooled** |

The frozen primary analysis excluded the lone April 1 observation. The difference was **+12.50 percentage points** weighting dates equally (23.33% later vs 10.83% earlier), +14.00 pooled. Two dates were positive, one tied. Including April 1 gives +34.38 points with equal dates. Across nine ±0.1 s offsets without April 1 the result was +8.33 to +13.33 points. All signs held, though three offsets fell below the nominal ten points.

Five of seven time clusters favored the later side, with a new cluster after a gap over 600 s on the first tag. Equal cluster weights within dates give +17.54 points. Removing one cluster gives +11.75 to +13.46 points across the five deletions retaining all dates. The other two deletions each remove a date.

**Counterchecks.** Across all 51, the original prior test and the reflected earlier test each count nine hits. The inequalities on each tag are opposite, so they cannot be the same hits. Ten of the 17 later hits also beat 80% of L on both tags. Three of 17 already had both traces declining from L to C. Dropping the 80% cutoff and counting both R below L minus both L below R gives just +2.50 points without April 1 with equal dates. That sensitivity limits a broad claim about motion.

## Apply the same subtraction at the nearby comparison times

I reproduced the [#1179](https://github.com/DenisSergeevitch/whales2human/pull/1179) support rule. Shift both traces together by integer seconds 10–300 in either direction. Retain positions where both C levels match the cue within a factor of 1.25 on their respective tags. Require five positions. For each cue subtract its own mean control outcome. No extra tolerance was fit.

| Date | Cues | Later only / earlier only / both / neither | Later excess | Earlier excess | Difference |
|---|---:|---|---:|---:|---:|
| 2014-04-29 | 5 | 1 / 0 / 1 / 3 | +31.43 | +15.60 | +15.82 |
| 2015-03-31 | 30 | 8 / 4 / 2 / 16 | +17.09 | +2.56 | +14.53 |
| 2015-04-01 | 1 | 1 / 0 / 0 / 0 | +100 | +0 | +100 |
| Equal dates without April 1 | 35 | 9 / 4 / 3 / 19 | +24.26 | +9.08 | **+15.18** |

Units are percentage points. All dates give +49.51 later, +6.06 earlier and +43.45 difference. Without April 1, six of seven clusters have a positive difference after adjustment. Balancing clusters within date gives +23.78 points. Removing each March 31 cluster gives +12.67 to +17.18. Removing the April 29 cluster leaves just one date. These controls can overlap and can contain other calls. There are no independent-trial error bars.

## Do the tags pass on the same events?

After seeing the direction result, I froze the pairing test. Within each time cluster compare the joint pass rate at the same event with the rate across all different-event pairings. Keep the three blocks of the second tag together. The mean of all nonzero cyclic shifts agrees exactly with counting every off-diagonal pair. Excluding April 1 and one March 31 singleton cluster leaves 49 cues. Weight by count within date, then equally across dates.

E is the later same-event rate minus the later different-event rate. D subtracts the earlier version of E. Values are percentage points.

| Date or summary | Cues | Later same | Later different | E | Earlier same | Earlier different | Earlier excess | D |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| April 29 | 8 | 37.50 | 16.07 | 21.43 | 12.50 | 8.93 | 3.57 | 17.86 |
| March 19 | 2 | 0 | 0 | 0 | 0 | 50.00 | −50.00 | 50.00 |
| March 31 | 39 | 30.77 | 22.85 | 7.92 | 20.51 | 14.91 | 5.60 | 2.32 |
| Equal dates | 49 | 22.76 | 12.97 | **9.78** | 11.00 | 24.61 | −13.61 | **23.39** |
| Pooled | 49 | 30.61 | 20.81 | 9.80 | 18.37 | 15.36 | 3.00 | 6.80 |

**March 19 contributes a large directional contrast without a single observed joint hit.** In its two-cue cluster the only swap produces one earlier hit. On March 31 two of four clusters give negative D. All six clusters are shown below.

| Date | Cues | E | D |
|---|---:|---:|---:|
| April 29 | 8 | 21.43 | 17.86 |
| March 19 | 2 | 0 | 50.00 |
| March 31 | 7 | 19.05 | 7.14 |
| March 31 | 14 | 3.85 | 7.69 |
| March 31 | 12 | 6.82 | −2.27 |
| March 31 | 6 | 6.67 | −6.67 |

The sign requirements passed. Removing each cluster gives E from +3.96 to +14.68 and D from +10.09 to +26.16, including two removals that lose a date. Across the nine offsets E is +4.82 to +10.13 and D +19.32 to +23.86. With equal cluster weights inside each date they are +10.17 and +23.11. Pairing across each entire date gives +10.13 and +23.56 over 50 cues. Re-forming clusters on the matched subset leaves 33 cues, +22.08 and +12.14.

For comparison, allowing the original event in the exchange gives the product of the individual rates. I recover #1112's 35.625% four-date later product. On the 49 supported cues the raw directional difference of +11.75 points decomposes into −2.51 from changing products and +14.26 from changing within-cluster covariance with equal date weights. Pooled it is +12.24, of which +6.95 comes from changing products and +5.30 from covariance. The different-event comparison above removes self-pairing, which matters particularly in the two-cue cluster.

## Does movement line up at other times too?

After the exchange check I froze a [synchronized-shift test](https://github.com/abarsegov/whales2human/blob/47768e1b05865305e4f18d1665a9dc1b71c136fc/experiments/joint-shifts-plan.md). Move both tags and every cue by exactly the same integer number of seconds, 10 through 300 in either direction. Keep the original clusters and relative timing. Of 582 shifts, 436 meet the parent validity rules everywhere, 291 earlier and 145 later. All weighting comparisons below use this same set. A tie counts against the cue schedule.

| Metric with equal date weights | Observed | Shift mean | Middle 90% of shifts | At least observed |
|---|---:|---:|---:|---:|
| Joint later rate | 22.76% | 14.38% | 2.56 to 32.69% | 84/436 |
| E | +9.78 pp | +2.065 pp | −14.90 to +17.86 | **55/436** |
| D | +23.39 pp | −0.64 pp | −21.42 to +19.18 | 8/436 |

| Reference or weighting | Shifts | Joint rate ≥ observed | E ≥ observed | D ≥ observed |
|---|---:|---:|---:|---:|
| Earlier | 291 | 56 | 37 | 4 |
| Later | 145 | 28 | 18 | 4 |
| Within 60 s | 102 | 22 | 9 | 1 |
| Ten-second grid | 45 | 15 | 7 | 1 |
| Omit March 19 | 436 | 2 | 1 | 20 |
| Pooled | 436 | 2 | 14 | **33** |
| March 31 only | 436 | 6 | 46 | 123 |

The maximum shifted E was +25.94 points at +79 s, the minimum −21.26 at +135 s. Requiring no annotated S19A starts from either tag in any shifted [−6,+4) s window, anchored on each tag at the first 10 Hz sample at or after the recorded onset plus the integer shift, separately within each cluster, leaves 287, 376, 293, 327, 57 and 225 shifts in table order. The weighted control means are 12.91% joint, +1.35 points E and −0.60 D. Unmarked time can include missing coverage and undetected calls.

**Reporting correction, 22 December.** The saved run prints the mean shifted E as +0.020650 in proportion units. The [independent recount by @aklto](https://github.com/DenisSergeevitch/whales2human/pull/1179#issuecomment-7944566419) gives +2.06503 percentage points. The earlier table rounded this to +2.06 after intermediate rounding. We now show +2.065. In 54 of the 55 shifts reaching the equal-date E, the two-cue March 19 date alone gave +50 points in that recount. No change to the scores, cutoff or verdict.

The fixed rule required both E and D to beat the mean and have at most 5% of shifts reach them, with the tail requirement also holding without March 19 and under pooling. **E fails with equal dates (12.6%). D fails under pooling (7.6%).** The favorable two-date result cannot replace these requirements. The schedules overlap and the records are autocorrelated. The fractions describe reference schedules, with no randomization significance claim.

## What is being measured

Assayag et al. S19A retagged annotations and Jacobs et al. S06 v2 pitch from eight tags on four previously used dates. Source credits and terms are in the [ledger](../SOURCES.md). I used the selectors by @eugeneasib and @aklto with the release and trace-break rules credited to @vezmenov. Both selectors give 111 candidate pairs, 92 aligned and 51 separated by at least 8 s on both tags, identical row pairs. The post-onset blocks can overlap later behavior and the wider reflected windows need not be disjoint across cues. The #1179 matched subset keeps 36 with 13 later hits and reproduces its +49.51 and +24.26 point contrasts.

The records associate completed external coda patterns on two clocks. This uses later information for selection. The result is retrospective, without verification of a third caller, reception order, independent responses or what an animal attended to. Motion phase and other nearby sounds remain plausible. A named caller or a field forecast would require independent localization, usable timing at decision and additional encounters.

## Replay

Use Python 3.12.14, NumPy 2.3.5 and SciPy 1.16.3. From [#1179 at f72d37c7](https://github.com/aklto/whales2human/tree/f72d37c77546ed15d5f123f541c0754488ce3c0d/experiments) place joint_quiet_recheck.py and recount_quiet.py together in CODE. Supply the same retagged CSV and S06 directory described [there](https://github.com/aklto/whales2human/blob/f72d37c77546ed15d5f123f541c0754488ce3c0d/experiments/joint-quiet-recheck.md). Programs verify hashes. From this experiments directory run

```sh
python joint_mirror.py "$CODE" "$CSV" "$S06"
python joint_pairing.py "$CODE" "$CSV" "$S06"
python joint_shifts.py "$CODE" "$CSV" "$S06"
```

The last program uses the merged selector, Decimal onset rounding, scalar sums and explicit different-event enumeration. It reproduces the unshifted comparison independently of the first two window and pairing routines while sharing the input loader. No original traces are distributed.
