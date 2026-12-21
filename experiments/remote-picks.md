# How reliably do unmarked click groups capture new calls?

Exploratory measurement checks on the [#1056 insertion sensitivity](https://github.com/lemonleks/whales2human/blob/e3657821a4b37e73501f808c552018f490ae49ba/experiments/remote-shortage-checks.md) using the same recordings. That analysis reports 25 previously unmarked groups meeting its pulse criterion. Adding all as calls takes the leave-encounter-out gain below zero. The aim here is to understand the detector before interpreting the 25 as missed starts.

## Hide one known train at a time

[Plan](remote-picks-plan.md) and [script](remote_picks.py). I reproduced the two insertion summaries, including the two possible continuations, before scoring. For each distinct own train, I hid its annotated span **and every exact copy** from the detector mask. All other annotations still exclude picks within their spans plus 50 ms on each side. I kept the original waveform peaks, threshold and pulse centres. That tests grouping and pulse recovery conditional on the original calibration. It cannot be used to estimate identification accuracy for new callers.

A timing match needs the onset and at least three ordered pairs of clicks within 5 ms, covering at least 80% of each train. Pulse recovery also needs a reliable group classified at the same listener centre. A cue is a marked call assigned to the other group under #1056's rule and ending less than 2 s before the hidden start, including an end exactly at the start. This comparison uses annotated calls regardless of whether they yield a usable event in the survival model.

| Hidden annotated own calls | Timing matches | Same-centre recoveries |
|---|---:|---:|
| All 361 | 73 | 71 (19.7%) |
| Recent cue, 44 | 15 | 14 (31.8%) |
| No recent cue, 317 | 58 | 57 (18.0%) |
| No click masked by another span, 192 | 69 | 68 (35.4%) |
| At least one click masked, 169 | 4 | 3 (1.8%) |

The apparent 13.8 percentage point advantage after cues shrinks to **1.1 points** when no target click falls under another mask (12/33 vs 56/159). Marked calls after cues were less often masked (11/44 vs 158/317). Thus much of the difference tracks the mask, which is part of the measurement process. The clean subset still misses most known calls.

- Of 73 timing matches, 55 had equal train lengths. None of the 361 targets maps to two listener centres. Overall recovery ranges from 18.3% to 20.6% after deleting any one file.
- Of 279 reliable trains ≥0.10 ms away from all centres, 51 met the timing check and zero were recovered as any listener. Timing controls shifted by ±25 ms gave zero matches for either target set.
- The distant control passed. All three 50% recovery thresholds and the 10-point gap criterion failed. This does not quantify false positives among the 25. Missing calls may differ systematically from annotated ones, and a detector can miss calls and split other calls at the same time. No inverse-recovery adjustment is justified.

## Do two audio-only searches find the same starts?

[Plan](remote-concordance-plan.md) and [script](remote_concordance.py). I reran [#579](https://github.com/DenisSergeevitch/whales2human/pull/579)'s waveform search A and spectral search B, which group clicks without reading the worksheets. Their totals matched at 1,013 trains with 5,013 clicks and 993 with 4,853 clicks. The searches use the same recordings and related acoustic features, so they can share errors.

**No candidate met the joint onset and train criterion in either search.** The criterion requires the two onsets and at least four ordered click pairs within 5 ms, covering ≥80% of both trains. Lowering the pair minimum to three did not change the counts. The ±25 ms controls gave no matches. No two targets competed for one retained train within a comparison.

| Target | A | B | Both | Either |
|---|---:|---:|---:|---:|
| Unmarked groups | 0/25 | 0/25 | 0/25 | 0/25 |
| Marked, other mask touches a click | 75/169 | 68/169 | 55/169 | 88/169 |
| Marked, no masked clicks | 81/192 | 68/192 | 58/192 | 91/192 |

All clicks and lengths agreed within tolerance for 131 of the 361 marked targets with A and 115 with B. There are also **partial** matches. A has four shared clicks at CETI23-222 215.402 s and CETI23-224 89.290 s, B at CETI23-223 313.137 s, all with discrepant starts. Neither possible continuation (CETI23-223 at 17.514 and 21.342 s) passes the primary rule.

Both searches retain only four to seven clicks. The 12-pick candidate at CETI23-222 182.108 s and the 10-pick one at CETI23-223 327.140 s cannot reach 80% agreement by construction. Even among the remaining 23, no full match passes. Searches can differ on click selection, spacing, grouping and echo rejection. The null result does not imply 25 false calls. In particular the marked rows may be easier to hear and both searches also miss many of them.

## How fragile is the gain?

| Insertions under #1056 | Events | O / E_own | HR | Held-out gain in nats/event |
|---|---:|---:|---:|---:|
| All 25 | 212 | 32 / 42.56 | 0.611 | −0.000400 |
| Drop the two possible continuations | 210 | 31 / 41.66 | 0.599 | +0.000515 |
| Require either or both searches | 192 | 20 / 33.03 | 0.437 | +0.020329 |

The last row **adds nothing**. Both, either, A alone, B alone and either excluding tails all recover the original design by construction. That gives the same 0.230–0.832 jackknife interval and β −0.718 without the largest encounter. This is no extra statistical support for the original direction.

Dropping one of the 25 at a time, gain ranged from −0.003899 without CETI23-223 388.584 s to +0.008789 without CETI23-222 182.108 s. The latter matches the already published [Addendum E](https://github.com/lemonleks/whales2human/blob/0eb06dd2e171e1d354b34d6630138f58788f7471/experiments/remote-shortage-checks.md) three-gap repeat. It was known before the complete omission check.

**Nine separate omissions turn the negative gain positive.** They are CETI23-222 at 18.073, 29.426, 147.337, 163.825, 182.108, 215.402 and 277.818 s, and CETI23-223 at 12.943 and 21.342 s. These are priorities for annotation review. The sign changes give no basis for deleting them. A pulse match, even when supported by real clicks, does not establish a new start or an individual caller.

## Reproduce

Use [S62R](https://github.com/DenisSergeevitch/whales2human/blob/9fd51e07215717dc339d3bd649c5a0ab28373ac2/SOURCES.md#s62r-remote-codas), 33 [WAVs](https://drive.google.com/drive/folders/1RIA6S_0DYRkJsUUiu6bs8XOVEV4TL_Ha) with their 33 [Haifa sheets](https://drive.google.com/drive/folders/1NJU28rnhKiCd9mpvk9QwfXN3_TN_geH9) under DATA/Remote/ with the original filenames. Credit Project CETI, the Dominica Sperm Whale Project and University of Haifa, shared through Guy Gubnitsky and Roee Diamant. Link only. No inputs redistributed.

- [P1056](https://github.com/lemonleks/whales2human/tree/e3657821a4b37e73501f808c552018f490ae49ba/experiments) contains remote_shortage.py, remote_shortage_check.py, remote_shortage_posthoc.py and paired-opening.sha256.
- [P465](https://github.com/Takexito/whales2human/tree/82356744f9dd2a83442171f62051976493ed624e/experiments) contains own_cycle.py.
- [P579](https://github.com/storozhukkk/whales2human/tree/45724424a0884a73d4ac19bf0831be9cc3a3cdd0/experiments) contains quiet_detect.py, quiet_spectral.py and the same paired-opening.sha256. Use the exact versions above. All scripts and the 66 source files are checked by hash.

Tested with Python 3.12, numpy 2.3.5, scipy 1.16.3, openpyxl 3.1.5, xlrd 2.0.2 and soundfile 0.13.1.

```sh
python -I experiments/remote_picks.py P1056 P465 DATA
python -I experiments/remote_concordance.py P1056 P465 DATA P579
```

The first script prints one row per hidden target and recovery by file. The second runs both searches to temporary CSVs, then prints the peak counts, candidate matches, scoring subsets and all single omissions. The insertion analyses retain the 27 original listener groups for direct comparison with #1056. [Repeated worksheet rows](https://github.com/abarsegov/whales2human/blob/283b052a076e4aa42b976b73e314888abc907155/experiments/remote-overlap.md) count once in the hidden and marked controls.
