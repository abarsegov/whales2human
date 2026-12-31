# S140 · Numerical and counting conventions before extraction

31 December 2026 UTC · [Protocol](s140-plan.md)

The registered 10⁻⁷ agreement tolerance also defines zero resolution for the dominance label. If neither pooled RMS, or neither RMS of a given draw, exceeds 10⁻⁷, return unresolved for that comparison. Otherwise use the original, unrounded values and the twofold rule. This prevents a meaningless ratio of roundoff errors for duplicate native features. Store the actual RMS values. No change to the 0.5 ms gap test, including ties.

In the tables, original gaps that disappear must be absent at both fixed WhAM anchors. New gaps are reported for either and both anchors among original agreements. A persistent gap requires the original sign and threshold at both anchors. For U the corresponding anchors are the acoustic detector times. For W the native waveform is measured at the WhAM times. The acoustic midpoint always uses the two acoustic detector times.

For each block the 720 pairs come from 12 draws × 2 recording slots × 30 ordinals. In the paired table each ordinal counts at most once across A and F. For the both-fixed count require the two anchors to qualify in the same rendering before combining the renderings. Timings and all contrasts use the shared physical clock.
