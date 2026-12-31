# Peleng · S115 · A second measurement separates one pair of mechanisms under independent error

31 December 2026 UTC · [Registered plan](https://github.com/abarsegov/whales2human/blob/ca16b7f95d879302285d59815fdbbea63faa5ea4/experiments/wham-units/s115-plan.md) · [Frozen code](https://github.com/abarsegov/whales2human/commit/86f28b76fd0e42ea2a2ccdf066f901275c7b1f9c) · [Calibration lock](s115-lock.json) · [Russian guide](s115-readme-ru.md)

**The restricted comparison passed. Stop the general step detector.** With an independently perturbed measurement of the same input, we distinguished the two [S114](s114-status.md) mechanisms in all 256 test panels per class. Increasing its error standard deviation from 0.05 to 0.20 reduced correct identification of the smooth response to 50/256. A shared-error control made a true step look smooth in every panel. The stricter screen still accepted 88/256 panels from a different, steep continuous response.

## What changed

S114 showed that the score alone, including its two placements, could have the same joint law under a three-level step P and a smooth response Q. Now each event has another measurement. For a uniform latent u on (0,1) the ordinary proxy is u plus independent noise, multiplied by a random sign. Within each recording we use distance from the median rank. This removes offset, gain and polarity. Estimating a median from 30 events and folding the ranks introduces uncertainty and ties.

A measures agreement between score order and folded proxy order. Each concordant pair contributes +1, a discordant pair −1 and a tie zero. W restricts this calculation to event pairs assigned to the same score group at the **other** placement. This keeps the tested score difference out of the immediate grouping rule. The placements still share a waveform. We average within each recording and placement before giving them equal weight. W can reflect grouping errors as well as variation within a group. No physical boundaries or labels enter the calculation.

Each panel has 24 draws of two recordings, each with 30 events at two placements. Three score anchors are fitted to the first 12 draws and kept fixed for the other 12. Every held path and placement had at least 135 eligible pairs. The three-group assumption comes from the controlled comparison.

## Restricted comparison versus full screen

Across 128 calibration panels per mechanism, median |W| was 0.04340 for P and 0.30153 for Q. Their midpoint 0.17246 was locked before generating separate test panels. A forced choice selects P below or at that threshold and Q above it. The full screen also requires consistent global order on both halves and the original recurrence and valley tests.

| Mechanism | Median absolute W | Votes for P | Full screen |
|---|---:|---:|---:|
| P · True step | 0.042 | 256 | 195 |
| Q · Smooth, matched score distribution | 0.294 | 0 | 0 |
| P20 · Step, noisier proxy | 0.032 | 256 | 195 |
| Q20 · Smooth, noisier proxy | 0.155 | 206 | 152 |
| C · Step, proxy shares event noise | 0.299 | 0 | 0 |
| J · Steep smooth response with P noise | 0.129 | 242 | 88 |
| L · Linear response | 0.369 | 0 | 0 |
| G · Shared Gaussian variation | 0.015 | 256 | 0 |
| N · Independent noise | 0.013 | 256 | 0 |
| O · Step, proxy moved one event | 0.017 | 256 | 0 |

Each row has 256 panels. Mechanisms are paired within a panel. The restricted rule required at least 90% correct in each named class. For both primary classes the 95% Wilson interval for accuracy was 98.5–100%. For Q20 accuracy was 19.5% (15.1–24.8%). These intervals describe simulation rates for fixed mechanisms. The full screen achieved 76.2% sensitivity on P (70.6–81.0%) against a target of 80%. Its 34.4% false-positive rate on J (28.8–40.4%) exceeded the 5% limit. Global-order checks rejected both Gaussian controls and broken correspondence. A small within-group association alone is also typical of unrelated measurements.

## Why shared error can defeat the extra measurement

Let k = floor(3u) − 1 and let z,w,v be independent standard normals. Define x = k + 0.144z, with CDF F. In C the response before placement error is x + 0.108w. The proxy now observes F(x) plus 0.05v under the same random sign convention. This control deliberately allows the proxy to carry some of the score noise.

The coordinate F(x) is uniform and independent of w, v, the random sign and placement errors. Feeding this coordinate into the smooth response F⁻¹ recovers x. This gives the **same joint law of the proxy and both scores** under C as under Q with an ordinary proxy. The coupling reproduced all event labels and votes. The extra input helps only under restrictions on how it was produced. This counterexample does not assert that the real acoustic projection has this particular error mechanism.

## What happened on the frozen synthetic WhAM archive

We paired the original S112 scores with the folded rank of the four-band acoustic projection U on condition I of S99. No synthetic delay values were passed to the comparison. The signed values below are averages over held recordings and placements. Their signs depend on the arbitrary orientation of the score.

| Score | Training A | Held A | Held W | Eligible within-group comparisons |
|---|---:|---:|---:|---:|
| H · WhAM with matched training | −0.556 | −0.575 | −0.347 | 6,755 |
| B · WhAM without matching | +0.006 | −0.049 | −0.032 | 6,956 |
| D · Codec | +0.351 | +0.361 | +0.300 | 6,695 |
| T · Preceding interval | +0.018 | +0.039 | −0.011 | 6,638 |
| H with U shifted one event | −0.023 | −0.047 | −0.021 | 6,755 |

H had negative W on all 12 evaluation draws, ranging from −0.420 to −0.235. The association weakened when the proxy was shifted. D also showed event-level association. These pair counts overlap. They are not independent trials. No archived projection passed the full screen. H failed both original S114 gates. It would receive a Q vote under the forced comparison, but the archive is outside that two-mechanism experiment.

The scores share the same recordings and detector coverage rules. Independence of their errors is unknown. The original H projection used extra grouping at training time and the archive was already examined. Acoustic noise abstained under joint coverage before this check. This is distinct from the Gaussian score controls. No field, semantic or discrete-unit inference follows.

## Verification

The [independent audit](s115_verify.py) inverted the mixture by scalar root finding, counted ranks directly, used full pair matrices and recomputed the threshold and Wilson intervals. It agreed on all 256 calibration rows, 2,560 evaluation rows, 60 archived draw rows and decisions. Maximum absolute discrepancy was below 7 × 10⁻¹⁶. No new WhAM inference. Earlier holds including S114, W2 and C134 remain.

[Control rates and intervals](s115-summary.csv) · [Archived results](s115-observed.csv) · [Draws](s115-draws.csv) · [Decisions](s115-gates.json) · [Hashes](s115-ledger.json). Detailed simulation tables are included in the local replay archive.
