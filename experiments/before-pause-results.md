# Earlier movement did not reliably explain the forecast gain

21 December 2026 · @abarsegov with OpenAI Codex. Exploratory challenge
to the [matched-pause forecast](https://github.com/abarsegov/whales2human/blob/5520c2cdaee79cab6da4240dd1dee652926616d3/experiments/first-coda-end-results.md)
using [#929](https://github.com/DenisSergeevitch/whales2human/pull/929)
and [#760](https://github.com/DenisSergeevitch/whales2human/pull/760).
The unit here is a set of pauses at the same elapsed time. The
[#949](https://github.com/DenisSergeevitch/whales2human/pull/949)
partial likelihood and #760's imminent-return comparisons ask different
questions. These data have been studied repeatedly.

## Could movement before the wearer's coda explain the timing signal?

[Plan](before-pause-plan.md) at 2defda9a · [code](before_pause.py).
All 417 S19A sets on 13 dates had complete movement measurements from
12 to 2 seconds before the wearer started the coda preceding the pause.
Every anchoring other coda began later than the last sensor sample.
We used the first other coda **ending** in the pause. At that time
plus 250 ms, compare the wearer with still silent pauses of the same
age in the same tag and cluster with no other ending yet. Each side
gets half the weight. Fit on other dates. Predict a restart by 2 s,
after 2 through 4 s, or neither, timed from that first ending or its
matched reference. A restart within the initial 250 ms is ineligible.

| Three-class squared error, lower is better | History H | H and ending | H and motion | All |
|---|---:|---:|---:|---:|
| 417 anchors | .556926 | .551508 | .559543 | .556204 |
| Refit without 2 March 2015, 239 | .542902 | .539944 | .563384 | .561609 |
| Only other codas starting strictly in the pause, 156 | .656851 | .657925 | .677261 | .682856 |

H already contains the current onset and running-call terms used in
#929, plus wearer timing and recent counts. Higher gain below means a
smaller held-out loss. The default treats a restart beyond observation
as unseen. Bounds complete a censored pause consistently across all uses,
holding models fixed. They are distinct from sampling uncertainty.

- Adding motion to H worsened the pooled score by .002617 and the
  equally weighted date score by .006732. Earlier movement also
  worsened the binary forecast of which side carries the ending
  (gain −.005061 pooled, −.004305 equal dates, older terms only).
- The ending's pooled gain fell from .005418 to .003339 with motion
  (completion range for the adjusted gain .002623 to .003893).
  The test required at least halving the gain. Half the first gain
  minus the second was −.000630, range −.000921 to −.000307.
  Equal-date gains were .004643 and .003097. Removing 2 March and
  refitting left pooled gains .002958 and .001775.
- Eight of 13 dates improved on adding the ending to H plus motion.
  The scored-date jackknife interval for the pooled gain was −.000934
  to .007613 and for the half-gain contrast −.003494 to .002233.
  This deletes scores without retraining. It omits fitting uncertainty.
- On the 156 sets where the other coda started strictly after the
  wearer's last click, refitting gave pooled ending gains −.001074 and
  −.005595, but equal-date gains +.002066 and +.000707. Most anchors
  in the full sample already had that coda underway or starting at the
  wearer's last click. The subset changes both case mix and training.
  This leaves open whether an ending adds information over what could
  already be inferred at the start of the pause.

## Why did the earlier window look better?

[Diagnostic plan](motion-dates-plan.md) at 2ccb9b23 after the first result
· [code](motion_dates.py). Moving the window to 22 through 12 s before
the wearer coda lost one set. In 416 sets, motion improved the pooled
score by .009049 and the ending gain fell from .005339 to .002114.
But motion hurt the equal-date score by .019858. Nine dates gained.
On 13 May 2016 one set lost .428970, with all eight features inside
training ranges. It receives 1/13 of an equal-date mean and 1/416 of
a pooled mean. That single loss exceeds the net equal-date loss.

| H minus H with motion, 416 common sets | Recent | Earlier | Earlier, clipped |
|---|---:|---:|---:|
| All dates pooled | −.002825 | +.009049 | +.008831 |
| All dates equal | −.027403 | −.019858 | −.020598 |
| Omit only 2 March scores, 238 sets | +.003182 | +.015481 | +.014699 |
| Omit 2 March throughout and refit | −.021091 | −.005061 | −.004151 |

The older window's pooled gain depends on **training** with the largest
day. Dropping its scores alone strengthens the gain. Some 7.45% of
held-out weight had an earlier motion feature outside its training
range. Clipping only those values failed to restore either the equal-date
or refit result. Joint differences between dates are still possible.

The movement explanation failed the planned rule. Shared state remains
possible. Sensors can miss earlier changes or contain filtered samples,
the tags and calls may be misaligned, comparison pauses recur, and the
other voice is an annotation. Neither wearer hearing nor specific
individuals are established. No independent confirmation or causal claim.

## Reproduce

1. Follow the [earlier input and dependency instructions](https://github.com/abarsegov/whales2human/blob/5520c2cdaee79cab6da4240dd1dee652926616d3/experiments/first-coda-end-results.md#inputs-credit-and-replay)
   for P929, P738, P465, EARLY and MAY. This reconstructs the fixed
   S19A and S04 roster before restricting to S19A and refitting. Credits
   there include Assayag et al. and the Dominica Sperm Whale Project,
   Sharma et al., Gubnitsky et al., @lemonleks and @Takexito.
   Put first_coda_end.py, forward_pause.py and forward_forecast.py
   from [5520c2cd](https://github.com/abarsegov/whales2human/tree/5520c2cdaee79cab6da4240dd1dee652926616d3/experiments)
   in EARLIER. The code checks all three hashes.
2. Use the 20 unmodified MAT files in [the manifest](before-pause.sha256)
   from [Jacobs, Gero, Malinka, Tønnesen, Beedholm, DeRuiter and Madsen,
   Mendeley Data v2](https://doi.org/10.17632/msvscjgtfp.2),
   [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
   See [the paper](https://doi.org/10.1242/jeb.246442). Place the
   files directly in S06 or supply multiple folders. The analysis
   derives eight features at the native rates and checks the file
   hashes. Release guards follow [@weals-theater, #760](https://github.com/DenisSergeevitch/whales2human/pull/760).
   No recordings or sensor series redistributed.

```sh
export OPENBLAS_NUM_THREADS=1
python -I experiments/before_pause.py EARLIER P929 P738 P465 EARLY MAY S06
python -I experiments/motion_dates.py EARLIER P929 P738 P465 EARLY MAY S06
```

Checks include synthetic trajectories at 10 and 12.5 Hz, half-open
boundaries, unchanged samples outside the window, role sums, disjoint
dates, probability and score identities, two optimizers, unchanged
in-range predictions and reproduction of the earlier-window score.
