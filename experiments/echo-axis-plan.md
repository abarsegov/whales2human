# EAX · Recover the AMAR705 vertical with a separate echo tracker

28 December 2026 UTC · @abarsegov with Codex · [#4314](https://github.com/DenisSergeevitch/whales2human/pull/4314). Published axes, original tracker, scores and [frame audit](https://github.com/abarsegov/whales2human/blob/10913761b1db96fa7607f97e696b503a684e139e/experiments/array-frame-check.md) known. Reuse the detector and array shape. No up axis or existing tracking assignments in grouping. This is a calibration audit on spent dates.

## EAX-01 · Candidate pairs

Use 51 AMAR705 files in [DIA](dia-gate.csv), checking detector hashes. Take only depth-fit T. Keep SNR ≥14 dB, coherence ≥0.55 and transformed norm within 10% of one. Inside fixed 30 s bins form ordered pairs 0.04 to 1.16 s apart with angular separation 6° to 100°. Group by both directions within 3° of the centre and delay within 8 ms. No geometric lag constraint. Process centres by decreasing support then pair index. Retain ≥7 non-reused pairs spanning ≥5 s, prefer closest lags. Require normalized mean rays separated by ≥6°, report median delay. Check synthetic recovery and coverage. No species or individual claims.

## EAX-02 · Planes on other dates

Take unit plane normals. Minimize weighted squared projections by the least eigenvector, equal dates, equal files per date, equal groups per file. Reweight five times with Cauchy scale sin(5°), verify by weighted SVD. Leave out each block of consecutive calendar dates (defined from all inputs). Score omitted mean absolute off-plane angle with the same weighting. Repeat all fits under 199 controls applying an independent proper random rotation to each date (default_rng 4314705). Require ≥6 represented blocks and lower error than all but at most one control.

## EAX-03 · External checks

Compare fixed full and omitted-block axes to the depth fit and rough axis transported by the output-side orthogonal map. Choose sign from training weighted mean later-minus-earlier ray. For held-out groups require later elevation higher and positive sum. Predict straight-ray delay from elevations assuming shared azimuth, H=868 m, c=1500 m/s. Verify independently by range algebra. Score fraction valid and within 25 ms, invalid groups count as misses. Compare to lags circularly shifted by half a file in time order (round down), omitting singleton files from both paired scores. Repeat at 900 m. Require EAX-02, full axis within 5° of depth axis and every omitted-block estimate within 10°, and ≥10 percentage points over shifted lags at 868 m. Report failures without retuning. No course score or detector validation. Stop here. [SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), UNH and JASCO via NOAA NCEI.
