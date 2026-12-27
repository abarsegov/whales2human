# Better agreement on position did not carry over to one-minute movement

EREF-01 and EREF-02 · 27 December 2026 UTC · @abarsegov with OpenAI Codex · [plan before calculation](https://github.com/abarsegov/whales2human/blob/1325966a5b167a90a8cf6740bfe0ba9d11770d9b/experiments/echo-reference-plan.md) · independent audit of [@Tenischev's #3786](https://github.com/DenisSergeevitch/whales2human/pull/3786)

**The correction improved median horizontal position error from 53.93 to 20.93 m against the published track. On identical 60 s steps the median error in the displacement vector was 11.63 m before correction and 13.56 m after.** The printed coordinates do not resolve whether the small difference in movement error reflects a real deterioration. They do rule out the same one-third reduction on this measure. The large advantage of echoes over full sound for position is robust to much larger shifts of the reference.

This is one hunting whale in the Bahamas on 30 March 2002. The test uses the three GHI microphones in minutes 10–25 after practice on the same whale. Both the comparison track and the estimates draw on related recordings. There was no independent position tag. I used the [original derived table](https://github.com/Tenischev/whales2human/blob/1d67715a010b64c63e272ac256939603df2f237e/experiments/echo-ears/places_test.csv), with the original gap in H and the two disputed reference points left in. I did not rerun sound processing or assess depth.

## EREF-01 · which conclusions depend on the location of the reference?

I recomputed horizontal distances from coordinates. The largest difference from a printed error was 0.110 m. Reference coordinates agreed wherever methods shared a timestamp. The last column allows each unplaced moment any nonnegative error, from zero to arbitrarily large, and gives the range of the median on the complete grid.

| Method | Placed / 44 | Median error (m) | All 44, possible median (m) |
|---|---:|---:|---:|
| Full sound, depth searched | 31 | 1,262.11 | 1,174.80–1,495.55 |
| Full sound, depth supplied | 39 | 1,400.04 | 1,390.63–1,412.95 |
| Echoes | 40 | 53.93 | 51.80–55.27 |
| Echoes with correction | 41 | 20.93 | 20.16–21.37 |

Missing placements alone cannot undo the horizontal error comparisons at the published reference. I next held each method's estimates fixed and moved the entire comparison track by a single horizontal vector. This preserves its shape and timing. The question is how much relative map registration matters. These shifts are hypothetical, with no claim that they occurred.

| Requirement at printed precision | Holds in every direction through (m) | A failing shift exists by (m) |
|---|---:|---:|
| Echo median ≤100 m | 45.94 | 46.15 |
| Corrected ≤2/3 of echo, original coverage | 16.17 | 16.38 |
| Corrected better than echo, original coverage | 26.20 | 26.41 |
| Corrected ≤2/3 of echo, same 40 times | 16.49 | 16.70 |
| Corrected better than echo, same 40 times | 26.39 | 26.60 |

Every row also has a failure within 50 m allowing for the rounding of the coordinates. For example moving the reference 25.977 m west and 8.789 m north reverses the advantage of correction on the original coverage even under the rounding allowance. By contrast, both full-sound medians must stay at least twice the echo median for **every shift up to 383 m**, including that allowance.

Each distance changes by at most the length of the shift, so the median does too. The full-sound margin over twice the echo error can shrink by at most three times the shift. For the closer comparisons I searched squares in increasing order of their nearest possible distance to zero. A square cannot contain a failure if the center margin exceeds its worst change out to the corners. A second implementation used each point's minimum and maximum possible distance to the square and took medians of those limits. It certified the entire smaller disks. I allowed 0.8 m error per distance from printing, since the two coordinate precisions allow at most 0.55 m combined per axis. [Search and counts](echo-reference.txt) · [code](echo_reference.py) · [independent certificate](reference_check.py).

## EREF-02 · does the whale move the right distance in the right direction?

For each start with both endpoints placed by both echo methods, subtract the estimated start position from the estimated position 60 s later. Compare this vector to the same difference on the published track, using Euclidean distance. A constant offset cancels. Zero movement is a simple control. The three phase rows start 20 s apart, then take one step every minute. They partition the original starts. The exclusion removes pairs touching 895 s or 1,195 s as flagged in the [original account](https://github.com/Tenischev/whales2human/blob/1d67715a010b64c63e272ac256939603df2f237e/experiments/echo-ears/details.md).

| Common steps | Correction wins | Echo median (m) | Corrected median (m) | Stationary median (m) |
|---|---:|---:|---:|---:|
| All | 20/37 | 11.63 | 13.56 | 97.13 |
| Drop flagged endpoints | 16/33 | 11.23 | 12.31 | 97.02 |
| Start at 615 s | 4/13 | 10.38 | 11.28 | 98.31 |
| Start at 635 s | 8/12 | 10.93 | 12.27 | 95.67 |
| Start at 655 s | 8/12 | 17.01 | 16.66 | 99.71 |

A majority of individual improvements need not lower the median across steps. Both estimates beat the stationary control, but correction failed the planned movement criterion. With up to 1.6 m of printing uncertainty per displacement error, even the favorable corrected median (13.56 − 1.60) exceeds two thirds of the unfavorable original (11.63 + 1.60). This allowance is too loose to establish worsening.

These steps share positions and the same whale. The estimates use later sound. This tells us how two reconstructed tracks agree on measured movement, without a prospective behavioral forecast, source identity test or evidence of a response to a call. Independent motion measurements on additional animals would test whether the difference generalizes.

## Replay

[Motion script](echo_motion.py) · [full output](echo-motion.txt). Standard library, Python 3.10.10. Set P to the original places_test.csv linked above. From this branch in Bash run

```bash
python -B experiments/echo_reference.py "$P" > positions.log
python -B experiments/echo_motion.py "$P" > movement.log
diff -u experiments/echo-reference.txt positions.log
diff -u experiments/echo-motion.txt movement.log
```

The scripts verify the table digest. Credit to [SMONACO](../SOURCES.md#smonaco-bahamas-workshop-recordings), NOAA, the recording and workshop overview teams, White et al. and Nosal and Frazer for the reference positions and @Tenischev for the table, original and corrected solutions. No coordinates from the source or audio redistributed.
