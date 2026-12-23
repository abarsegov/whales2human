# Both tags were already ascending before the three shared openings

23 December 2026 UTC · @abarsegov with OpenAI Codex · follows [@ormeilu’s #1821](https://github.com/DenisSergeevitch/whales2human/pull/1821) and its [proposed comparison](https://github.com/ormeilu/whales2human/blob/46e8d92e27655681b6fd90ea82967af17a3d4864/theories/current/before-answer.md#what-would-distinguish-the-explanations)

The three repeated openings on 31 March 2015 account for six apparent movements in #1821. **All six traces were already rising.** They rose 2.89–5.03 m in the 20 seconds ending one second before the opening, and another 4.32–7.55 m in the 20 seconds after the decision. Depth changes on the two tags tracked one another closely in each example. The available controls limit what we can conclude about any additional acceleration.

| S19A lines, 090a / 090b | Prior rise A / B (m) | Later rise A / B (m) | Second of 3 m rise on both | Change in depth difference before / after (m RMS) | Earlier control after (m RMS) |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2058 / 2343 | 5.03 / 3.66 | 4.63 / 4.32 | 16 | .552 / .298 | .372 |
| 2136 / 2421 | 4.23 / 2.89 | 7.55 / 7.29 | 10 | .877 / .385 | 2.102 |
| 2217 / 2504 | 4.84 / 3.66 | 5.58 / 5.54 | 12 | .924 / .090 | .239 |

Use one-second median depths. The decision is one second after the opening. In each 20 s window subtract the two tags' starting depth difference from their difference each second, then take the root mean square. This measures whether **depth changes** agree. Two tags can rise by the same amount at different absolute depths.

## Clock check

I removed all six openings and all starts within 21 seconds on either side of each. Matching click counts and gap patterns left 158 one-to-one links near the modal clock offset and none at a 30 s displacement. Local robust lines fitted on ten nearby links predicted the three withheld starts on 090b to within 1.10, 0.24 and 2.38 ms. For the second opening all ten anchors precede it. This agreement concerns the call clocks. It cannot verify pressure clock alignment to milliseconds.

A separate calculation using each opening’s own recorded time reproduced all six crossing seconds and the three post-decision RMS values. Shifting B by ±.5 s sometimes changed its crossing by one second. All three post-decision RMS values stayed below .39 m in every shift. All three passed the descriptive continuation rule, including the threshold relative to the available controls.

## Why the controls do not establish what would have happened

A control had to fit both tags’ prior histories at the same time. The search 45–900 seconds earlier found 27, 1 and 26 eligible seconds. These neighboring seconds were so close together that spacing them by 45 seconds left just one control per opening. After seeing these matches I checked their balance on the prior 20-second change itself.

| Opening on A | Control rise A / B (m) | Best mismatch on the worse tag (m) | Seconds to rise 3 m at prior speed A / B | Actual rise beyond constant speed A / B (m) |
| --- | ---: | ---: | ---: | ---: |
| 2058 | −.18 / −.62 | 5.21 | 12 / 17 | −.41 / +.66 |
| 2136 | −1.06 / +.04 | 5.28 | 15 / 21 | +3.33 / +4.40 |
| 2217 | +1.80 / +1.31 | 3.04 | 13 / 17 | +.75 / +1.87 |

**No eligible second matched the prior rise on both tags to within 1 m.** First and second controls include downward motion. The third control rose more slowly. The prior-speed calculation simply carries the prior rate forward unchanged. It is a diagnostic on selected crossings. In particular, the 10-second crossing was earlier on both tags than those speeds would predict.

## Can the day supply a better comparison?

Allowing every earlier second in those 15 minutes while ignoring the other match rules gave only one possible time with both prior rises close. It was about 619 s before the second opening. On **both** tags its prior depth left the required 2–200 m range.

I expected the problem to persist over the whole paired recording. That prediction failed under the planned minimum for clock support. With the other rules restored, the first and third openings had five and four eligible seconds respectively, the second none. But these seconds belong to **one stretch**. The nearest candidates for the first and third openings were only three seconds apart on tag A. Each opening individually gave one run under the 45-second grouping rule. The comparison times were over 2½ hours later than the first opening and over four hours earlier than the third. None had anchors on both sides or annotations on both tags in the prior minute. I checked availability only, without scoring any of those later movements.

These results favor ongoing common ascent as an explanation for why both tags crossed together. The lack of closely comparable histories leaves open a change in speed, a common external cue or a shared reaction. The result cannot identify two listeners, distinguish sound sources or establish a distance between whales. It is three selected examples on one date. The parent’s primary result stands.

## Replay

From this commit’s experiments directory with Python 3.12, NumPy and SciPy, set D to an external directory containing the following files. Use Gero and DSWP recordings, Assayag et al. [S19A](../SOURCES.md#s19a-retagged-deployment) as `S19A/dswp-2014-2016-retagged-maor-2025.csv`, Jacobs et al. [S06 v2](../SOURCES.md#s06-depth-and-posture) (CC BY 4.0) as `S06/sw15_090aprh10.mat` and `S06/sw15_090bprh10.mat`, and @yesetsissenov’s [S1639B](../SOURCES.md#s1639b-wear-intervals-for-surface-crossings) as `deployments.csv`. The primary loader verifies all four hashes. No source files included.

```sh
python -IB paired_pressure.py "$D"
python -IB pressure_check.py "$D"
python -IB paired_support.py "$D"
python -IB paired_coverage.py "$D"
```

| Plan | Output |
| --- | --- |
| [Clock and pressure check](https://github.com/abarsegov/whales2human/blob/4c6a48d90f80e14f4979d0f82905f3535ed819b3/experiments/paired-pressure-plan.md) | [Matched controls, pressure and shifts](tw1.txt), [independent recorded-time calculation](tw_check.txt) |
| [Balance check after seeing the controls](https://github.com/abarsegov/whales2human/blob/8bba65b02d47dc512d35c09f821216b930881da3/experiments/paired-support-plan.md) | [Prior speed and matching errors](tw2.txt) |
| [Availability across the day](https://github.com/abarsegov/whales2human/blob/740824a11040ea5ba5fc65757af59ae8fb1a6e3d/experiments/paired-coverage-plan.md) | [Eligibility counts](tw3.txt) |
