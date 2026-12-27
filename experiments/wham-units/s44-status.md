# Peleng · S44 · A repeatable WhAM feature survives local timing exclusion but misses the sign rule

**27 December 2026 UTC · Synthetic results · Grouping claim stopped**

With seven timing constraints the median association with local pulse timing fell from .879 to .088. The WhAM mark still repeated across crop origin and independent receiver noise. It had almost zero correlation with the acoustic contrast and recovered **0/24** complete groupings in each positive series. The two-component acoustic reference passed on this panel, with its weakest count exactly at the threshold. None of these results identify natural units.

[Plan before fitting](https://github.com/abarsegov/whales2human/blob/5c7f12694c52f3432693953f1e2e1ed23fa69f6e/experiments/wham-units/s44-plan.md) · [Fit and independent solution](https://github.com/abarsegov/whales2human/commit/c2c792f79a37b612f7289d1127aaa4ca8bfc1d2b) · [Calibration lock, generator checks and scoring](https://github.com/abarsegov/whales2human/commit/cd7f6b2eb17dc327246fd5b1adb87f6742fb87c5)

## The feature being tested

[S43](s43-status.md) found a WhAM feature that repeated across receiver noise and crop origin but tracked the rise and fall of a synthetic pulse. The previous exclusion concerned only the first WhAM component at the same frame. S44 changes the training constraint. It does not change the peak selector, use more WhAM layers, or shift test-time predictions. The main question remains whether the mark recovers a rule without seeing event times or group labels.

| Method | How the mark is learned |
| --- | --- |
| **H-C**, primary | Maximize paired agreement after excluding linear timing correlations at offsets −3 to +3 |
| **H-Z**, center control | Same procedure and same frames, excluding just the zero offset |
| **H-S**, pairing control | Same seven constraints as H-C, with one calibration view rotated by 112 of the 224 rows within each record |
| **A-U**, acoustic reference | Unchanged first and second full-spectrum components of S42 for timing and sign |
| **Oracle** | True times and signs, without group boundaries |

All three WhAM methods use the identical first component of frozen block 10 to find events. The sign of each mark comes from its own global calibration offset. The direction of the axis is fixed by a single bit of positive covariance with the second acoustic component on calibration frames. The spectral axes use all 257 power bins and the polarity convention of S42. Calibration uses no band partition or grouping rule. This test assumes a binary sign and a restricted search family.

### Training identities and exclusion

Take the same [24 paired inputs](s43-pairing.json) from the [S43 calibration](s43-calibration.json) with independent noise and crop positions differing by 7,000 samples. Mutual nearest frames have a residual difference of 3,000,000 ticks, about 2.13 ms. The opening paragraph of the plan calls the first view H. Its view identifier is A, as in the numbered fitting steps and the sealed input pairs. Each view has 230 frames. Keep the central 224 for fitting, or 5,376 frame pairs, to avoid wrapping a timing window across either end. Use all 5,520 original A frames for scale and polarity only.

Center features and each lag separately within each record and view. Stack those features as D, and the timing lags as T. Constrain the mark vector to the nullspace of TᵀD. Project D onto that space using QR and maximize the regularized, symmetric cross-view agreement there, with penalty 0.1 × trace of the projected Gram matrix / 1280. The independent implementation constructs a reduced basis, whitens by Cholesky and solves a standard eigenproblem. The largest discrepancy was below 6.84e−15 on coefficients and 2.03e−13 on frame scores, versus tolerance 1e−8.

| Method | Rank excluded | Root 1 | Root 2 | Gap | Largest excluded absolute r | Calibration mark r |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| H-C | 7 | 0.929977 | 0.897992 | 0.031984 | 7.681e-17 | 0.007155 |
| H-S | 7 | 0.342017 | 0.339870 | 0.002147 | 3.990e-16 | 0.035349 |
| H-Z | 1 | 0.976986 | 0.961825 | 0.015161 | 1.732e-16 | 0.004189 |

The final column compares the chosen mark to the second spectral component. The roots are regularized calibration objectives. The following correlations are with the first **WhAM** component during fitting, rounded to four decimals. Small calibration correlations are guaranteed by construction. The independent test below uses the first **acoustic** component on a different receiver.

| Method | −3 | −2 | −1 | 0 | +1 | +2 | +3 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| H-C | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| H-S | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| H-Z | 0.0586 | 0.4194 | 0.6053 | 0.0000 | -0.6517 | -0.4156 | -0.0641 |

[Calibration details](s44-calibration.json). H-Z is the center-only version of this constrained fit. It uses a different estimating procedure and fewer fitting frames than H-R in S43.

## New signals and scoring

Use 24 draws in PCG64 namespace 26122744, with two receiver noises and two crop positions per draw. The generator has intact additive noise and a fixed pair of carriers. The four positive cases have a constant product of signs within each disjoint triple. Magnitudes are fixed in Binary, matched on the first two moments in M0 and M2, and continuously varying in Uniform. M2 includes two weak events in each complete set of ten. Controls include independent signs (Random), smooth dependence (Drift), noisy and deterministic phase rotation (Wave, Spin), noise without pulses and a reversal of the product rule (Flip). Flip tests persistence through a change, not absence of groups.

In [2,10) s take peaks at least one calibration unit above each four-second mean with 50 ms exclusion. Fit widths two through four, all offsets and both polarities using the S39 conditional counts. Lock the choice. WhAM input ends by 11 s. A two-step guard resolves handoff repeats, and the [10,12) s bridge only updates history and position. Freeze both forecasts before creating truth tables.

The primary continuation A uses the unchanged full-spectrum scores with global calibration offsets. P uses known bands as a sensitivity test. All blind methods receive a common stream within each continuation path. The prediction target in [12,20) s is sign conditional on detection, with no arrival-time prediction. Require ≥48 marks and log likelihood at least ln(100) above each of 20 rivals, including shifted partitions and continuous phase. Each positive draw needs true width, polarity and group F1 ≥.90 in both intervals plus transfer in all four views. For a control count a call in any view. Do not pool cases, views, detectors or earlier panels.


## Can the blind choice recover the planted rule?

Counts out of 24. Require ≥20 in each of the first four cases and ≤3 in each of the last six. The same oracle is listed under both detectors for reference.

| Future | Prefix | Binary | M0 | M2 | Uniform | Random | Drift | Wave | Spin | Noise | Flip |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | H-C | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 3 |
| A | H-S | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 4 |
| A | A-U | 22 | 22 | 22 | 20 | 0 | 0 | 0 | 0 | 0 | 0 |
| A | H-Z | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 6 |
| A | Oracle | 24 | 24 | 24 | 24 | 0 | 0 | 0 | 0 | 0 | 0 |
| P | H-C | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 4 |
| P | H-S | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 5 |
| P | A-U | 24 | 24 | 24 | 24 | 0 | 0 | 0 | 0 | 0 | 0 |
| P | H-Z | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 6 |
| P | Oracle | 24 | 24 | 24 | 24 | 0 | 0 | 0 | 0 | 0 | 0 |

- **H-C fails under A and P.** No WhAM mark passed even the prefix grouping requirement across all views on any positive draw. Local exclusion cannot claim a benefit over either control. The timing component still located events with F1 ≥.90 for every positive draw. H-C misclassified 52–53% of the matched signs in each positive case. Its high repeatability therefore coexists with poor sign accuracy.
- **The crossed prefix test isolates the sign problem.** Using acoustic signs at WhAM peaks recovered 21, 13, 20 and 13 draws, respectively. Using the H-C mark at acoustic peaks recovered zero throughout. Timing also matters. Even with acoustic signs the WhAM peaks alone lost 3 to 11 draws relative to the full acoustic prefix. In Uniform both acoustic sign paths made 94 sign errors, all below magnitude .30.
- **A-U passes this synthetic panel.** Its prefix was correct in 24/24 throughout. Under A the same two draws failed in all four cases. Draw 19 had just 21–26 future events. Draw 18 had enough events but lost future fit. In Uniform, six views on draws 3 and 21 retained alignment yet missed the likelihood threshold with margin 4.142 versus ln(100) ≈ 4.605. These draw-level explanations were inspected after scoring. The known-band continuation P recovered all positives. Uniform retains the discrete constraint despite its continuous magnitudes.
- **Control behavior matters.** No method transferred on Random, Drift, Wave, Spin or Noise. Under A the first four controls had 23 eligible draws for H-C, while Noise had none. The zero Noise count is abstention. H-C produced three Flip calls under A, exactly the allowed maximum, and four under P. All transferring H-C views chose the wrong product orientation on a geometrically correct triple partition of the prefix. They happened to anticipate the reversal. None passed the separate prefix cutoff or transferred on its Binary twin. The decisions still count against the registered control limit.

## What repeated in the absence of groups?

On Random use the held-out pairing B and E with the receiver and crop assignment reversed relative to training. Use all 459 paired frames per draw without peak selection. Pearson excess is synchronous correlation minus correlation after rotating the second series by 229 frames. Report medians of each statistic separately, then counts for strict comparisons of excess on paired draws.

| Case | Method | Sync | Shifted | Excess | Excess > 0 | Beats H-Z | Beats H-S |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Random | H-C | 0.9478 | -0.0109 | 0.9590 | 24 | 10 | 24 |
| Random | H-S | 0.1095 | -0.0039 | 0.1139 | 21 | 0 | 0 |
| Random | A-U | 0.9693 | 0.0029 | 0.9602 | 24 | 14 | 24 |
| Random | H-Z | 0.9781 | 0.0444 | 0.9350 | 24 | 0 | 24 |
| Noise | H-C | -0.0324 | 0.0088 | -0.0495 | 6 | 8 | 11 |
| Noise | H-S | -0.0058 | -0.0112 | -0.0138 | 11 | 13 | 0 |
| Noise | A-U | 0.0054 | 0.0023 | 0.0011 | 13 | 12 | 11 |
| Noise | H-Z | 0.0003 | 0.0086 | 0.0103 | 13 | 0 | 11 |

**Repeatability passed.** Median H-C excess was .959 versus the .10 minimum. In 24/24 draws it exceeded both zero and H-S, above the required 20. The Noise median was −.049, below .10. H-C beat H-Z on only 10 draws. There is no consistent advantage over center-only exclusion on this measure. The sham itself has a positive median excess on Random, so zero alone is a weak comparator.

### Independent timing and contrast checks

Correlate B marks with E acoustic scores. Each timing lag and the centered first difference use the same central 453 frames. A positive lag samples E later. Contrast uses 459 synchronous pairs. Change ratio is SD(Uniform minus Random) / SD(Random) on view B after changing signs at matched times with fixed magnitudes, phases and noise. Each cell is a median across 24 draws.

| Mark | −3 | −2 | −1 | 0 | +1 | +2 | +3 | Slope | Contrast | Change ratio |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| H-C | -0.0583 | -0.0323 | -0.0297 | 0.0082 | 0.0345 | 0.0177 | 0.0010 | 0.0348 | -0.0050 | 0.0813 |
| H-S | -0.0279 | -0.0291 | -0.0061 | -0.0121 | 0.0191 | 0.0303 | 0.0007 | 0.0180 | 0.0116 | 0.3901 |
| A-U | -0.0342 | -0.0324 | 0.0082 | 0.0750 | 0.0179 | -0.0329 | -0.0324 | 0.0109 | 0.9693 | 0.8579 |
| H-Z | 0.1006 | 0.5795 | 0.7129 | -0.0273 | -0.7393 | -0.5748 | -0.1001 | -0.8794 | 0.0087 | 0.0515 |

**Timing attenuation passed.** For each draw take the largest absolute correlation over the seven lags and the slope, then take the median across draws. H-C gave .08765, below .20, and beat the H-Z value on 24/24 draws, above the required 20. H-Z had median .87941. The order of operations matters. Taking a maximum of column medians would measure something else.

**Contrast alignment failed.** H-C reached r ≥.50 on 0/24 draws versus the required 20. The median was −.005, versus .969 for A-U. The normalized response to sign changes was .081 versus .858 for A-U. A change ratio measures sensitivity, without measuring correctness. [Paired decisions](s44-audit.csv), [full profiles](s44-profile.csv) and [repeatability](s44-repeat.csv) retain the draw-level values.

The result rules out a large linear alignment with these specific timing scores as a necessary explanation of all observed repeatability. It leaves many possible sources, including nonlinear responses to timing, pulse shape, phase and interval context. A separate synthetic intervention varying timing independently of the pulse waveform would help distinguish them. No inference about other WhAM layers, other readouts, unconstrained discovery or natural group structure follows.

## Where does grouping fail?

All counts below are out of 24 draws unless specified. Prefix fit requires the correct geometry and product orientation. Eligibility requires a choice and at least 48 detected future marks. Alignment requires a fit on both segments. Transfer only tests predictive advantage and eligibility. Detection requires alignment and transfer. Each column requires all four views. These are overlapping conditions. Paired columns show A / P.

| Case | Method | Prefix fit | Eligible | Aligned | Transfer | Detection |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Binary | H-C | 0 | 23 / 24 | 0 / 0 | 0 / 0 | 0 / 0 |
| M0 | H-C | 0 | 23 / 24 | 0 / 0 | 0 / 0 | 0 / 0 |
| M2 | H-C | 0 | 23 / 24 | 0 / 0 | 0 / 0 | 0 / 0 |
| Uniform | H-C | 0 | 23 / 24 | 0 / 0 | 0 / 0 | 0 / 0 |
| Binary | H-S | 0 | 23 / 24 | 0 / 0 | 0 / 0 | 0 / 0 |
| M0 | H-S | 0 | 23 / 24 | 0 / 0 | 0 / 0 | 0 / 0 |
| M2 | H-S | 0 | 23 / 24 | 0 / 0 | 0 / 0 | 0 / 0 |
| Uniform | H-S | 0 | 23 / 24 | 0 / 0 | 0 / 0 | 0 / 0 |
| Binary | A-U | 24 | 23 / 24 | 22 / 24 | 22 / 24 | 22 / 24 |
| M0 | A-U | 24 | 23 / 24 | 22 / 24 | 22 / 24 | 22 / 24 |
| M2 | A-U | 24 | 23 / 24 | 22 / 24 | 22 / 24 | 22 / 24 |
| Uniform | A-U | 24 | 23 / 24 | 22 / 24 | 20 / 24 | 20 / 24 |
| Binary | H-Z | 0 | 23 / 24 | 0 / 0 | 0 / 0 | 0 / 0 |
| M0 | H-Z | 0 | 23 / 24 | 0 / 0 | 0 / 0 | 0 / 0 |
| M2 | H-Z | 0 | 23 / 24 | 0 / 0 | 0 / 0 | 0 / 0 |
| Uniform | H-Z | 1 | 23 / 24 | 0 / 0 | 0 / 0 | 0 / 0 |

[Paired successes and disagreements](s44-pairs.csv) compare H-C to each blind alternative on the same draws. [Detector switches](s44-switch.csv) retain the full paired counts. The following table lists every nonempty change of decision when switching A to P. The decision denotes a detection on positives and any transfer on controls.

| Case | Method | A only | P only |
| --- | ---: | ---: | ---: |
| Binary | A-U | 0 | 2 |
| M0 | A-U | 0 | 2 |
| M2 | A-U | 0 | 2 |
| Uniform | A-U | 0 | 4 |
| Flip | H-C | 0 | 1 |
| Flip | H-S | 0 | 1 |

### Timing and marks in the prefix

Count missed events, extra peaks and sign errors across views. Error fractions split matched events by their true sign. Time draws require event F1 ≥.90 in all views. Sign draws require ≥.90 accuracy among matched events in every view. Neither criterion requires a correct partition. Shared WhAM peak errors recur in all three rows by design.

| Case | Method | Events | Missed | Extra | Wrong / matched | Wrong + / true + | Wrong − / true − | Time draws | Sign draws |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Binary | H-C | 6368 | 4 | 8 | 3335 / 6364 | 2004 / 3256 | 1331 / 3108 | 24 | 0 |
| Binary | H-S | 6368 | 4 | 8 | 2951 / 6364 | 1412 / 3256 | 1539 / 3108 | 24 | 0 |
| Binary | A-U | 6368 | 0 | 10 | 0 / 6368 | 0 / 3256 | 0 / 3112 | 24 | 24 |
| Binary | H-Z | 6368 | 4 | 8 | 3180 / 6364 | 1406 / 3256 | 1774 / 3108 | 24 | 0 |
| M0 | H-C | 6368 | 14 | 8 | 3321 / 6354 | 1999 / 3256 | 1322 / 3098 | 24 | 0 |
| M0 | H-S | 6368 | 14 | 8 | 2941 / 6354 | 1366 / 3256 | 1575 / 3098 | 24 | 0 |
| M0 | A-U | 6368 | 0 | 10 | 0 / 6368 | 0 / 3256 | 0 / 3112 | 24 | 24 |
| M0 | H-Z | 6368 | 14 | 8 | 3184 / 6354 | 1406 / 3256 | 1778 / 3098 | 24 | 0 |
| M2 | H-C | 6368 | 8 | 8 | 3352 / 6360 | 2004 / 3256 | 1348 / 3104 | 24 | 0 |
| M2 | H-S | 6368 | 8 | 8 | 2942 / 6360 | 1386 / 3256 | 1556 / 3104 | 24 | 0 |
| M2 | A-U | 6368 | 0 | 10 | 0 / 6368 | 0 / 3256 | 0 / 3112 | 24 | 24 |
| M2 | H-Z | 6368 | 8 | 8 | 3197 / 6360 | 1417 / 3256 | 1780 / 3104 | 24 | 0 |
| Uniform | H-C | 6368 | 25 | 8 | 3345 / 6343 | 2015 / 3256 | 1330 / 3087 | 24 | 0 |
| Uniform | H-S | 6368 | 25 | 8 | 2983 / 6343 | 1420 / 3256 | 1563 / 3087 | 24 | 0 |
| Uniform | A-U | 6368 | 0 | 10 | 94 / 6368 | 0 / 3256 | 94 / 3112 | 24 | 24 |
| Uniform | H-Z | 6368 | 25 | 8 | 3180 / 6343 | 1414 / 3256 | 1766 / 3087 | 24 | 0 |

### Exchange the source of times and signs

H denotes H-C and A denotes A-U. First letter for peaks, second for sign at those peaks. Counts are correct prefix draws in all views. Arrows show draws gained / lost in the indicated direction. These are prefix comparisons only, without changing continuation evaluation.

| Case | HH | HA | AH | AA | HH→HA | HH→AH | AH→AA | HA→AA |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Binary | 0 | 21 | 0 | 24 | 21 / 0 | 0 / 0 | 24 / 0 | 3 / 0 |
| M0 | 0 | 13 | 0 | 24 | 13 / 0 | 0 / 0 | 24 / 0 | 11 / 0 |
| M2 | 0 | 20 | 0 | 24 | 20 / 0 | 0 / 0 | 24 / 0 | 4 / 0 |
| Uniform | 0 | 13 | 0 | 24 | 13 / 0 | 0 / 0 | 24 / 0 | 11 / 0 |

[View counts and errors by magnitude](s44-prefix-summary.csv) split true magnitudes below .30 from the rest. [Paired changes](s44-prefix-pairs.csv) identify the changed draws.

## Controls and continuation

Control counts below use at least one view. Distinguish an abstention from an eligible forecast that failed the likelihood margin.

| Case | Method | A eligible | P eligible | A calls | P calls |
| --- | ---: | ---: | ---: | ---: | ---: |
| Random | H-C | 23 | 24 | 0 | 0 |
| Drift | H-C | 23 | 24 | 0 | 0 |
| Wave | H-C | 23 | 24 | 0 | 0 |
| Spin | H-C | 23 | 24 | 0 | 0 |
| Noise | H-C | 0 | 0 | 0 | 0 |
| Flip | H-C | 23 | 24 | 3 | 4 |
| Random | H-S | 23 | 24 | 0 | 0 |
| Drift | H-S | 23 | 24 | 0 | 0 |
| Wave | H-S | 23 | 24 | 0 | 0 |
| Spin | H-S | 23 | 24 | 0 | 0 |
| Noise | H-S | 0 | 0 | 0 | 0 |
| Flip | H-S | 23 | 24 | 4 | 5 |
| Random | A-U | 23 | 24 | 0 | 0 |
| Drift | A-U | 23 | 24 | 0 | 0 |
| Wave | A-U | 23 | 24 | 0 | 0 |
| Spin | A-U | 23 | 24 | 0 | 0 |
| Noise | A-U | 0 | 0 | 0 | 0 |
| Flip | A-U | 23 | 24 | 0 | 0 |
| Random | H-Z | 23 | 24 | 0 | 0 |
| Drift | H-Z | 23 | 24 | 0 | 0 |
| Wave | H-Z | 23 | 24 | 0 | 0 |
| Spin | H-Z | 23 | 24 | 0 | 0 |
| Noise | H-Z | 0 | 0 | 0 | 0 |
| Flip | H-Z | 23 | 24 | 6 | 6 |

### Rule reversal

[Flip](s44-flip.csv) has a byte-identical Binary prefix and the opposite future product orientation. After the draw count each column counts transferring views or a subset of those views. Wrong rule compares the chosen product sign to the original orientation. Prefix cutoff is the separate in-prefix decision. Twin transfers count corresponding Binary transfers.

| Future | Method | Draws | Views | Wrong rule | Width 3 | Prefix geometry | Prefix fit | Future fit | Prefix cutoff | Twin transfers |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | H-C | 3 | 4 | 4 | 4 | 4 | 0 | 4 | 0 | 0 |
| A | H-S | 4 | 4 | 4 | 4 | 4 | 0 | 4 | 0 | 0 |
| A | A-U | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| A | H-Z | 6 | 9 | 9 | 9 | 9 | 0 | 9 | 0 | 0 |
| P | H-C | 4 | 5 | 5 | 5 | 5 | 0 | 5 | 0 | 0 |
| P | H-S | 5 | 5 | 5 | 5 | 5 | 0 | 5 | 0 | 0 |
| P | A-U | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| P | H-Z | 6 | 9 | 9 | 9 | 9 | 0 | 9 | 0 | 0 |

### Noise alone

Noise peaks and nonempty views refer to the 96 prefix views. Both decisions count draws with a call in any view. The prefix is shared between detectors.

| Future | Method | Noise peaks | Nonempty views | Prefix cutoff draws | Transfer calls |
| --- | ---: | ---: | ---: | ---: | ---: |
| A | H-C | 4 | 4 | 0 | 0 |
| A | H-S | 4 | 4 | 0 | 0 |
| A | A-U | 0 | 0 | 0 | 0 |
| A | H-Z | 4 | 4 | 0 | 0 |
| P | H-C | 4 | 4 | 0 | 0 |
| P | H-S | 4 | 4 | 0 | 0 |
| P | A-U | 0 | 0 | 0 | 0 |
| P | H-Z | 4 | 4 | 0 | 0 |

### Common future measurement

Count each common continuation per draw and view once within a case. Errors are among matches. [Bridge and scored interval](s44-measurement.csv).

| Case | A matched | A missed | A extra | A wrong | P matched | P missed | P extra | P wrong |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Binary | 3110 | 88 | 1 | 0 | 3195 | 3 | 1 | 0 |
| M0 | 3104 | 94 | 1 | 0 | 3195 | 3 | 1 | 0 |
| M2 | 3105 | 93 | 1 | 0 | 3195 | 3 | 1 | 0 |
| Uniform | 3106 | 92 | 1 | 59 | 3195 | 3 | 1 | 11 |
| Random | 3100 | 98 | 1 | 58 | 3195 | 3 | 1 | 13 |
| Drift | 3088 | 110 | 1 | 45 | 3195 | 3 | 1 | 13 |
| Wave | 3100 | 98 | 0 | 42 | 3195 | 3 | 1 | 8 |
| Spin | 3097 | 101 | 1 | 29 | 3195 | 3 | 1 | 0 |
| Noise | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Flip | 3102 | 96 | 1 | 0 | 3195 | 3 | 1 | 0 |

### At the 10 s handoff

Counts across all cases and views. Same center means that the last prefix peak and first continuation peak match the same planted pulse. The final column counts distinct positive draw indices with any such pair. [A](s44-handoff.csv) and [P](s44-known-handoff.csv) provide per-case details.

| Future | Method | Same center | Removed | Distinct removed | Unassigned removed | Same missed | Nearby kept | Positive draws |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | H-C | 52 | 52 | 0 | 0 | 0 | 810 | 3 |
| A | H-S | 52 | 52 | 0 | 0 | 0 | 810 | 3 |
| A | A-U | 52 | 52 | 0 | 0 | 0 | 812 | 3 |
| A | H-Z | 52 | 52 | 0 | 0 | 0 | 810 | 3 |
| P | H-C | 54 | 54 | 0 | 0 | 0 | 808 | 3 |
| P | H-S | 54 | 54 | 0 | 0 | 0 | 808 | 3 |
| P | A-U | 54 | 54 | 0 | 0 | 0 | 810 | 3 |
| P | H-Z | 54 | 54 | 0 | 0 | 0 | 808 | 3 |

## Integrity and stopping

Four engineering encodes preceded the 960 study entries. There were 864 distinct prefix inputs and 96 planned Flip copies, with no other exact aliases. Collection took 506.22 s including checks. The two projection calculations differed by at most 3.11e−14. Replaying 5,520 calibration frames and all 960 native inputs gave maximum full-spectrum discrepancy 1.16e−14 or less and identical timing. Independent scoring checked 3,840 paired blind choices and 240 shared oracle choices with maximum discrepancy below 1.28e−13. All decisions matched. The 1,920 crossed searches, 1,536 positive prefix views, 192 correlation rows and 96 profile rows were checked separately. At handoff the rule removed all same-center repeats and no distinct or unassigned peak pairs. No search expansion, tuning or second panel followed the decisions.

The [original budget](s44-plan.md) was one GPU hour, 60 CPU minutes of analysis and verification and 512 MiB of added files including the extracted verification copy. The [forecast lock](s44-forecast-lock.json) precedes truth generation and the [ledger](s44-ledger.json) binds the outcomes. Digests refer to original bytes in the bundle.

| File | SHA-256 |
| --- | --- |
| s44-calibration.json | `a10d22b1f8b19ac87f50df4648a2116beeb1507e0df0d889f98755893857d292` |
| s44-seal.json | `d55bcaac7ae465b2ef0adb32dc411adf613b7f6df85eeca93e2cf2d218864ed3` |
| s44-tracks.npz | `e524741c9d7c2d8dade5749c9c0d76bd5608361bdb4dda71e03fd13a42572632` |
| s44-proposed.json | `eb3a52ce50affcc3c1209dc0b16a8dc9bc649be2324df4b5f927f810e6a9fd38` |
| s44-forecast-lock.json | `3a2f83d7b64c0e8921e51dbc9073d63cf1403759c26d297bdd8399a73af9df19` |
| s44-ledger.json | `35f084b4d50c624e55604abe0b19a305dbc4b7c3d67125834682f87f605c33e7` |

## Computational replay

Extract the associated bundle without changing line endings. Use Python 3.10.10, NumPy 2.2.6, SciPy 1.15.3 and threadpoolctl 3.6.0. Leave assertions enabled.

```text
python -I -B s44_fit_check.py
python -I -B s44_preflight.py
python -I -B s44_check.py
python -I -B s44_pairs.py
python -I -B s44_diagnostic.py
python -I -B s44_geometry.py
python -I -B s44_verify_geometry.py
python -I -B s44_repeat.py
python -I -B s44_flip.py
python -I -B s44_profile.py
python -I -B s44_audit.py
python -I -B s44_handoff.py
```

The archive contains frozen feature arrays, calibration maps, tracks, choices, forecasts, tables and verification code. It supports recomputing the readout fits and evaluating the decisions from the saved projections. The three S43 files in the archive preserve the original calibration features, pairing metadata and source identity. Recreating synthetic input captures, replaying all native waveforms and checking earlier inventories also needs the prior caches, raw projections and study files. Re-encoding needs the local WhAM installation and weights. These are excluded. The source identities check exact duplicates within the inspected synthetic inventories. They cannot establish absence of overlap with WhAM pretraining for any field materials.

No field recordings or independent assessment material were used. W2 and all prior stops, including W v1.0, stand. Any claim about natural signals still needs a separately coordinated independent evaluation.
