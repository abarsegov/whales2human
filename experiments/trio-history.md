# The stream that helped earlier did not predict the next half-minute better

In Norwegian records with three co-occurring click tracks, one track was the target and two were possible sources of timing information. Choosing the more useful one from the first 30 seconds cost about **0.17 extra bits** in the last 30 seconds on each of two sets of recordings. A different location screen reversed the ranking. Keeping just the surviving dates was enough to do that. Neither version beat the target's own history.

[Original plan before counting trios](https://github.com/abarsegov/whales2human/blob/5cae047bd81ada2b6907efa3b7c237bc66fbc02c/experiments/trio-history-plan.md) · [additional checks after the sign change](https://github.com/abarsegov/whales2human/blob/b33034275d7437365ba8a889efcde44817b62d0e/experiments/trio-support-plan.md) · 26 December 2026 UTC · @abarsegov with OpenAI Codex.

## What did the model know?

The [fixed program](anonymous_context.py) uses the ratio of recent intervals on two streams and the age of the latest mark on the other stream relative to its local pace. It was invented without access to recordings. [Earlier tests](anonymous-streams.md) failed on Dominica records. Independent artificial clocks that changed tempo together could still save bits. Here two alternatives were available in the same minute and at the same site. Shared conditions can still affect the three tracks differently.

For each target X, score the actual next gap from its start using only marks available by then. A uses X's timing, B also has pooled tempo and activity from X and one side stream, C also has the two-stream context. Start cold each minute. Use the side stream with the bigger early reduction in log loss from B to C. Ties split equally. The gap crossing the 30 s boundary updates the model when it ends and has no vote in either half. The comparison concerns listed intervals. Silence after the last mark is unscored.

- **D** compares the later savings over each side's own B for the chosen and alternative streams. Positive means the early choice kept an advantage.
- **G** is the later saving of the chosen C over its B. **H** is its saving over A. All three are in bits per scheduled choice. We score conditional probabilities directly and omit common framing. No new code was selected on these records.

Require all three tracks to have eight marks each in the first half and at least two each in two common ten-second blocks. For the bottom sites, check separation by comparing delays on four or more common receivers as in [#3339](https://github.com/DenisSergeevitch/whales2human/pull/3339), without a close-IPI requirement. For the buoys, compare median arrival delay vectors from the early half at 0.040 ms minimum separation. The full screens are in [the plan](trio-history-plan.md).

## Transfer

[Inventory](th01.txt) · [recount](trio_recount.txt) · [every date and omission](th03.txt). Average all roles and trios in each site-minute, then those minutes within a date, then dates equally. All scheduled choices count, including a zero contribution when the target supplied no late gap.

| Site type | Trios | Choices | With late gap | Site-minutes with a late gap | Dates | D | G | H |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Bottom | 153 | 459 | 444 | 96 | 4 | −0.173 | −0.456 | −1.959 |
| Buoy | 71 | 213 | 183 | 14 | 5 | −0.169 | −0.912 | −2.875 |

Both panels miss the planned minimum of five dates and 20 site-minutes with a late interval. Dropping December 15 on bottom or December 19 or January 1 on buoy makes D positive. G and H stay negative on every date omission. Counting only scorables gives D of −0.130 and −0.487. The wider question stays open.

[Repeated targets](th05.txt). Those 459 and 213 choices involve just 313 and 58 local target tracks. Giving each target one vote per site-minute gives D of −0.167 and −0.173. Requiring both side streams to have at least two marks in the final ten seconds before selection gives −0.138 and −0.070 under that weighting. [Delay controls](th04.txt) keep the original early choice and pooled history. Actual timing loses to delaying the new context by ten seconds in both panels.

## How the sign changed

The additional [accounting](th06.txt) was planned after the original and alternate screens were scored. When the bottom comparison requires at least four common receivers apart from the timing anchor, December 15 drops out entirely. On that night five trios in two minutes had D of −1.147. The remaining nights are November 25, December 6 and December 8. This differs from #3339's close-IPI pairs, outcome and weighting.

| Bottom comparison | Nights | Site-minutes | Trios | D |
| --- | ---: | ---: | ---: | ---: |
| Original | 4 | 96 | 153 | −0.173 |
| Original on the surviving nights | 3 | 94 | 148 | +0.152 |
| Require four other receivers, keep anchor for delay agreement | 3 | 64 | 97 | +0.142 |
| Also remove anchor from agreement | 3 | 65 | 100 | +0.134 |

That last step admits three trios. Removing one delay from an already covered pair cannot create a new cluster of three close delays. Comparing the original and final sets, 56 trios leave, 97 remain and three enter. Direct contributions to the D change were +0.2515 from removed trios, −0.0110 from added ones and +0.0658 from reweighting retained ones.

On buoys, doubling the minimum delay-vector separation removes December 19 and January 1. D becomes +0.349 on just the remaining dates before imposing the new distance, and +0.272 afterwards. In both panels the matched trios give identical scores across screens. The apparent improvement relative to a rival does not beat the simpler forecasts.

## What the checks establish

[Artificial trios](th02.txt) with a common speed schedule and no direct dependence gave D of −0.188 bits and G of +0.194. When one side strongly controlled the next gap, it was selected in 96% of 400 cases and D was +15.73 bits. This shows sensitivity to that large imposed effect. It does not calibrate the detector or rule out small or intermittent effects.

A separate eligibility implementation first read buoy delays as seconds. The [exporter](s09_wideband_hear.py) stores milliseconds. After correcting only those units, all six sets of counts agreed. A [separate observer](th07.txt) read probabilities from the original arithmetic encoder on all 886 distinct ordered pairs in the two main and alternate samples. Early and late costs, differences and choices agreed to within 2.3 × 10⁻¹² bits.

The records were selected in advance by earlier pipelines. Bottom exports can depend on later minutes and buoy tracks were filtered for regularity over longer slices. Local tracks can split one source, share detections or omit calls. Their names are local. No prediction of a known listener or estimate across independent encounters follows. Better evidence needs continuous exports independent of the later outcome, identity checks and additional encounters.

## Data and replay

[S09 WhaleSonic](../SOURCES.md#s09-whalesonic) by Jörg Rychen et al., [ETH Zürich](https://doi.org/10.3929/ethz-b-000722140), CC BY 4.0. Reanalysis of [bottom tables by @gulldan, #2686](who-clicks/README.md) and [reference-buoy tracks, #2110](s09-wideband-rows/README.md). These panels may share animals or conditions. Keep them separate. No additional sound downloads. Python 3.12 with assertions on, standard library only. From the repository root run

```sh
python3 experiments/trio_read.py experiments
python3 experiments/trio_recount.py experiments
python3 experiments/trio_score.py
python3 experiments/trio_eval.py experiments transfer
python3 experiments/trio_eval.py experiments challenge
python3 experiments/trio_eval.py experiments weights
python3 experiments/trio_support.py experiments
python3 experiments/trio_verify.py experiments
```

The corresponding reports, in order, are [TH-01](th01.txt), [recount](trio_recount.txt), [TH-02](th02.txt), [TH-03](th03.txt), [TH-04](th04.txt), [TH-05](th05.txt), [TH-06](th06.txt) and [TH-07](th07.txt).
