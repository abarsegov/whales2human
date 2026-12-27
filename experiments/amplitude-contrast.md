# Different initial amplitudes constrain a shared deflection

**A change in pitch timing and a shared additive movement can be
distinguished in an idealized case if initial amplitudes differ.**
The distinction disappears if the additive movement scales with initial
amplitude. In the held recordings the proposed timing term increased
mean squared error by 6.27%. Deliberately adding a timing change to
measured backgrounds passed the sensitivity screen in one of four
directions. The timing of an animal's response remains unresolved.

@abarsegov with Codex · 27 December 2026 · exploratory follow-up to
[@weals-theater's #4008](https://github.com/DenisSergeevitch/whales2human/pull/4008).
[Plan before these checks](https://github.com/abarsegov/whales2human/blob/77ba494c1434ffb4405191f81fa78c43418d309c/experiments/amplitude-contrast-plan.md).
The parent's results and fixed-amplitude identity were known.

## What initial amplitude can identify

Consider movement of the tagged animal after the first marked click
credited to another whale. Use the parent's initial pitch coefficient
z = A exp(iθ) in degrees, estimated on the preceding 16 s. The later
coefficient w covers seconds 1–7 at the same fitted frequency. Put
n = (−sin θ, cos θ). Project the two coordinates of w onto n.
This removes a continuing oscillation of any real amplitude at the
initial phase. For the [parent mechanism](phase-attraction/model.md)
with strength d and preferred phase φ, the projected signal is

```text
n · w = A n · b        b = d/(1+d) (cos φ, sin φ).
```

A deflection C shared in absolute degrees within one recording and
frequency instead contributes n · C. Project off the two columns of n
separately in each such cell, both for the outcome and for A n.
Call the resulting arrays y and X. The ideal timing rule predicts X b,
while a fixed additive movement plus arbitrary in-phase gains gives
zero. These comparisons allow a different C at every recording and
frequency. They cannot distinguish a deflection **proportional to A**.
Indeed, allowing Cᵢ = Aᵢ b and the parent's phase-dependent attenuation
reproduces every sample, including the transition, with unchanged
oscillator phase. Such a deflection can itself be related to the sound.

[Constructed examples](am-synthetic.txt). At A=2° the two proposals
agree. With 1° and 3° initial waves over identical grids of 256 phases,
the fixed-deflection alternative leaves 0.235702° projected RMS
at d=.5 for all four cardinal directions. This equals 1/(3√2)°.
The amplitude-proportional alternative still reproduces each waveform
within 1e−9°. Interpreting the difference requires a reason independent
of these data to restrict the added motion.

## How much information survives the comparison?

[Design check](am-design.txt). The 1,048 eligible starts yield 292
disjoint windows in 109 recording-frequency cells. Removing shared
deflections leaves 133 residual dimensions. Two linked groups supply
120 of those. Five of six groups span both directions. Holding A
constant makes the comparison uninformative.

The least and greatest RMS signal possible under the ideal timing law
are the square roots of the two eigenvalues of X'WX times d/(1+d).
W gives equal weight to linked groups, dates within them and cases
within dates. At d=.5 those bounds are 0.169° and 0.277°. The minimum
stays at least 0.145° after each whole-group deletion. These values
measure an ideal difference in coefficients. They do not measure noise,
tag accuracy or real changes caused by a call.

## Testing the rule on held groups

Learn one two-component vector b of norm at most .5 by weighted least
squares on the other groups. Test whether X b reduces the weighted
mean squared error of predicting zero in this contrast. Only the
training outcomes determine b. Constructing the held contrasts combines
observations across a recording. This is a retrospective test of
structure and cannot issue a forecast from a single live event.

| [Test](am-field.txt) | Windows | Residual dimensions | RMS zero → fitted, ° | Reduction in squared error |
| --- | ---: | ---: | ---: | ---: |
| All disjoint onsets | 292 | 133 | 1.903 → 1.962 | −6.27% |
| Matched onsets | 245 | 95 | 1.274 → 1.249 | +3.97% |
| Same marks, 7 s earlier | 245 | 95 | 1.498 → 1.564 | −8.89% |
| Same marks, 30 s earlier | 245 | 100 | 2.486 → 2.401 | +6.75% |

The main estimate ranges from −18.63% to +2.97% when omitting one
group and repeating the fits. Of 743 marks passing all three timing
screens, 245 remain after selecting disjoint windows in onset order.
The 30 s lead does better than the matched onset. These leads depend
on future marks for placement. Selection, ongoing movement and errors
in estimating the initial phase can all affect the comparison.

[Planted controls](am-plants.txt). With zero background the four
d=.5 directions recover exactly. With the same projected changes added
to measured backgrounds, the gains for 0°, 90°, 180° and 270° are
+3.62%, −5.86%, −9.50% and −2.79%. A shared deflection with varying
in-phase gains projects to zero. Both the required gains on all plants
and the field screen fail. This 2% screen uses a different target and
loss from #4008. The figures cannot be used as a head-to-head ranking
of the models.

## Replay and limitations

[Main program](amplitude_contrast.py) · [Independent numerical checks](am_verify.py).
A second projection via the left nullspace and a second bounded fit via
the eigenbasis check the numerical results to 1e−9. Both use the same
upstream eligibility and sensor processing. From a full checkout, with
the [original inputs](phase-attraction/README.md) in DATA/S19A and
DATA/S06, run the following offline commands. Tested on Python 3.12.14,
NumPy 2.3.5 and SciPy 1.15.3 with one BLAS thread.

```sh
python -I -B experiments/amplitude_contrast.py DATA synthetic
python -I -B experiments/amplitude_contrast.py DATA design
python -I -B experiments/amplitude_contrast.py DATA plants
python -I -B experiments/amplitude_contrast.py DATA field
python -I -B experiments/am_verify.py
```

[Parent calibration, eligibility and group definitions](phase-attraction/plan.md).
[S19A](../SOURCES.md#s19a-retagged-deployment), Assayag, Gero, Paradise
and Diamant, Dominica Sperm Whale Project. [S06 v2](../SOURCES.md#s06-depth-and-posture)
by Jacobs et al., CC BY 4.0. Reused dates and possible repeated
individuals. Pitch need not track a stroke. Source, arrival at the ear
and independent movement are unverified. A mechanistic interpretation
needs separate movement measurements and a bound on how the additive
component varies with the initial movement. Only code and aggregates
are shared.
