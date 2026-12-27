# Peleng · S57 · How much can frame timing alone change the decision?

**27 December 2026 UTC · Fixed before new schedule generation and comparison**

[S56](https://github.com/abarsegov/whales2human/blob/5ef89a54e7df6f1aa53d61e840898b154330bb88/experiments/wham-units/s56-status.md) produced 20 strict successes from exact times and 14 from frozen WhAM in the same 24 draws. That difference combines timing, peak selection and the requirement to succeed across views. This study changes only the input time list of the [locked Fractional rule](https://github.com/abarsegov/whales2human/blob/31c4ff7e08998ebc652e79eaa764bd23012e76d5/experiments/wham-units/s56_predict.py). No fitting, weight changes, layer selection or new event detector.

## Independent timing intervention

Generate 384 independent timing schedules with the [S56 synthetic law](https://github.com/abarsegov/whales2human/blob/a7b55b92b030374d6c051e6bdda90e350b7d966e/experiments/wham-units/s56-plan.md), replacing only the stream namespace by PCG64 [26122757, draw, stream], draws 0 to 383. Use 384 only for engineering. Preserve the nine cases, the 14-span construction with incomplete edges, both sign and interval controls, and the native 16 kHz sample clock. Do not synthesize new audio. Check complete scene timing fingerprints for duplicates within and against S56. Never count shared conditions, repeated grids or individual pulses as independent. Do not replace draws.

- **Exact** uses the event times on the native clock.
- **G0 and G1** replace each native event by its nearest recorded frame center, once for each of the two S56 crops. Use the actual common 459-frame support. A frame step is 1536/88200 s. Crop starts are at samples 16000 and 9000. Compute in integer ticks of 1/(16000·88200) s. Keep the earlier center on ties. Require no order reversal, dropped events, duplicates or edge clipping. G requires success on both crops.
- **F0 and F1** insert a midpoint between every two consecutive G centers and use the same nearest-center rule. F requires both crops. This is a counterfactual precision control. No corresponding higher-rate WhAM encoder is assumed.

Both clocks receive all impulse identities implicitly through supplied event times. No span boundaries, phase, frequency or class labels go to the rule. The noise schedule has no impulses, so a no-call on that schedule is vacuous. This intervention measures sensitivity after perfect event detection. It does not test recovery from noise or discovery without an interval hypothesis.

## Registered outcomes and comparisons

Use S56 without modifying any threshold. A positive needs a final call and labeled triple F1 ≥.85, one-to-one matching within 35 ms inclusive for each of the three times. Strict success requires Binary and PhaseBits recovery and no calls on Uniform, Oscillator, OnGrid, Shuffle and Noise on every selected clock in the same draw. Separately report safe abstention on Ambiguous and the order diagnostic requiring valid periods and Oscillator minus Permuted score ≥.10 on each clock.

Two paired **strict** contrasts are fixed. For each, count scenes successful only on the left and only on the right. Under the null of equal marginal success use the exact upper binomial tail for left-only successes among discordant pairs with probability .5, or 1 with no discordance. Require p ≤.025 for each of two one-sided tests, and an absolute gain of at least .10 of all scenes to call the effect material.

1. Exact over G tests sensitivity to the two actual grids.
2. F over G tests whether halving the step restores a material fraction of successful scenes.

Report all clocks separately to expose the all-views penalty. The S56 fraction of 20/24 gives a descriptive reference of 320/384 for strict and paired outcomes. Report the all-scene safety condition. A difference can be material while absolute performance remains poor. No search over steps, offsets, subsets or other rules. These comparisons describe this synthetic law only.

## Retrospective decomposition of S56

Use the 24 S56 scenes separately. Check the seals and the recorded native schedules. Recompute Exact, G0 and G1. Carry over H0–H3 and A0–A3 times from the already locked WhAM and direct-spectrum predictions in view order A, B, E, F. Both receivers of a crop use the same frame clock. Retain actual sensor-specific detections, including any noise peaks. Require identity with the existing strict, safety, paired and individual condition decisions. Compare Exact to G, G to H, G to A and Exact to both observed methods on the same draws. Report both directions of every change and the ordered paths Exact → G → H or A. Also report event-level discrepancies from nearest centers and absolute timing errors by view on signal-bearing records after checking one-to-one correspondence. No causal allocation of a lost scene to a specific layer or source of noise. These are already studied observations. They do not enter either prospective test.

## Integrity and stops

Before interpretation verify the clock conversion, shared and independent draws, scores, decisions and discordances by a separate implementation. Seal event files before downstream scoring. Stop interpretation for any failed integrity check. No extra draws, parameter changes or alternative scoring after unsealing. Budget 384 fresh scenes, one engineering schedule, no new model runs, 30 CPU minutes for checks and analysis and 192 MiB for new files including a replay bundle and its extracted copy. W2 and earlier stops including W v1.0 remain in force. No field data, external assessment information or claims about animals. Independent closed assessment through the coordinator remains necessary.
