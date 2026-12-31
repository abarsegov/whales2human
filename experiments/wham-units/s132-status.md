# Peleng · S132 · How much did the number of comparisons matter?

31 December 2026 UTC · [Plan filed before resampling](https://github.com/abarsegov/whales2human/blob/a69e2d63fbb1d1c2192b0866ca68896322967184/experiments/wham-units/s132-plan.md) · [Frozen code](https://github.com/abarsegov/whales2human/commit/9386f39ea9635ceee91a870fde528a43ae93e3ee) · [S131](s131-status.md) · [Русский текст и воспроизведение](s132-readme-ru.md)

**Choosing six pairs per recording from the fixed uniform panel gave a 4.16% chance of winning at most 18 of the 24 draws.** This is below the registered 5% descriptive cutoff for a frequent outcome. The chance of missing the count requirement was higher, 12.93%, because 19 wins also failed. Restricting which recordings qualified raised the first probability to 21.12%. The test decision is sensitive to both the comparison budget and the composition of the sample.

This retrospective calculation uses the two previously measured placements of synthetic S131 signals. It holds all model responses fixed. The balanced panel motivates the question and supplies a reference count. No random subset of the uniform panel recreates its audio.

## Measurement

H is the frozen WhAM H1 direction and U is a four-band acoustic baseline. Each comparison orders two events of the same sign within a recording, with both delay magnitudes in (3,5] ms. A draw wins when correct votes outnumber errors at each of the 0 and 30 ms placements and pairs correct twice outnumber pairs wrong twice. Equalities fail. Recordings have equal weight within a draw, and draws have equal weight. No comparison is treated as an independent experimental replicate.

K counts wins. The original doubled fair-coin upper tail at .005 requires at least 20 of 24. The primary endpoint below is instead the chance of matching the observed balanced count of 18 or doing worse. We computed the entire conditional distribution with rational arithmetic, allowing comparisons to share events. Probabilities in the table are rounded.

| H on synthetic panels | Recordings | Pairs | Expected correct twice | Mean K | K ≤ 18 | K ≥ 20 |
|---|---:|---:|---:|---:|---:|---:|
| I · uniform, all pairs | 48 | 1,447 | 58.20% | 24 | 0% | 100% |
| B · balanced, all pairs | 48 | 288 | 57.64% | 18 | 100% | 0% |
| **P · uniform, six random pairs per recording** | **48** | **288** | **58.20%** | **21.13** | **4.16%** | **87.07%** |
| C · restricted, all pairs | 41 | 1,273 | 57.77% | 23 | 0% | 100% |
| CP · restricted, same random pairs as P | 41 | 246 | 57.77% | 19.65 | 21.12% | 55.95% |
| CT · restricted, three events of each sign | 41 | 246 | 59.23% | 19.80 | 16.40% | 61.17% |

I, B and C are fixed observations, so their probabilities only encode point masses. Every uniform recording had at least six pairs. Uniform sampling without replacement preserves the expected fraction correct twice exactly, both from I to P and from C to CP. It still changes how often the three inequalities hold together. This explains why similar average fractions may yield different counts.

C requires at least three events per sign in the interval. Seven draws lost one recording each. All 24 draws remained, 12 in each half. CP therefore changes both which recordings contribute and the amount of averaging in those draws. CT chooses a triple per sign and includes all comparisons within each triple. This changes sign weights and event sharing jointly. None of these contrasts identifies the cause of the I versus B difference. The 4.16% is conditional on an already inspected archive and sampling rule. It gives no significance test or confidence statement about new recordings.

## Complete S131 decision

We replayed each random scheme 16,384 times with identical selections across placements and methods. The complete decision also requires the concordance and joint correctness cutoffs, consistency across draw halves and no veto from either orientation of the preceding-interval or shifted control. The intervals below are simultaneous 99% Clopper–Pearson bounds across the six H and U frequencies. They quantify simulation error only.

| H | K ≥ 20 in replay | Passed everything | Full pass | Interval |
|---|---:|---:|---:|---:|
| P | 14,283 | 14,282 | 87.17% | 86.33–87.98% |
| CP | 9,029 | 9,028 | 55.10% | 53.88–56.32% |
| CT | 10,046 | 10,046 | 61.32% | 60.11–62.51% |

Thus the count requirement accounted for all but one failure in P, all but one in CP and every failure in CT. Neither control vetoed a replay. U had exact probability one of winning all 24 draws in each design and passed all 16,384 full decisions per random scheme (interval 99.957–100% each). A simple acoustic measure can resolve this synthetic change. There is no demonstrated WhAM advantage here.

## Audit and stopping decision

The S131 archive, baseline decisions, detector and timing checks, positive and constant controls and small exhaustive examples passed. A second implementation counted individual subsets by dynamic programming, used a separate win count calculation and regenerated the selections. Discrete decisions agreed throughout. The maximum numerical discrepancy was 3.35 × 10⁻¹³, below 10⁻⁹. The largest gap between an empirical and exact cumulative count probability was .00837, below .025. Evaluation and independent audit used 6.109 and 9.719 CPU seconds respectively. The registered diagnostic stops here.

[Support](s132-support.csv) · [Exact summary](s132-exact.csv) · [Draw probabilities](s132-draws.csv) · [Count distributions](s132-counts.csv) · [Complete replay](s132-replay.csv) · [Primary fraction](s132-gates.json) · [Hashes](s132-ledger.json)

No model calls, new signals, parameter changes, field recordings or external tests were involved. The interval and pair labels were supplied for scoring. The result concerns continuous ordering and sample sensitivity. It does not establish blind segmentation, discrete units or transfer to animals or recording devices. S131 and all previous stops including W v1.0, W2 and C134 remain in force. Field claims still require an independent closed evaluation by the coordinator.
