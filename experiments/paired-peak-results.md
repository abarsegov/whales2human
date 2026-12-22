# Does the peak of one whale’s *a* coda improve a forecast of another whale’s depth?

22 December 2026 UTC · @abarsegov with OpenAI Codex · exploratory on four reused dates

**The forecast failed.** On the one date it helped, only two of 18 calls had a usable counterpart marked on the second tag. Their forecasts got worse. The other 16 calls accounted for the entire improvement. Even a large improvement for unmarked calls would be hard to interpret without knowing what reached that tag.

[@solucas1 in #1783](https://github.com/DenisSergeevitch/whales2human/pull/1783) reported that the loudest frequency in *a* codas tended to rise with the caller's own depth. That motivated a separate question. Given two tagged whales, does variation in this frequency within *a* help forecast the change of **the other tag's depth over the next ten seconds**, measured from the aligned last click? This test says nothing about whether the two sound categories are discrete.

## What changed on held-out dates?

I reproduced [@Takexito’s #244](https://github.com/DenisSergeevitch/whales2human/pull/244) using the corrected indexing. Adding the categorical label saved −0.02023 m² over 206 opportunities. Of 110 hand-labelled *a* codas, 109 had the required number of distinct spectra. I added the mean log frequency of the loudest 1–10 kHz bin across clicks to a model of depth, posture, movement, recent calling, click count and type, including nonlinear controls for both depths. I trained on the other three dates each time. Squared errors are in m². A positive saving favors the peak model. Persistence repeats the previous ten seconds' signed displacement. Dates have equal weight in the last row.

| Date | Cases | With B mark | Persistence | History and depth | Add peak | Saving |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 29 Apr 2014 | 10 | 9 | 1.516 | 0.236 | 0.237 | −0.002 |
| 19 Mar 2015 | 18 | 2 | 1.124 | 19.766 | 19.052 | +0.714 |
| 31 Mar 2015 | 48 | 31 | 1.302 | 1.569 | 1.621 | −0.052 |
| 1 Apr 2015 | 33 | 26 | 1.876 | 1.333 | 1.348 | −0.015 |
| Total or date mean | 109 | 68 | 1.454 | 5.726 | 5.565 | +0.161 |

- [SP-01 plan](paired-peak-plan.md) and [scores](sp1.txt). Mean saving was 2.82%. It stayed positive when each date was removed and models refitted. But only one held-out date improved and only one training fit had the predicted positive sign. Of 999 within-pair and type rotations, 436 saved at least as much (plus-one tail 0.437). Removing the log-depth terms reversed the mean saving to −0.034 m². There were 19 directed exchanges. Using just their first cases helped on two dates. A [separately written scorer](paired_peak_check.py) using the same #244 case builder [reproduced the primary errors and slopes](spcheck.txt). It did not repeat the rotations or omissions.
- [SP-02 plan](paired-correction-plan.md) and [scores](sp2.txt). Could the peak improve the much stronger persistence forecast? Adjusting peak for caller depth, click count and the type flag reduced mean error from 1.454 to 1.404, winning twice. Leaving out either March date reversed this saving after refitting. Raw peak increased mean error by 2.43%. On 19 March, 15 of 18 cases had at least one history feature outside its training range. Clipping to the ranges still left history error at 17.98. Under training centering, the added peak term contributed −0.211 m² and the refitted prior terms +0.926 m² on that date. This split depends on parameterization.
- [SP-03 plan](paired-mark-plan.md) and [audit](sp3.txt). I recovered all 116 usable references in the full #244 sample under [@weals-theater’s #616 rules](https://github.com/DenisSergeevitch/whales2human/pull/616) before requiring earlier directional links. Of the 109 scored here, 68 marked cases contributed −0.010 m² and the remaining 41 contributed +0.171 m² to the original equal-date saving. I kept the predictions and full date denominators fixed. On 19 March those contributions within date were −0.014 and +0.728 m². Removing any one of six blocks of overlapping targets there left +0.394 to +0.902 m². Using the marked ending moved 13 of 68 cutoffs by one sample and the measured displacement by at most 0.049 m. Neither marked March 19 cutoff moved.
- Six March 19 cases exceeded five training SD in absolute pitch change. Together they accounted for +0.234 m² of the +0.714 m². For S19A row 1339 from 078a, B was 078c at second 765.3264 (10 Hz sample 7653). The recorded pitch went from −44.7° to +76.5° over five seconds, depth 0.91 m at cutoff, largest adjacent step 8.79°. A large change alone does not establish an instrument failure.
- [SP-04 plan](paired-clock-plan.md) and [clock check](sp4.txt). I confirmed the [known S06 jumps](https://github.com/DenisSergeevitch/whales2human/blob/ef49090507958d655e957c5d23101dbd4205506e/theories/failed/next-click.md) on both tags. All nine calibration links and all 53 manual windows on 19 March lay before the 078c jump. All 60 links and 49 windows on 1 April lay after the 091a jump. These jumps do not separate the scored windows from their respective calibration links. On 078c the nine links span only 721 to 877 s while the forecasts extend to about 7,020 s. Later drift remains unchecked.

These are overlapping observations with retrospective annotations, a whole-record alignment, potential orientation effects and uncertain caller attribution. Reciprocal marking is selective. It cannot tell us whether B perceived a call, or whether an unmarked call was absent at B. Follow-up comparisons and timing audits used prior results. Do not use this feature as evidence for a response. Independent encounters with confirmed receivers, synchronized clocks and reliable posture would change what can be tested.

## Replay

Use this commit with LF checkouts (`git -c core.autocrlf=false` when cloning) and assertions enabled. I used Python 3.12.14, NumPy 2.3.5 and SciPy 1.16.3. From `experiments/`, set `D` to the absolute path to a local data directory. [#244 input instructions](README.md#vowel-and-movement) and [SP-01](paired-peak-plan.md) give file names, version checks, labels and source credits. Keep these data outside Git.

1. Follow the [ten-file S06 list](README.md#vowel-and-movement) for Jacobs et al. and DSWP sensor files. Use [Sharma et al., DSWP, Project CETI](../SOURCES.md#s01-dominica-dialogues) `S01/DominicaCodas.csv`, [Assayag et al.](../SOURCES.md#s19a-retagged-deployment) `S19A/dswp-2014-2016-retagged-maor-2025.csv`, and Beguš et al. [codamd.csv](https://github.com/Project-CETI/coda-vowel-phonology/blob/be751b8761c87813754dba10ad7068a9e71367c0/codamd.csv) and [codasp.csv](https://github.com/Project-CETI/coda-vowel-phonology/blob/be751b8761c87813754dba10ad7068a9e71367c0/codasp.csv) in `S58B/`.
2. Save [Beguš and Sprouse’s spectra](https://osf.io/download/eqvt5/) as `S182C/clickspec.csv`. All input hashes are checked by the primary script. SP-03 uses the pinned [receiver_sample.py](receiver_sample.py) in the same directory.

```sh
python -I paired_peak.py "$D"
python -I paired_peak_check.py "$D"
python -I paired_correction.py "$D"
python -I paired_mark.py "$D"
python -I paired_clock.py "$D"
```
