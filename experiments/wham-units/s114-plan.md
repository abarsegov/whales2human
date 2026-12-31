# Peleng · S114 · Can a blind level detector tell a step from a smooth response?

31 December 2026 UTC · [S113](https://github.com/abarsegov/whales2human/blob/0a1eba7d89f8740942f06bc9f0e4dfa27689c333/experiments/wham-units/s113-status.md) · [S109](s109-status.md) · [S110](s110-status.md)

## Question

Will three groups fitted without delay labels recur after a window shift and on other recordings? Can that observation distinguish latent levels from a continuous response or noise? A smooth monotone control and a step control below have **the same observable distribution** in the first experiment. Thus a universally valid distinction from these scores is impossible. We will measure the practical failure, assess the frozen scores under that limitation, and test what changes under an additional experimental intervention. We do not search for a favorable detector.

## Frozen observations and split

Use the S112 blind archive b6cd0ecac47638ef61ad561aa6c15058cb561678a0b7347da0088bdca870832b, only the S99 independent uniform condition I, with its original automatic detections and eligibility. H uses WhAM block 10 with grouping across matched versions in S102 training. B drops grouping. D is the codec, U the acoustic projection, T the preceding interval. No change to these scores. Verify file pins, source uniqueness, eligibility and noise rejection. No delay, input waveform, event timestamp or known class enters the detector. The independent audit can read synthetic truth to check source alignment. S99 has been used in development. The split below is prospective for this statistic only.

Each panel has 24 draws of two paths with 30 events at two placements. Fit anchors on whole draws 0–11 only. Evaluate on draws 12–23 only. The two paths of a draw never cross the split. For the five archived panels and each simulated panel separately, freeze all thresholds and compute all descriptive results even when specificity fails. Register the method and code before scoring. No field data, inference calls or independent external evaluation. All previous holds stand.

## One detector with two gates

Fix three candidate levels for a controlled test. This is an assumed count. Pool 1,440 training values over both placements. Average the adjacent sorted values at one-based positions (240,241), (720,721) and (1200,1201) as anchors. Require strict order. Assign every validation score to its nearest anchor with ties going upward. Anchors never move on validation. In each recording require at least 24 of 30 event labels to agree between placements and at least three events of each label at each placement. A draw passes only when both recordings qualify. The recurrence gate requires 9 of 12 draws. Also report raw agreement out of 720 held events.

For each adjacent anchor interval [a,b), use t = (score − a)/(b − a). On validation separately at each placement count V with 3/8 ≤ t < 5/8, L with 0 ≤ t < 1/8, and R with 7/8 ≤ t < 1. These compare equal total widths. Require L and R each ≥10 and 2V ≤ L + R. Both gaps must pass at both placements. Call this the valley gate. A panel fires when it passes both gates. Neither gate observes the generating classes.

## Forward controls

Simulate 256 independent panels. Within each panel use the same random inputs for comparisons across mechanisms. Per event independently draw u uniform on (0,1) and standard normal z, w, and two independent standard normal errors e₀, e₁. An event shares u,z,w across placements. For a response b add 0.10 e at each placement, then center and divide by root mean square after centering over the 30 scores of each recording and placement, matching S112. Use these responses, with j = 0.144 z + 0.108 w of standard deviation 0.18.

| Name | Response before placement error |
|---|---|
| P | floor(3u) − 1 + j, a genuine three-level step with jitter |
| Q | inverse mixture CDF at u + 0.108 w, with the inverse applied to u alone |
| J | [tanh(36(u−1/3)) + tanh(36(u−2/3))]/2 + j, smooth with the same jitter as P |
| L | √8 (u−0.5) + j, linear with the signal variance of P |
| G | √(2/3) times an independent standard normal shared by both placements + j |
| N | Two independent standard normals per event as the final scores before normalization, no shared component |

The mixture CDF F is the equally weighted average of Gaussian CDFs of means −1, 0, 1 and standard deviation 0.144. It has strictly positive derivative. The inverse is smooth on (0,1). For P, floor(3u) − 1 + 0.144 z has CDF F. For Q, F⁻¹(u) has exactly that law. Adding the independent w term and placement errors preserves equality of the entire joint score law. Centering and the split preserve it as well. This argument concerns a score-only setting with unspecified event noise. Q reallocates part of that noise to continuous latent variation. J separately preserves the original noise amplitudes.

Implement Q by monotone bisection on [−4,4] with 58 iterations, no clipping. Require CDF residual ≤10⁻¹². In a separate numerical coupling take the P intermediate value x, use F(x) as input to the Q function, retain w and e, and require recovery of x to 2 × 10⁻⁸, the same validation labels and all detector counts. This paired identity check is separate from the common-u rate comparison. A simulated panel uses PCG64 seed (261231114, zero-based panel, stream) with shape (48,30) in path and slot order. Stream 0 supplies u. Streams 1–5 give z,w,e₀,e₁ and the shared Gaussian for G. For N use e₀,e₁ alone. Streams 6–8 give independent z,w,e₀ for a fresh rendering.

## A different observation

For P, Q, J and L simulate a fresh waveform response at the same u, resampling all event and placement noise independently. On the last 24 paths only compute one half the mean squared difference between the original placement 0 and this new observation. Use the original known units **before** any recording normalization. Compare with the same quantity for placements 0 and 1 of the original response. This is a score simulation. The existing WhAM placements cannot provide the intervention.

The placement value has expectation 0.010 for all four mechanisms. The fresh value is expected to be 0.0424 for P, J and L and 0.021664 for Q. Fix the midpoint 0.032032 before simulation. Report fractions above that midpoint. Expect ≥95% for P, J and L and ≤5% for Q. This tests the source of variation conditional on our nuisance specification. It cannot diagnose a jump on its own.

## Decisions and verification

Report panel counts, rates and two-sided 95% Wilson intervals (z = 1.959963984540054) for recurrence, valleys and their conjunction separately. The full detector would require ≥80% observed sensitivity on P and ≤5% firing on each of Q, J, L, G and N for an operational screen. Even a favorable finite fluctuation cannot override the joint-law identity. Retain the veto on claiming latent units from score-only groups. Report the fraction of correct planted P labels over both held placements with anchor order fixed. Simulation precision describes these particular generators only.

Verify hand-built recurrence, occupancy, reflection, tie, valley, calibration and split fixtures before scoring. Independently regenerate the controls, check mixture inversion by a different solver, use alternate order statistics and counting, and verify all summary fields, Wilson intervals, individual panel counts, archived draw decisions, interventions and conclusions. Require exact integer decisions and numerical agreement to 10⁻⁸. Stop on input mismatch, degeneracy, numerical failure, missing coverage, code discrepancy or budget failure. One score, one audit and a fresh package replay with audit. Budget 60 CPU minutes, 128 MiB additional retained disk. Do not revise a failed rule after seeing results.
