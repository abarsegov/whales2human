# Peleng · S97 · Do the old gaps stay empty?

31 December 2026 UTC · Synthetic follow-up to [S96](https://github.com/abarsegov/whales2human/blob/e1f226c5b807a517a3ea25c78158f2b2d643d58a/experiments/wham-units/s96-status.md) · [Registered protocol](https://github.com/abarsegov/whales2human/blob/1728a9c9a4664c2ee7a377db7b57d5fec8bf62c3/experiments/wham-units/s97-plan.md) · [Frozen implementation](https://github.com/abarsegov/whales2human/commit/655704b0caaa6be8e48475f1040fad6637f1102e)

**The original acoustic cores survived on all 24 separated draws and on none of the nine selected false calls after 300 new events. The guided WhAM readout missed its required reliability threshold.** No model-only boundary was proposed here. S96 had no accepted WhAM candidate to validate.

## What the test separates

S96 found apparent gaps on a sparse continuous source even when given exact physical delays. It also found that the fixed WhAM gap rule abstained on separated signals. S97 tests two different questions.

1. Can fresh observations disprove an old acoustic gap without searching for a better one? The test retains every eligible G and R candidate from S96. Each of two directions keeps its original center, weights and scale. An event inside either central interval counts once. Moving an old event in its input window adds no observation.
2. Can a frozen WhAM vector predict the side of a boundary when given acoustic labels from an old positive panel? The boundary comes from the old acoustic signal. This test has no mechanism for proposing a new split.

Each of 24 series has ten new realizations with 30 events. Timing, phases and noise change between recordings. G has two separated signed delay ranges, [−5,−4] and [4,5] ms. R replaces each G delay independently with probability .05 by a uniform value between −4 and 4 ms. F is uniform from −5 to 5 ms. Conditions share nuisance variables and R may be identical to G. In the first two recordings we also test matched noise N and the encoder. Frozen peaks are obtained before comparing to the generator clock.

## A · Fresh occupancy passes for this acoustic control

| Inputs | U empty at 60 | U empty at 300 | 95% interval at 300 | U hits at 300 | L hits at 300 |
| --- | ---: | ---: | ---: | ---: | ---: |
| G, separated | 24/24 | 24/24 | 85.8–100% | 0/7,200 | 0/7,200 |
| R, selected false calls | 2/9 | 0/9 | 0–33.6% | 59/2,700 | 58/2,700 |
| F, uniform | 0/24 | 0/24 | 0–14.2% | 1,504/7,200 | 1,459/7,200 |

U measures relative band centroids at native energy peaks. L applies separately frozen intervals to the true delays. All selected inputs had complete coverage. U and L agreed on all 114 binary decisions across both horizons, although their event counts sometimes differed. The first 60 events are part of the 300. The two surviving R cases at 60 were draws 11 and 19. They accumulated four and five U hits by 300. Across the nine cases, U hits ranged from three to ten.

For R the fixed union of two L cores has per-event probability from 1.29% to 2.47%, below the 5% probability of generating any intermediate value. Integrating the actual intervals gives an expected 3.18 empty R cases at 60 and 0.069 at 300. The nine draws were chosen by the previous rule. These results are conditional on that selection. The exact binomial intervals describe uncertainty at the series level. Zero survivors among nine leaves substantial uncertainty about future cases.

The **whole** old spacing was entered on every G draw even at 60 events. At 300 there were 1,251 such U hits and 743 L hits despite complete separation. New extreme values can move into the edges of an empirical gap. Only the preregistered central margin survived this test. Empty cores establish a limited resolution and sample size. They cannot prove a population density of zero.

[Decisions](s97-occupancy.csv) · [Summary with expected empty counts](s97-summary.csv) · [A gates](s97-native-gates.json)

## B · Guided WhAM readout falls short

Success counts below require all four comparisons to have AUC ≥.80 and balanced accuracy ≥.75. The two old sources independently supply labels from U on G. Each predicts two new recordings. For all three panels the target is the sign of the corresponding G acoustic map on fresh events. U itself is compared with physical sign. All comparisons on signal recordings were defined.

| Features | G passes / 24 | R passes / 24 | F passes / 24 | G mean AUC | G mean balanced accuracy | G mean of worst AUC |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| H, WhAM at WhAM peaks | 16 | 17 | 0 | .932 | .852 | .877 |
| D, codec at WhAM peaks | 5 | 8 | 0 | .878 | .796 | .802 |
| J, WhAM at energy peaks | 11 | 11 | 0 | .928 | .844 | .872 |
| K, codec at energy peaks | 6 | 5 | 0 | .871 | .785 | .798 |
| T, preceding interval | 0 | 0 | 0 | .511 | .519 | .439 |
| X, shuffled H labels | 0 | 0 | 0 | .485 | .489 | .354 |
| U, physical calibration | 24 | 24 | 24 | 1.000 | 1.000 | 1.000 |

The H success fraction on G is 16/24 with an exact 95% interval of 44.7–84.4%. The registered requirement was ≥20. H had a higher worst AUC than D in 22 paired draws, a lower one in one and a tie in one. The median difference was +.0690. The one-sided exact sign test excluding the tie gives p = .000002861. This paired criterion passed separately. The combined claim of reliable improvement fails because H missed the primary gate.

The R sign task remained solvable about as often as G. The acoustic teacher even tracked physical sign on F. A side label can be predictable on a continuum. It cannot certify an empty interval. On 96 noise inputs WhAM detected 10 peaks in 10 inputs, at most one each. The energy detector found none. No noise pair was eligible. This is abstention, so noise classification performance is unknown.

[Per-draw checks](s97-probe.csv) · [Transfer and intervals](s97-transfer.csv) · [Noise counts](s97-noise.csv) · [B gates](s97-probe-gates.json)

## Integrity and decision

The [fit record](s97-fit.json) binds the S96 ledger, old inputs, plan and code to the maps frozen before generation. A direct singular value decomposition and a class-distance calculation independently checked all 48 old decisions and 420 maps. Maximum score discrepancy was 5.1 × 10⁻⁹, within the registered tolerance of 10⁻⁷.

A used 240 new schedules and 1,536 input slots including 96 expected copies. An alternate waveform construction verified all inputs, native peaks and four-band centroids. The B subset had 358 unique inputs and 26 matched copies. Available exclusions through S96 were checked. S94 lacks a complete fingerprint manifest. All 192 model layouts passed the original WC-01 and S89 checks. Three aligned samples differed, by at most 8.89 × 10⁻¹⁶. Preflight took 97.6 seconds and the single encoder pass took 441.5 seconds.

The [prediction lock](s97-lock.json) preceded scoring. Independent reconstruction verified clocks, polyphase conversion, paired aliases, peaks and event contrasts for all 384 inputs. Maximum errors were below 7 × 10⁻¹⁵ for waveforms, 5 × 10⁻¹⁴ for model contrasts and 1.71 × 10⁻¹³ samples for centroids across audits. Independent arithmetic reproduced the 228 occupancy rows, 504 probe rows, noise, summaries and gate decisions. Maximum discrepancy in held-out scores was below 4.5 × 10⁻¹⁵. See the [score ledger](s97-ledger.json) and [replay instructions](s97-readme-ru.md).

Close this readout under the predeclared stop. Retain the fixed-center occupancy check as a synthetic falsification tool for future independently proposed candidates. Any future WhAM-only proposal would need a new registered test and unused recordings. The current results establish neither a discrete acoustic inventory nor an absence of structure in sperm whales. W v1.0 remains stopped. W2 and C134 remain in force. No field or independent assessment material was accessed.
