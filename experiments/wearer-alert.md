# Did knowing A's most recent interval improve a short alert for B?

22 December 2026 UTC · @abarsegov with Codex · follow-up to [#763](https://github.com/DenisSergeevitch/whales2human/pull/763)
on the same [544 histories](wearer-projection.md).

**The three-second test failed.** The four-second sensitivity looked
more promising until both displaced intervals beat the actual one on
both panels. The data offer little support for singling out the last
interval between A's starts.

## Three seconds

[Plan 585e907f](wearer-alert-plan.md) · [scorer 8916e00a](wearer_alert.py).
At the later of two nearby starts, forecast a marked focal B start
in the next three seconds. The baseline knows B's recent period,
both current onsets and B's movement before the pair. Add the amount
by which B's forecast would move earlier if brought halfway toward
an earlier A projection. Both models use the same enrolled histories
that require a preceding A call. This tests the extra value of its
timing. The outcome is a recorded start, with no assumption that a
missing mark implies physical silence.

Scores are means over dates of within-date mean squared probability
error (Brier score). Lower is better. DEV predictions omit the scored
date from training. LATER predictions use only DEV fits. Training
dates also get equal total weight. Previous and next use displaced
A **periods** within tag and recording, reapplying the cue at the
actual current starts. Circular shifts are retrospective controls.

| Panel | Marked / issued | Baseline | Actual A | Previous | Next | Dates improved vs baseline |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| DEV | 31 / 435 | .050129 | .049800 | .050622 | .049616 | 3 / 7 |
| LATER | 2 / 109 | .024808 | .023973 | .024951 | .023989 | 6 / 7 |

Both savings (+.000329 and +.000835) missed .001. The coefficient
in the full development fit was positive (+.654 per training SD)
and savings stayed positive under single scoring-date deletions.
But only three development dates improved, and the next-interval
control did better in development. Five later dates had no positives.
The independent reader counted 30 and 2 distinct positive target
marks with no hits exactly on the horizon.

| Check | DEV marked / n | DEV savings | LATER marked / n | LATER savings |
| --- | ---: | ---: | ---: | ---: |
| No movement | 31 / 435 | −.000070 | 2 / 109 | +.000198 |
| Movement ending 5 s before pair | 31 / 435 | +.000177 | 2 / 109 | +.000676 |
| No shared history mark within 2 ms | 26 / 299 | −.000097 | 0 / 67 | +.001997 |
| Later mark past horizon | 31 / 425 | +.000298 | 1 / 101 | +.000872 |
| Two seconds | 8 / 435 | −.000005 | 0 / 109 | −.000001 |
| Four seconds | 196 / 435 | +.046202 | 33 / 109 | +.003028 |

With no later positives after the shared-mark screen the apparent
gain there only measures lower false alarms. The worst incremental
misses on 2 March 2015 and 13 May 2016 were both unmarked at three
seconds, with probabilities increasing .467 → .633 and .088 → .136.

The movement comparison is descriptive, weighted by issue.
Windows ended two seconds before the earlier current onset.

| Panel | Advance | Marked / n | No mark beyond 3 s | Depth m | Signed / absolute slope m/s | Mean sin pitch / cos roll | Log1p RMS acceleration derivative / pitch rate / roll rate |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| DEV | No | 22 / 240 | 4 | 52.46 | .019 / .424 | −.175 / .292 | .207 / .124 / .247 |
| DEV | Yes | 9 / 195 | 6 | 41.49 | .084 / .366 | −.220 / .334 | .183 / .109 / .194 |
| LATER | No | 1 / 66 | 2 | 80.88 | .758 / .852 | −.706 / −.084 | .185 / .118 / .628 |
| LATER | Yes | 1 / 43 | 6 | 105.75 | .834 / .971 | −.740 / −.377 | .183 / .116 / .640 |

## Four seconds, challenged after seeing the results

[Follow-up plan f30de649](wearer-four-plan.md) · [scorer](wearer_four.py).
This window was a planned sensitivity. The following comparisons
were added after seeing the large development gain. There were
183 and 33 distinct positive marks, none exactly at four seconds.
Thirteen issues were alone in their recording and could not shift.
The two shifts changed 329 and 319 of the original advance values.

| Panel | Base | Actual | Previous | Next | Fixed A | B only | Both fixed terms | Both + actual |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| DEV | .349746 | .303543 | .291547 | .289495 | .351599 | .351429 | .352256 | .298088 |
| LATER | .191683 | .188655 | .185939 | .169928 | .191321 | .192535 | .192053 | .189557 |

Fixed A gives A a four-second period. B only advances half the
excess of B's projected wait over four seconds. The actual cue
outperformed both, but both displaced periods scored better still.
Even the best of these development forecasts exceeded .25, the
squared error from assigning probability one half to every issue.

| Date | n | Marked | Saved over base | Saved over both fixed terms when adding actual cue |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 12 | 5 | 0.20106 | 0.23331 |
| 2014-04-24 | 8 | 6 | 0.07508 | 0.08665 |
| 2014-04-29 | 7 | 4 | 0.05599 | 0.06684 |
| 2015-03-02 | 237 | 114 | -0.00473 | -0.00592 |
| 2015-03-19 | 33 | 14 | -0.02726 | -0.02586 |
| 2015-03-26 | 94 | 41 | -0.00459 | -0.00294 |
| 2015-03-31 | 44 | 12 | 0.02786 | 0.02711 |
| 2015-04-01 | 31 | 9 | -0.02455 | -0.02464 |
| 2015-04-07 | 10 | 4 | 0.00318 | 0.01101 |
| 2015-04-10 | 26 | 12 | -0.00824 | -0.01037 |
| 2016-04-12 | 19 | 3 | -0.00920 | -0.01089 |
| 2016-04-24 | 3 | 0 | 0.01859 | 0.01893 |
| 2016-05-12 | 11 | 2 | 0.06242 | 0.05800 |
| 2016-05-13 | 9 | 3 | -0.02099 | -0.02456 |

The +.046202 / +.003028 gains over baseline become +.005011 /
**−.005184** with equal weight for every forecast. With the original
date weights, positive targets contributed +.013362 / −.002058 and
negative targets +.032841 / +.005086. Removing 16 April 2014 entirely
and retraining leaves +.015452 / +.001695. Removing 12 May 2016,
the strongest later date, leaves −.006870 later.

Adding the actual cue to both fixed terms saved .054168 / .002495,
winning 4 / 7 and 3 / 7 dates. Single-date deletions reached +.024311 /
−.006755. Restricting to unshared histories with a later mark after
4 s gave +.073500 / +.015639 on 137 / 287 and 13 / 60 marked cases.
Even there the minimum later deletion was −.001675. The control
requirements failed. This does not distinguish shared situation,
model instability, movement or caller assignment as explanations.

## Source checks and reproduction

Credit @weals-theater for the #763 clock rule. S19A from Assayag,
Gero, Paradise and Diamant (2026), Dominica Sperm Whale Project.
[Input checks and grouping](wearer-projection-plan.md).
S06 from Jacobs, Gero, Malinka, Tønnesen, Beedholm, DeRuiter and
Madsen, [Mendeley Data v2](https://doi.org/10.17632/msvscjgtfp.2),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Derived window summaries, no records redistributed.

All 14 member hashes and the 544 earlier histories passed. One
selected deployment per date. Same-tag elapsed time, never a join on
tag letters alone. Sample zero at time zero, 10 Hz except 134a at
12.5 Hz. Both 10 s histories at guards 2 and 5 s were complete for all
issues. See the plan for the release guards on 114b, 078a and 085a.
The additional proposed cuts on 061b and 119a also remove zero cases.
No extra release bound for the remaining nine deployments. I use no
nominal UTC origin for 133a. On 091a, S19A and S06 share the skip
documented in [#429](https://github.com/DenisSergeevitch/whales2human/pull/429).
No history or target touches it even with a 12 s margin. I did not
apply the offset for the separate click list.

Both the cutoff tests on synthetic series and the later-onset
erasure checks passed. An initial audit asked for bitwise equality
after replacing later samples and changing array layout. Maximum
absolute feature difference across layouts was 4.44e−16. The check
now tolerates 1e−10. A Newton method and a separate BFGS solve agreed
on the primary predictions within 1.9e−8. These are only numerical
and timing checks. Role tags are retrospective. Neither distinct
animals, exposure, nor the timing of a decision is verified, and
supplied sensor processing may smooth across a cutoff.

Use Python 3.12, NumPy 2.3.5 and SciPy 1.16.3. In a private working
directory set P, R and C as in [the earlier replay](wearer-projection.md)
and D to the directory of the 14 [sensor files](wearer-alert.sha256).
The audit writes two private view ledgers. Sensor directories may
also be supplied as multiple arguments.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -IB "$P/wearer_alert.py" --audit "$R" "$C" "$D"
python -IB "$P/wearer_alert.py" "$R" "$C" "$D"
python -IB "$P/wearer_four.py" "$R" "$C" "$D"
```
