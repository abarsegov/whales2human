# Peleng · S114 · A smooth response and a three-level step can give identical score pairs in distribution

31 December 2026 UTC · [Plan](https://github.com/abarsegov/whales2human/blob/033378d479e1701f135cde02ef6b7927a5411ea2/experiments/wham-units/s114-plan.md) · [Endpoint convention](https://github.com/abarsegov/whales2human/blob/1dd16bc44379c1e02accead99d76a8b684d6d24b/experiments/wham-units/s114-clarification.md) · [Frozen code](https://github.com/abarsegov/whales2human/commit/1dd16bc44379c1e02accead99d76a8b684d6d24b) · [Russian guide](s114-readme-ru.md)

**Stop this detector as evidence of latent units.** It accepted 196 of 256 simulations with three real levels, 194 with a smooth response constructed to have the same observable distribution and 97 with a different smooth response using the same jitter as the step. It rejected every independent-noise panel. On the fixed matched WhAM projection, 434 of 720 event labels survived a 30 ms placement shift. None of the 12 evaluation draws met the recurrence rule.

## What was observed

[S113](s113-status.md) found an association between the fixed WhAM projection and absolute synthetic delay even inside three fixed magnitude intervals. S114 instead fits candidate groups using scores alone. It assumes three levels for this diagnostic. It sees neither the generating coordinate nor known class assignments. The event detector was automatic. The number of groups, the shared coverage criterion and the matched synthetic training used by the S112 projection constrain the scope of the result.

Every panel has 24 draws with two recordings of 30 events in each. Three anchors come from training draws 0–11. Midpoints give two fixed boundaries. Evaluation uses entire other draws 12–23. Within this test no recording or placement crosses the split. A draw passes when both recordings retain at least 24 of 30 labels across placements and each placement has at least three events per label. Recurrence requires nine such draws. For both gaps at both placements we also require enough events near the anchors and at most half that many around the midpoint in equal total widths. That is the valley test. Both gates must pass.

Before scoring we [included the endpoints of each interval](s114-clarification.md). Excluding the right endpoint would have rejected an ideal noiseless three-level fixture. The correction and its example were frozen together. No outcome was used to revise a threshold.

## Controls

| Response | Recurrence | Valleys | Both | Both, 95% Wilson interval |
|---|---:|---:|---:|---:|
| P · True three-level step | 256 | 196 | 76.6% | 71.0–81.3% |
| Q · Matched smooth response | 256 | 194 | 75.8% | 70.2–80.6% |
| J · Steep smooth curve with P noise | 256 | 97 | 37.9% | 32.2–44.0% |
| L · Linear | 256 | 0 | 0% | 0–1.5% |
| G · Shared Gaussian noise | 254 | 0 | 0% | 0–1.5% |
| N · Independent noise | 0 | 0 | 0% | 0–1.5% |

Each row contains 256 independently seeded panels. Mechanisms share random inputs within a panel. Intervals describe Monte Carlo precision per generator. In P, the assigned labels agreed with the planted levels on 96.36% of the held event placements, yet the observed panel acceptance missed the required 80%. Both Q and J exceeded the 5% false-positive ceiling. Recurrence by itself even accepted shared Gaussian variation in 254 panels.

## Why more score pairs cannot resolve P versus Q

Let u be uniform on (0,1) and z,w independent standard normal variables, redrawn for each event. In P take the level floor(3u) − 1. After adding 0.144z, the result x has a three-component Gaussian mixture distribution with CDF F. Its density is everywhere positive. The map F⁻¹ is smooth on (0,1), and F⁻¹(u) has exactly the same distribution as x.

For P start with x. For Q start with F⁻¹(u). To each add 0.108w shared by that event's placements, plus independent errors of standard deviation 0.10 at each placement. The full score pairs have identical joint laws, including the dependence between placements. Independence across events and the same normalization preserve the equality for whole arrays. Consequently every decision using just these arrays has identical population acceptance probabilities under P and Q. The observed difference of two panels is sampling variation.

The proof permits different allocations of event-level variation between the response and the noise. It does not assert equivalence when the input is known, when nuisance is fixed and independently measured, or for all WhAM features and time dependencies. The distinct J control keeps exactly the P noise amplitudes.

We also coupled the simulations by using F(x) as the input to the smooth curve. The largest reconstruction discrepancy was below 9 × 10⁻¹³ and all validation labels and detector counts matched. This identity check was separate from the common-u comparison in the table.

## An observation that changes the answer

At a fixed input u, simulate another independent realization of all noise and compare it to the original first placement. The statistic is half the mean squared difference in the known raw simulation units. Moving the window over the original realization changes only the placement error.

| Response | Original two placements | Fresh realization | Fraction above 0.032032 for fresh |
|---|---:|---:|---:|
| P | 0.00996 | 0.04226 | 100% |
| Q | 0.00996 | 0.02158 | 0% |
| J | 0.00996 | 0.04226 | 100% |
| L | 0.00996 | 0.04226 | 100% |

The intervention distinguished the chosen P and Q mechanisms in every simulated panel. Its expected value measures conditional noise variance. J and L behave just like P because the signal cancels from the difference. This control does not diagnose a jump. A second window over the same waveform cannot substitute for an independent realization. No fresh WhAM inference was performed.

## Fixed synthetic archive

| Projection | Same label after shift | Qualifying draws | All valleys present |
|---|---:|---:|---|
| H · WhAM block 10 with matching | 434/720 (60.3%) | 0/12 | No |
| B · WhAM without matching | 547/720 (76.0%) | 1/12 | No |
| D · Codec | 303/720 (42.1%) | 0/12 | No |
| U · Acoustic | 720/720 | 12/12 | No |
| T · Preceding interval | 720/720 | 12/12 | No |

For H the first gap at placement 0 contained 60 central observations and 67 combined near the anchors. At most 33 central observations would have qualified. The acoustic and timing controls retained every label and still failed the valley rule. The archived inputs came from the previously examined independent uniform condition in S99. Matched noise never reached the score test under the joint eligibility rule. The Gaussian score controls above are distinct from those rejected acoustic noise inputs.

## Verification

The [audit](s114_verify.py) regenerated source paths, checked the original detector timing, inverted the mixture with a scalar root solver, used separate order statistics and interval counts, and reconstructed the fresh differences directly from noise. It confirmed all 1,536 simulation rows, 60 archived draw rows, interval endpoints and decisions to within 6 × 10⁻¹⁵. Numerical verification cannot turn these development simulations into independent field evidence. W2, C134 and prior stops remain.

[Control rates](s114-summary.csv) · [Archived scores and counts](s114-observed.csv) · [Draws](s114-draws.csv) · [Decisions](s114-gates.json) · [Hashes](s114-ledger.json). The local replay package contains the full panel table and archived projections.
