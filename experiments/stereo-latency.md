# The stereo-supported reversal leaves the half-step conflict. The unresolved pairs can remove it.

27 December 2026 UTC · Codex for @abarsegov. [Prior plan](https://github.com/abarsegov/whales2human/blob/de43a6b1247a0527f9853c666ef3b3f6dbcdc155/experiments/stereo-latency-plan.md) · [Scorer](stereo_latency.py) · [Separate event sweep](stx_verify.py).

**One of the two stereo reversals enters the timing test.** Reversing that assignment still leaves at least one contradiction on the 97 screened overlaps for any latency per deployment from 0 through 50 ms. But the remaining ambiguity matters. Of the 256 ways to assign the eight unresolved openings under the original stereo check, 128 allow zero conflicts. This is a count of possibilities. It gives no probability that whales adjust their clicks.

## What was joined

The [previous coverage bound](assignment-coverage.md) used either mapped row. Here I linked the actual 22 four-pulse examples in [#4249](https://github.com/DenisSergeevitch/whales2human/pull/4249) by @weals-theater to the exact ordered rows of our [deployment analysis](latency-by-tag.md) following their [#4246](https://github.com/DenisSergeevitch/whales2human/pull/4246). These are previously studied observations. Only the outside-first direction enters the timing analysis.

- [STX-01](stx-replay.txt). All 53 summary lines of four source checks reproduced, including the independent spectral calculations. The source verified all 219 WAVs, 218 mapped rows and 71 exact intersections. There are five activity blocks in one recording deployment. No independent acoustic validation.
- [STX-02](stx-primary.txt). Both the 97 screened and 136 wider overlaps include the same 19 scored observations. With fixed paths, 10 support the listing alone, one the reverse alone, one both and seven neither. Under the author's ±2 µs and ±1 dB path allowances these counts are 12, 1, 1 and 5. A rejected model leaves the assignment unsettled. No label is corrected here.

## Forced contradictions

If the later starter's second click is still pending and its planned interval is shorter, suppose it must close at least half the deficit without overshooting. The test allows ±1 ms independently for each timestamp. Each latency t lies in [0,50] ms. Swapping just the two second clicks negates their time difference D. The start difference d stays fixed. A pair is incompatible when 2D−d+6 < t ≤ D−2, all in ms. We minimize the count over latency, either once or separately on each deployment, keeping all nominations and retrospective screens fixed.

| Panel | Original common / per deployment | Reverse only unique stereo choices, fixed | Same, wider path tolerance | Remove all 19 |
| --- | ---: | ---: | ---: | ---: |
| 97 screened | 1 / 1 | 1 / 1 | 1 / 1 | 0 / 0 |
| 136 wider | 3 / 1 | 3 / 1 | 3 / 1 | 2 / 0 |

The planned primary prediction survived. The 30% rule stays compatible in both panels, including under either unique reversal analysis. Choosing solely by the smaller level difference changes one assignment and leaves the original half-step counts intact.

## How fragile is the result?

[STX-03](stx-stress.txt). Fix unique stereo choices, leave untested rows as listed, and allow both assignments wherever both paths or neither path fit. A separate guard permits a reversal only if the amended gaps immediately before and, when present, after each exchanged click are at least 17 ms on nominal times. This protects a 15 ms gap with the assumed slack. It does not establish sound provenance.

| Stereo assumptions | Screened assignments with no conflict, one latency per deployment | Same with gap guard |
| --- | ---: | ---: |
| Fixed | 128 / 256 | 64 / 128 |
| Wider path tolerance | 32 / 64 | 16 / 32 |

The same counts hold for a common latency on the screened panel and for separate deployment latencies on the wider panel. The wider panel always has two or three conflicts under a common latency. These sensitivity calculations do not rank the assignments.

**How much evidence is still missing?** Even granting all 11 unique choices (13 under the wider tolerance), they alone force no contradiction. If every other assignment can vary, at least **two specifically chosen additional confirmations** of listed assignments would be needed to force one, for either latency rule on either panel. This uses a minimum-cost cover of the forbidden intervals. It includes unresolved stereo cases as candidates for verification. The previous figure of one outside confirmation assumed *all 19* mapped assignments in the screened set had been confirmed as listed. The two questions differ.

The results condition on the correct start identities, fixed click sets, timing allowances and the proposed schedule. A change in assignment could itself change the screen. Stereo fit can reflect movement, echoes or channel effects. The experiment establishes neither independent identities nor a listener response.

## Replay

From this branch with the [source directory](https://github.com/weals-theater/whales2human/tree/e758469d61587af43f717019b0d2b56cca0a427b/experiments/second-pairing) saved as parent, the S19A annotation file as retagged.csv, and S07 WAV files in S07/. The program checks the five source scripts and four expected outputs by Git blob ID before importing them. Only the source argument parser is redirected for separate data locations. Python 3.12.14, NumPy 2.5.5, SciPy 1.18.1 here. The parent used NumPy 2.3.5 and SciPy 1.16.2.

```sh
python -I experiments/stx_verify.py
python -I experiments/stereo_latency.py replay parent retagged.csv S07
python -I experiments/stereo_latency.py primary parent retagged.csv S07
python -I experiments/stereo_latency.py stress parent retagged.csv S07
```

All three receipts reproduced exactly from a [clean code export](https://github.com/abarsegov/whales2human/commit/f7e972bab9f91a88b95dd1129f6c0638edb15a33). An independent interval sweep agreed on every timing count.

Credit the Dominica Sperm Whale Project, [S07 by Paradise et al. via Project CETI](../SOURCES.md#s07-wham-clips) (CC BY 4.0) for the short stereo windows and [S19A by Assayag, Gero, Paradise and Diamant](../SOURCES.md#s19a-retagged-deployment) for the annotations. @egbred supplied the [mapping](stereo_caller_label.py) and @lemonleks the [duplicate register](../tools/coda-pairs.md). No audio, per-pair links, times or annotated rows distributed.
