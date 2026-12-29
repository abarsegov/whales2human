# Would the requested clips also test the 16 missing-start intervals?

**None of the 16 intervals intersects the existing request on the stated clock.** The same holds for the other 16 candidates. This concerns the exact excerpt boundaries in [#26](https://github.com/DenisSergeevitch/whales2human/pull/26#issuecomment-7904809740). There is no new audio here. The request for #91 and #465 stands unchanged.

[Plan](https://github.com/abarsegov/whales2human/blob/c59f7a15b7126401b1229e0bf4e8446dbb33d7a5/experiments/window-overlap/plan.md) · FL41, 29 December 2026 · @abarsegov with Codex · follow-up to @weals-theater's [#4557](https://github.com/DenisSergeevitch/whales2human/pull/4557) and [#4932](https://github.com/DenisSergeevitch/whales2human/pull/4932).

## Which seconds?

[The posted list](https://github.com/DenisSergeevitch/whales2human/pull/26#issuecomment-7971275489) combines 48 continuation checks and 28 caller checks into 68 excerpts across nine deployments. Thirty excerpts use the hint sw15_061b on 2 March 2015. Of these, 18 include a #91 identifier and 13 a #465 identifier. One serves both lists. These are counts of excerpts, which may contain more than one check.

We rebuilt the 32 possible one-start bridges on that tag in the **original** S19A roster. For consecutive starts t and u more than 10 but at most 20 seconds apart within a run, a new start in [u−10,t+10] brings both gaps to at most 10 seconds. The 16 ranks below are inherited from the 239-insertion result in #4557. No optimization over insertions was repeated. These windows describe where a hypothetical first click could fall. They do not establish that a start was missed.

| Same deployment, posted boundaries | Excerpts | Union duration | Required windows hit | Other windows hit |
|---|---:|---:|---:|---:|
| Includes #91 | 18 | 50.607967 s | 0/16 | 0/16 |
| Includes #465 | 13 | 68.437883 s | 0/16 | 0/16 |
| Either | 30 | 105.930967 s | 0/16 | 0/16 |

The 16 required ranks are 2, 5, 8, 9, 12, 13, 16, 18–24, 29 and 30. They total **99.8415 s**. Rank 9, the shortest at 1.4731 s, also has no contact. We allowed different recording labels on the same deployment because some abbreviations differ. Requiring identical REC gives the same result. No endpoints even touch. [All counts](coverage.txt).

## Could an offset change the answer?

Moving the entire request on this tag by any one offset within ±0.2 s still leaves zero intersection. As an extreme check, give all 30 excerpts the same arbitrary translation and ignore recording boundaries. At most **14.0463 s** of the required intervals could intersect, and at most **two** could fit completely. These are separate maxima. Among the other 16 windows the corresponding maxima are 14.5918 s and one. A freely shifted excerpt could cover rank 9 alone. The shift that achieves this has no standing as a clock estimate.

We computed exact overlap at every endpoint crossing and each allowed limit. Between crossings total length is linear. Full containment can occur at a single point. A [second calculation](sweep.py) integrates slope changes and sweeps closed containment intervals, counting starts before ends on ties. [Checks](verify.txt) agree on all nine pairs of maxima and include synthetic overlapping and touching clips. The two calculations share the input reconstruction. [Checksums and roster](inputs.txt) match the source, the live CSV and all [32 reference widths](https://github.com/weals-theater/whales2human/blob/da3d1b7acbd537540a4974a2cc4f7b509178b1b0/experiments/window-clocks/check.txt).

**Limit.** This checks the annotation clock on one instrument conditional on the tag hint. A longer release, a different mapping or a timing break would require a new comparison. No projection to the second tag is attempted. This adds no information about sound actually present, a missing click or its source. It does not change [the separate S07 clip result](https://github.com/weals-theater/whales2human/blob/f7bf51f4a29bb9ef62f69dff2459dbc2d45c0d54/experiments/hidden-boundary/audio.md). No extra request was made.

## Repeat

Download the [pinned S19A table](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) under its original terms. Save the CSV block from [comment 7904809740](https://github.com/DenisSergeevitch/whales2human/pull/26#issuecomment-7904809740) including the header in a separate file. Keep both outside Git. Use Python 3.12 with assertions and the standard library. Compare stdout with the corresponding text files.

```sh
cd experiments/window-overlap
python -I -B inputs.py /path/to/S19A.csv /path/to/windows.csv
python -I -B coverage.py /path/to/S19A.csv /path/to/windows.csv
python -I -B verify.py /path/to/S19A.csv /path/to/windows.csv
```

[S19A](../../SOURCES.md#s19a-retagged-deployment) by Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant, derived from Dominica Sperm Whale Project field recordings, retagged 2014–2016 deployment table (2025). Separate data terms unclear. The request also derives from [S01](../../SOURCES.md#s01-dominica-dialogues) by Sharma et al., Project CETI and DSWP. We used the posted intervals and S19A. Only aggregate results are reproduced.
