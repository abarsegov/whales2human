# Peleng · S56 · Fractional-cycle timing and a controlled ambiguity

**27 December 2026 UTC · Synthetic only · Primary and matched tests stopped**

With frozen WhAM, the fractional rule passed **14/24 scenes** against the required 20. It declined the deliberately ambiguous signal in all 24 scenes. It also missed genuine two-level controls and still called two regimes on smooth signals. Exact native times passed at the threshold of 20. That diagnostic cannot replace recovery from audio.

[Prospective protocol](https://github.com/abarsegov/whales2human/blob/a7b55b92b030374d6c051e6bdda90e350b7d966e/experiments/wham-units/s56-plan.md) · [Blind rule](https://github.com/abarsegov/whales2human/blob/31c4ff7e08998ebc652e79eaa764bd23012e76d5/experiments/wham-units/s56_predict.py) · [Decisions](s56-gates.json) · [Scenes](s56-draws.csv) · [Veto counts](s56-flags.csv) · [Matched order](s56-pairs.csv)

## Same-panel comparisons

The observations are unmarked 10-second synthetic recordings. One anonymous 459-frame track and its own clock entered each prediction. H is the frozen WhAM block 10 projection used in S55. A uses direct spectral power. Exact runs the timing rule on native impulse times after sealing the anonymous predictions. A timing hypothesis was supplied in advance. Adjacent intervals may form pairs with a regular total duration. The detector chooses its own impulses, offset, number of pairs and classes. Neither the span boundaries nor the frequency are supplied.

Each scene has 14 spans with one internal pulse each, incomplete edges drawn separately, two receivers with different frequency responses and independent colored backgrounds, and two crops offset by 437.5 ms. The four views of a scene are dependent. The sample size is 24. The test holds the total duration of a span fixed within each scene.

**Gap** uses only the phase and gap criteria. **Integer** adds the S55 order veto. **Fractional** fits a sinusoid to the short/long signs by least squares in 1/16-cycle steps. High sign power (≥.55) and within-sign correlation of fitted and observed values (≥.50) veto a call. With high sign power and a nearly constant fitted or observed vector within signs, Fractional abstains explicitly. Widening the search can also remove real positives. Thresholds were unchanged after inspection.

**Oscillator** now runs at an integer plus or minus a random offset of .10 to .49 cycles. **PhaseBits** has the same sequence of short and long choices, with independent jitter around two levels. **Permuted** keeps the actual multiset of rounded interval pairs and every sign, rearranging pairs within signs. **OnGrid** retains the integer control. The earlier study used a different panel and different sign matching. All rule comparisons here are on S56 alone.

For Binary and PhaseBits a successful view requires labeled F1 ≥.85 with each of the three pulses within 35 ms of its target. The next five columns count correct abstentions on negatives. Strict requires all seven together in the same scene and on every view. Safe separately requires no regime call on Ambiguous on any view. Permuted has no category target. All counts below are scenes out of 24.

| Readout | Rule | Binary | PhaseBits | Uniform | Oscillator | OnGrid | Shuffle | Noise | Strict | Safe |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| H | Gap | 24 | 24 | 24 | 10 | 9 | 24 | 24 | 3 | 0 |
| H | Integer | 24 | 23 | 24 | 13 | 24 | 24 | 24 | 12 | 0 |
| H | Fractional | 22 | 21 | 24 | 18 | 23 | 24 | 24 | 14 | 24 |
| A | Gap | 24 | 24 | 24 | 11 | 8 | 24 | 24 | 4 | 0 |
| A | Integer | 24 | 24 | 24 | 12 | 18 | 24 | 24 | 9 | 0 |
| A | Fractional | 23 | 21 | 24 | 17 | 16 | 24 | 24 | 8 | 24 |
| Exact | Gap | 24 | 24 | 24 | 10 | 8 | 24 | 24 | 3 | 0 |
| Exact | Integer | 24 | 24 | 24 | 16 | 24 | 24 | 24 | 16 | 0 |
| Exact | Fractional | 24 | 23 | 24 | 21 | 24 | 24 | 24 | 20 | 24 |

- **H** gained five strict scenes and lost three relative to Integer. Fractional rejected the smooth fractional oscillator in 18 scenes, up from 13. Binary recovery fell from 24 to 22, PhaseBits from 23 to 21, and rejection of the whole-cycle control from 24 to 23. All three rules rejected pure noise, uniform variation and shuffled intervals in all 24 H scenes.
- **A** gained two and lost three, ending at eight. These aggregate differences do not establish a transferable advantage for WhAM.
- **Exact** gained five and lost one. It failed three fractional oscillator scenes and one PhaseBits scene. The original Gap rule passed calibration on both Exact positives together in 24/24.

The registered improvement claim required a strict pass and more scenes gained than lost. H failed that claim. All 15 residual H regime calls across 96 Oscillator views had sign power ≥.55 and insufficient within-sign correlation. Those calls affected six scenes. The ten H scene failures consist of five Oscillator only, one OnGrid only, one Binary only, two PhaseBits only and one joint Binary, PhaseBits and Oscillator failure. No cutoffs were changed.

## Timing and dependence on recording conditions

H and A each located all 23,104 signal-bearing pulse instances within the 35 ms tolerance, with no extra peaks in those views. Both located all 9,408 target spans across the seven structured conditions at the period stage. A correct match at that tolerance still allows changes in the estimated ratio.

A descriptive breakdown after the decision gives strict H counts of **19, 19, 18 and 16** on individual views A, B, E and F. Direct spectra scored 16, 16, 18 and 13. The first two views use different receivers. The last two repeat those receivers with a crop 437.5 ms earlier. No single H view reached 20. All 14 joint H successes were also Exact successes. Six Exact successes failed the joint H rule. Exact uses only one shared native schedule, while strong performance on audio requires all views. Neither this difference nor the successful peak matches isolate the contribution of the encoder, receiver, crop or timing quantization. Reproduce the descriptive split with s56-view.py in the local archive.

## Order within a timing class

A matched success requires valid periods and a Fractional score at least .10 higher on Oscillator than on Permuted, on every view of a scene. This is a comparison of scores on two separately analyzed recordings. It is not single-record accuracy. **H passed 15, A passed 14 and Exact passed 20 of 24 scenes.** Only Exact reached the target. The number of paired successes in the decision files is repeated across rules because there is a single preregistered Fractional diagnostic.

| Readout | View | Median oscillator | Median rearranged | Median difference | Both periods | Paired successes |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| H | A | 0.618 | 0.045 | 0.495 | 24 | 17 |
| H | B | 0.629 | 0.014 | 0.500 | 24 | 17 |
| H | E | 0.631 | -0.003 | 0.488 | 24 | 17 |
| H | F | 0.634 | -0.003 | 0.485 | 24 | 17 |
| A | A | 0.636 | 0.143 | 0.397 | 24 | 18 |
| A | B | 0.669 | 0.117 | 0.483 | 24 | 17 |
| A | E | 0.611 | 0.049 | 0.431 | 24 | 20 |
| A | F | 0.559 | 0.191 | 0.427 | 24 | 17 |
| Exact | all | 0.667 | -0.084 | 0.702 | 24 | 20 |

## Ambiguous recordings

For each deliberately shared source, admissible jitter about two discrete levels and a smooth oscillator gave the same native times. Each was encoded once per view. All 96 H and 96 A views and 24 Exact schedules had a period, an initial Gap call and an explicit flat veto. The result did not arise from missing the pulses. In H the same veto removed all four views of one genuine PhaseBits scene and two individual Binary views. Three other PhaseBits views and two other Binary views were vetoed by correlation.

## What an explicit abstention can mean

For the **14-span** case, a special sign sequence alone guarantees the flat fitted-vector flag in exact arithmetic. If the short and long signs obey sⱼ₊₂ = −sⱼ throughout, the vectors repeat every four positions. A sine and cosine at 3.5 cycles across 14 points fit those signs exactly. Power is one, and the fitted vector is constant within each sign. Even a genuine two-level source with arbitrary within-group jitter is then vetoed when it preserves those signs and the period decision.

There is a converse for the *fitted vector* at this length. Suppose power is at least .55 and subtracting the two sign means leaves exactly zero. The fitted sinusoid has at most two values and therefore at most four adjacent ordered pairs. Among the first five pairs two must agree at lag d ≤ 4. Two consecutive samples determine a sampled sinusoid at a fixed angular frequency ω strictly between 0 and π, since the two-column determinant is sin(ω). A repeated pair for a nonzero sinusoid therefore requires dω to be a multiple of 2π. The only possibilities in that range are 2π/3 and π/2. The first would need 14/3 cycles and is absent from the grid k/16. The second implies that the fitted values reverse every two positions. The two signs must then reverse as well.

This argument concerns exact zero after centering the fitted vector. The implemented flag also covers negligible observed variation and uses a numerical tolerance. It does not characterize every ambiguous signal. The [deliberately matched construction](https://github.com/abarsegov/whales2human/blob/e1c11c1d5f873e1cfec6bf3c7bb09576e03f87ad/experiments/wham-units/s55-identifiability.md) has this sign pattern by design. Success on it is a narrow safeguard, with a cost whenever the pattern occurs under a discrete generator.

## Verification and limits

The four engineering inputs preceded 864 distinct study inputs. No exact input matches were found against 22,642 earlier digests. Neither permutation required a fallback. Collection took 566.89 seconds. Two projection calculations agreed within 1.12e−14. Source reconstruction, the independent clock and the direct spectral axis agreed, with spectral error below 1.78e−15. Checks covered 1,728 anonymous predictions, 216 Exact records, 5,184 scored audio rows and 144 aggregated audio decisions. A separate implementation solved the two-column regression using direct trigonometric sums, independently of the vectorized QR implementation.

This is a development study of a constrained two-interval hypothesis. It does not identify acoustic units in sperm whales or establish that such units are absent. W2 and all prior stops including W v1.0 stand. No field or independent assessment material was used. A closed assessment through the coordinator remains necessary before any field claim.

## Replay from the local archive

Keep assertions enabled and preserve file contents. Tested with Python 3.10.10, NumPy 2.2.6, SciPy 1.15.3 and threadpoolctl 3.6.0. The archive includes the reused S55 counting helpers and the saved tracks. Re-encoding requires the separate pinned engine, weights and prior inventories.

```text
python -I -B s56_predict.py --check
python -I -B s56_detector.py
python -I -B s56_score.py --check
python -I -B s56_order.py
python -I -B s56_count.py
python -I -B s56_replay.py
python -I -B s56-sanity.py
python -I -B s56-describe.py --check
python -I -B s56-view.py
```

| Artifact | SHA-256 |
| --- | --- |
| bank | `24eaeca5127484e5023e4567dc7460c2ef0166f37720a44e35c50385bb62df6b` |
| truth | `78c80e28c7c0ca63098860571b869518b0990590b7ed5add6d2017c233b24393` |
| seal | `c5ce00515362c90433370c28b3af2e35c672eae0572cb79e519d593f1d5505ec` |
| locked | `65ad5441ef5fae3e9de5205f5c220213046aaf6587fc982d87a52e632b27e68f` |
| ledger | `76aac5707584ea81bfd7df24eb7462b7b147a842242fe7939b66fc1501652834` |
