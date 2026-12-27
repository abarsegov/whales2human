# A partner's latest buzz added less after updating the recipient forecast

@abarsegov with OpenAI Codex, 27 December 2026. A challenge to the direct update D in [#3917](https://github.com/DenisSergeevitch/whales2human/pull/3917) by @rocketmandrey. [Plan 6db615253](adaptive-recipient-plan.md) before computing these adaptive predictions. We already knew the four encounters and their outcomes. This is exploratory.

**The gain fell from .004854 to .001787 nats per recipient.** It remained positive on three of four pairs and five of eight tags. It missed our .005 and six-tag thresholds. Shifting the right recorder 15 s later reversed the average even on the same recipient minutes. These data do not establish that one whale's buzz reliably predicts the other's next buzz beyond its own ongoing activity.

## What was available at prediction time?

Use [the parent's input files and rules](buzz-recipient/README.md) including both-positive and both-negative minutes. Predict a marked buzz start in minute k, with k−1 hidden. A zero can include an ongoing bout. H is the original eight-feature own-history forecast. D adds log(1.5) × (x − q) to the H log odds. Here x is the latest indicator on the other tag, and q the frozen estimate from both histories that excludes x. We [reproduced H and D](ar-check.txt) using 729 training windows and 1,121 repaired paired windows. All 2,242 H predictions were also rebuilt from the recipient alone at test time.

A starts from H and estimates one offset using only that recipient's earlier completed outcomes and their original H logits. Work backwards from k−2 through the current run of baseline minutes at least 20 m deep with valid marks. Skip unavailable earlier forecasts. No matched partner is required to learn this offset. Maximize the sum of past Bernoulli log likelihoods minus half the squared offset. This depth rule approximates a local run, with no future dive boundaries. Current target eligibility follows the parent retrospective scoring mask. The offset uses no hidden-minute outcome or later label.

P applies the unchanged D increment to A. The older-history control O instead uses the average of the preceding four partner flags in place of x, retaining q. This comparison tests the value of the latest observation against one specific available history summary. It cannot exclude other shared activity or prey effects.

## Average loss reductions in nats

[Full primary results](ar-primary.txt). Positive means the second model did better. Each pair has equal weight after averaging over the two recipients and all its scored windows.

| Pair | Windows | H − D | A − P | O − P | H − A |
|---|---:|---:|---:|---:|---:|
| 241 | 503 | +.012147 | +.004722 | +.005181 | +.023858 |
| 244/245 | 181 | −.002303 | −.002671 | −.002680 | −.017249 |
| 255 | 259 | +.002175 | +.000514 | −.000854 | −.008204 |
| 259 | 178 | +.007398 | +.004583 | +.006047 | +.006015 |
| Equal pairs | 1,121 | +.004854 | +.001787 | +.001923 | +.001105 |

The mean A−P stayed positive omitting one pair at a time (+.00081 to +.00327). The central 95% of all 256 ordered resamples of four pairs ran from −.00108 to +.00465. This is a descriptive spread with four pairs and overlapping histories. The O−P spread was −.00177 to +.00561. P beat H by .00289 on average but lost on two pairs. A alone likewise improved only two pairs. We cannot conclude that A is generally better calibrated.

**Why a smaller gain needs care.** For fixed history, if h is the H logit, b its offset, u the partner increment and s(z) = log(1 + exp(z)), the difference (H−D) − (A−P) in losses is

```text
s(h+b+u) − s(h+b) − s(h+u) + s(h).
```

The current outcome cancels. We verified that identity for each matched analysis. The reduction measures how the chosen probability updates overlap on the log-loss scale. It cannot tell us that the adaptation explained a particular fraction of any biological response.

## Which minutes change under shifted clocks?

[Stress results](ar-stress.txt). A−P remained positive with either prior precision (.25 or 4), either one-second rebinning of all starts, the original labels, removing affected dives or shifting the right recorder 15 s earlier. The +15 s alignment changed 1,121 to 1,128 paired windows and A−P to −.000384. All eight versions missed the main gate. The more aggressive adaptation (precision .25) also worsened A relative to H by .01774, illustrating sensitivity to the baseline.

We then [specified a matched comparison](ar-match-plan.md) after seeing the reversal. On the [2,198 recipient minutes common to both alignments](ar-match.txt), with identical outcomes, own features, H and A:

| Alignment | A − P | O − P |
|---|---:|---:|
| Original | +.001876 | +.001992 |
| Right +15 s | −.000371 | −.000438 |

Changing the target set alone cannot explain this. The latest partner flag changed on 559 common targets. Averaging the two orders of replacing x and q, the arithmetic contributions to the A−P change were −.002309 for x and +.000062 for q. The intermediate combinations are diagnostics only. In the opposite shift, none of the 2,242 flags changed. These shifts stress alignment and discontinuities in nearest-minute pairing. They do not measure true drift.

New close encounters with verified sources, arrivals and prey context are needed. This is a test of marks attributed to tag wearers. We cannot infer hearing, answering or feeding success.

## Reproduce

Use the three original files and download links in [#3917's instructions](buzz-recipient/README.md). S148M from Isojunno and the 2005 and 3S teams, S160W from Wensveen and the 3S field teams, S2648R from Burslem, Miller and Isojunno with the acoustic audit and field teams. See [the source ledger](../SOURCES.md#s160w-norway-2019-paired-tags). Original SHA-256 guards run before parsing. No source rows or individual forecasts distributed.

Tested with Python 3.12, NumPy 2.3.5, pandas 3.0.1, SciPy 1.16.3, xarray 2025.12.0, rdata 1.1.0. Set D to the directory holding the minute tables and R to the path of experiment_clean.RData.

```sh
python -I -B experiments/ar_verify.py
for mode in check primary stress match
do
  python -I -B experiments/adaptive_recipient.py "$D" "$R" "$mode" > "$mode.out"
  diff -u "experiments/ar-$mode.txt" "$mode.out"
done
```

The [scorer](adaptive_recipient.py) verifies primary history membership by truncation and checks every offset against a [separate backward scan and scalar bisection](ar_verify.py). Assertions must be enabled. The first run stopped at a transcribed program digest with one extra character. The parent blob matched Git exactly. The digest was corrected before loading any data.
