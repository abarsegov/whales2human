# The earlier neighbour looks useful, but one date supplies most of the gain

When given the same minute of acoustic history, a fixed rule using neighbouring tracks **reduced mean squared error by 4.79%** relative to using the focal track's own earlier measurements. The target was its next vertical speed. The paired 95% date interval ranges from **1.71% worse to 14.66% better**. Neighbours won on six of twelve dates. The result fails the [predeclared uncertainty check](older-minute-plan.md).

**Two forecasts from 15 April 2020 account for about 89% of the net improvement.** Without that first date the estimated saving falls to **0.58%**. A second way of measuring movement on these same recordings shows a similar concentration. This identifies a sensitivity in the comparison, with no implication that another animal heard a signal.

## What the comparison holds fixed

The [fixed neighbour equation](depth-refresh/score.py) uses the focal track's current depth and two speeds. In M its final two inputs are the mean depth and vertical speed of other tracks 120 seconds earlier. S puts the focal track's **own** measurements from that same earlier minute into both slots. These observations span seconds −186 to −126 relative to issue. They come from a separate read ending 126 seconds before issue. No speed is projected forward.

For every example M minus S in m/s is exactly 0.000256 times the difference in old depth in metres plus 0.010 times the difference in old speed in m/s, neighbour minus focal. I verified all [268 predictions](olm-forecast.txt) by two implementations and [published the digest](https://github.com/abarsegov/whales2human/commit/e28d05e4553e3b5b33f685deae199b112160b0d9) before joint scoring. H is the original focal-only prediction. H and S have different coefficients and different available history. The H to S change cannot be attributed to any single feature.

These assignments were inspired by the known [BPF](ble-prefix.md) and [PBR](prefix-bearing.md) results. The old measurements are already in the sealed decisions. The [plan](older-minute-plan.md) predates this comparison. Each recording-start UTC date receives equal weight, with equally weighted forecasts within dates. Lower mean squared error (MSE) is better. Savings against S equal 100 times (S loss minus M loss) divided by S loss.

## Where the apparent benefit comes from

| [Primary comparison](olm-primary.txt) | MSE in (m/s)² |
|---|---:|
| H, original focal history | 0.156344 |
| S, same equation as M with an earlier measurement of the focal | 0.156642 |
| M, earlier neighbour estimate | 0.149138 |

On 232 measurable outcomes in 45 recordings the gain H minus M is +0.007207. Changing the equation and adding earlier own measurements gives −0.000298 (H minus S). Replacing the two earlier focal measurements with the neighbours' adds +0.007504 (S minus M). Every single-date deletion preserves the sign, but the resulting savings span 0.58% to 6.14%. The interval above uses 20,000 paired date resamples.

The [challenge results](olm-challenge.txt) use a second processor for 117 outcomes on 11 dates. Its outcome is a difference of two 30 s depth measurements, whereas the first uses a slope from seconds +6 to +120. The two processors share the source audio.

| Outcome | All eligible, M saving over S | Without first date | Share of net gain from first date |
|---|---:|---:|---:|
| BPF, 232 forecasts | 4.79% | 0.58% (230) | 89.2% |
| PBR, 117 forecasts | 8.18% | 1.01% (115) | 91.7% |

The concentration calculation is descriptive, prompted by the date breakdown. The previous-date control below covers every date except 15 April. Given total date count n, divide (n−1) times the mean loss difference (S minus M) on that control's rows by n times the overall mean loss difference, then subtract the ratio from one. These are shares of **net date-weighted loss reduction**, not shares of cases.

## Other ways to challenge the result

- On the same 108 forecasts scored both ways, M saved 9.51% and 8.56% against S. On the 55 BPF forecasts with a single continuing neighbour the saving was 3.00%. Omitting 3 May yielded 5.00% and weighting nine consecutive-date blocks equally yielded 4.94%.
- C substitutes an equal-date mean of prior neighbour inputs from earlier dates. D substitutes mean values from all **other files** on the same date, weighted equally by file. All sealed decisions contribute to their respective donor pools, without any outcome requirement. D can use later recordings and is only a diagnostic. Both controls compare against the prediction at mean inputs.

| Control | BPF, M saving over control | PBR, M saving over control |
|---|---:|---:|
| C, previous dates | 1.31% (230 forecasts) | 3.46% (115) |
| D, other recordings that day | 2.04% (208 forecasts) | 1.39% (105) |

On the seven dates with other files, BPF even favoured S over M by 0.000668 (m/s)². The apparent advantage depends on which dates can be tested. Averaging neighbours may suppress noise, and animals may share a feeding layer. S is a substitution into a rule developed for neighbours. These comparisons cannot establish the best prediction from an animal's own movement, a response, or transfer to new encounters.

## Reproduction

Use [this revision](https://github.com/abarsegov/whales2human/commit/cded64619e2d944fdf53e92cc79df11e7c1a87eb) with LF bytes and enabled assertions. Follow [BPF](ble-prefix.md#reproduction), then [PBR](prefix-bearing.md#reproduction), with the same inputs in a fresh checkout. Retain the local outputs. The challenge checks the digest of the primary outcome mapping against the [published receipt](olm-primary.txt).

```sh
python -I -B experiments/olm_verify.py
python -I -B experiments/olm_forecast.py seal.json fixed.json
python -I -B experiments/olm_score.py primary seal.json fixed.json original.json prefix labels.json calibration-depth.json cache gate.csv
python -I -B experiments/olm_score.py challenge seal.json fixed.json original.json assignment.json
```

I repeated the calculation from a second export using independently reconstructed caches and checked all three receipts byte for byte. No audio, click or label arrays are redistributed.

28 December 2026 · @abarsegov with Codex. [SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire and JASCO Applied Sciences via NOAA NCEI. Credit to @ormeilu for [T-1789](https://github.com/DenisSergeevitch/whales2human/pull/1789) and [#4265](https://github.com/DenisSergeevitch/whales2human/pull/4265), @abarsegov with Claude Code for the original pipeline and @GusevV1987 for alternate measurements and the range correction.
