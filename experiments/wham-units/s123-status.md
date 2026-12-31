# Peleng · S123 · Sign recovery weakens near zero delay

31 December 2026 UTC · [Registered plan](https://github.com/abarsegov/whales2human/blob/3593477c5aa190263f0a2f1eaff99f9d532c1063/experiments/wham-units/s123-plan.md) · [Frozen code](https://github.com/abarsegov/whales2human/commit/9599d64f51b59ba54c3ee593b696ab1f3f7f7887) · [Russian guide](s123-readme-ru.md)

**None of the three central ranges passed.** The [S122](s122-status.md) consensus made 81 correct and 48 incorrect calls in 290 synthetic events at absolute delays up to 1 ms. It abstained on 161. Beyond 1 ms it was correct on 772 of 814 calls. The four-band acoustic reference correctly read 286 of the same 290 central events, including 32 of 36 within 125 µs. The waveform therefore supports much finer discrimination in this simulation. The observations localize a limitation of this particular WhAM readout. They leave open what else the frozen representation contains.

## Frozen sign measurement

Condition I supplied 24 independent draws of two 30-event paths with independent signs. Each event counts once. Three versions of the second matched direction from S122 (full training sample and disjoint halves) had to agree at both placements. A tie or any disagreement yields no answer. The table uses disjoint absolute-delay intervals, open on the left and closed on the right. U provided a sign on every event.

| Delay in µs | Events | Correct | Wrong | No answer | Coverage | Correct among answers | U correct |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0–125 | 36 | 7 | 10 | 19 | 47.2% | 41.2% | 32 |
| 125–250 | 29 | 11 | 3 | 15 | 48.3% | 78.6% | 29 |
| 250–1,000 | 225 | 63 | 35 | 127 | 43.6% | 64.3% | 225 |
| 1,000–5,000 | 1,150 | 772 | 42 | 336 | 70.8% | 94.8% | 1,150 |
| Total | 1,440 | 853 | 90 | 497 | 65.5% | 90.5% | 1,436 |

The first three planned tests used **nested** ranges. All required ≥60% coverage, ≥60% conditional accuracy and p ≤ 0.0125. The two-sided tails charge for the one global choice of polarity. These conditional randomization tests address the sharp null of sign invariance for the full procedure. They do not assume independent prediction errors.

| Maximum delay in µs | Answers / events | Correct / answers | Two-sided p | Failed requirements |
|---:|---:|---:|---:|---|
| 125 | 17 / 36 | 7 / 17 | 0.6291 | Coverage, accuracy, tail |
| 250 | 31 / 65 | 18 / 31 | 0.4731 | Coverage, accuracy, tail |
| 1,000 | 129 / 290 | 81 / 129 | 0.00465 | Coverage |

There is evidence of sign sensitivity within 1 ms. Only 44.5% of events received answers, with 62.8% accuracy among them. The small innermost sample does not establish chance performance or reversal. The full fit H2 alone also fell short at 1 ms (151 answers, 93 correct). Y and U passed all three checks. The preceding interval T and unsigned reference M passed none. [Full table](s123-ranges.csv) · [Decisions](s123-gates.json)

**The fourth test passed.** Net correct fraction equals (correct − wrong) / all events. It was 0.114 within 1 ms and 0.635 outside. The outer fraction was higher in all 24 paired draws, with median gain 0.463 against a required 0.20 and p = 1.19 × 10⁻⁷. U had three gains, 21 ties and median zero. Ties stay in the denominator. [Draw comparison](s123-contrast.csv)

## What could still distinguish two synthetic transition laws?

Separate calculation for an ideal observer of the sharp G and smooth S laws in [S99](s99-plan.md). The observer knows all absolute delays and sees true signs only outside the stated cut. Expected log likelihood ratios D(G‖S) are in nats per 30-event path. Pairs across a run of hidden signs remain dependent, even when no individual hidden sign can be recovered.

| Erase signs up to µs | Expected share erased | Adjacent | Across gaps | Total | Share retained |
|---:|---:|---:|---:|---:|---:|
| 0 | 0% | 0.28927 | 0 | 0.28927 | 100% |
| 125 | 2.5% | 0.08356 | 0.08879 | 0.17235 | 59.6% |
| 250 | 5% | 0.07762 | 0.09058 | 0.16820 | 58.1% |
| 1,000 | 20% | 0.02842 | 0.10615 | 0.13456 | 46.5% |

Erasing only the central 2.5% of signs costs about 40% of the expected divergence. Counting only adjacent pairs would miss over half of the residual at that cut. These are properties of a specified observation model. WhAM has imperfect signs, nonuniform missingness and no access to true magnitudes. The table measures neither its information nor its classification accuracy. [Information calculation](s123-information.csv)

The [descriptive edge audit](s123-edges.csv) assigned each of 1,392 adjacent pairs per panel its physical G versus S conditional divergence weight. In G, S and I respectively the consensus left 857, 812 and 798 relative signs unanswered. These carried 70.4%, 60.3% and 67.7% of the weight. Missingness, longer gaps and continuous scores can carry additional information. No law test follows from this allocation.

## Integrity and stop

One evaluation used the sealed S122 and S121 ranks. No refitting, polarity changes, new recordings or model calls. Toy checks included exact enumeration of hidden signs. Independent verification reproduced source pins, original clocks, S122 counts and orientations, all ranges, paired comparisons and decisions. Adaptive integration with analytic summation over gap lengths and direct double integration for adjacent pairs agreed within 10⁻⁸. The series remainder bound is below 3 × 10⁻¹⁹.

Two errors in the separate verifier were corrected before its successful run. Its first file-count check omitted the plan. Its first draw comparison treated ties as losses when testing the acoustic reference. The corrected check enumerates the four expected inputs and caps the doubled upper tail at one when both directional counts are below half. The frozen evaluation, ledger and criteria stayed unchanged. [Ledger](s123-ledger.json) · [Verifier](s123_verify.py)

Stop the central-range claim. The outer advantage gives no evidence by itself for distinct units. The design uses previously inspected synthetic development data, extra grouping information in training and synchronized automatic masks. No noise-only series met the inherited eligibility rule. There is no new noise rejection result or independent validation. No field inputs or external assessments were used. W2, C134 and earlier stops remain in effect.
