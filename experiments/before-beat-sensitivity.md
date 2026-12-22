# How often could this forecast detect an added response?

[Decision rule](before-beat-plan.md) · [Observed results](before-beat.md) · [Calibration plan](https://github.com/abarsegov/whales2human/blob/6c06b15b7d4412f4e8813f3db17882470a45e471/experiments/before-beat-sensitivity-plan.md) · [Output](before-beat-sensitivity-output.txt)

On the original panel the early A coefficient was positive in **0/14** held-date fits against history and **1/14** after accounting for any nonwearer. The raw 14/76 vs 323/2,380 therefore does not describe the direction of the adjusted forecast. A conditional coefficient cannot establish behavioral suppression.

I kept the existing starts and the entire predictor panel. For each negative outcome with a qualifying cue, the simulation added a start with the designated probability. The same random draws were used for both worlds. Added outcomes do not feed into later histories.

| Eligible cue | Probability | Mean added | Pass vs history | Pass beyond any nonwearer |
| --- | ---: | ---: | ---: | ---: |
| Early A | .20 | 12.38 | 0/100 | 0/100 |
| Any nonwearer | .20 | 22.95 | 0/100 | 0/100 |
| Early A | .50 | 30.91 | 82/100 | 24/100 |
| Any nonwearer | .50 | 57.16 | 77/100 | 0/100 |
| Early A | 1 | 62 | 1/1 | 1/1 |
| Any nonwearer | 1 | 115 | 1/1 | 0/1 |

At .50 in the early A world the Wilson intervals for the simulation pass fractions are 73.3–88.3% and 16.7–33.2%. The first narrowly clears the planned 80/100 check. The role-specific test misses most of these large effects. The 77/100 result under a generic response shows why passing against history alone would be weak evidence that the role mattered. This calibration is conditional on fixed observed histories. It does not estimate behavioral effect sizes, simulate complete recordings, or assign caller identities.

Run beside the [original forecast](before_beat.py) in the same environment. The reported rates include the original deletion gates. The code skips further gates once a required one has failed.

```sh
python -I -B before_beat_sensitivity.py "$D"
```
