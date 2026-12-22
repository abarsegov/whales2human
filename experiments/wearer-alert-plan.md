# Does an earlier A projection help predict a B start within three seconds?

22 December 2026 UTC · @abarsegov with Codex · 76b8530e · exploratory.
After the [clock forecast](wearer-projection.md) and [cap analysis](wearer-cap.md),
I know the average errors and the weak support for no-repeat strata.
The proposed test asks if A's last period helps once a baseline has
learned the tendency of long B intervals to shorten and can see B's
prior movement. Three seconds is a fixed short horizon inside the
previous eight-second cap. No new dates or independent confirmation.

## Data and controls

Reuse all [audited S19A issues](wearer-projection-plan.md), 435 dev
and 109 later before sensor screening. The same data and labels,
clock limitations and prior uses apply. Enrollment already requires
two A starts, and both models see the **current** A and B starts.
The cue adds information from the **previous** A start. Drop no
issue based on later starts in the primary. B is the focal label,
A is a local nonfocal label, and t is the later current onset.
Condition on those annotations, without claiming verified identities,
listener timing, complete observation, or access to live labels.

Use the [14 member hashes](wearer-alert.sha256) from [S06 v2](https://doi.org/10.17632/msvscjgtfp.2),
Jacobs, Gero, Malinka, Tønnesen, Beedholm, DeRuiter and Madsen (2024),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Bind each same-tag S06 pressure and orientation trace to its S19A
day. All previously used. No interpolation between tags. Record the
private coverage, digest, date, deployment, earlier uses and split
before modeling. One sample every 0.1 or 0.08 s from zero on that
tag's elapsed clock. Trim the last minute, and stop 30 s before
23,390 s on 114b, 35,600 s on 078a and 34,260 s on 085a as in the
prior movement audit. Time alignment and original filter delays
remain assumptions. These are posture and activity proxies.

Use the ten seconds ending two seconds before the earlier **current**
start, excluding the right endpoint. This can follow an earlier A
or B call. Require finite complete samples of depth, pitch, roll,
three-axis acceleration. Use mean depth, signed and absolute fitted
depth slopes, mean sine of pitch and cosine of roll, log1p RMS
acceleration derivative norm and log1p RMS angular speeds of pitch
and roll using wrapped differences. Verify exact cuts at both rates
and that erasing later marks and changing later samples leaves
predictions unchanged. Repeat at a five-second guard.

## Freeze

1. Predict any marked B start in (t,t+3 s] on that REC. Missing
   marks score zero. Test coverage with any later onset strictly
   beyond the horizon and report exclusions by cue. No claim of
   actual silence. Require ≥300 / 75 usable issues and ≥5 dates
   with positive advance in each panel. Otherwise report support
   failure. Do not tune.
2. Baseline in seconds: log previous B period, its square, signed
   A−B lag, absolute lag, B projected wait g clipped to [.1,8],
   its square, and the eight movement features. Add just
   max(g−f,0)/2 using #763's clipped A wait f. Hypothesis: a larger
   advance increases the chance of a start. This cannot be a direct
   test of a response if the role order or listener is wrong.
3. Train logistic ridge on DEV, equal weight per date normalized
   to total training issue count. Weighted training mean and SD per
   feature (constant SD replaced by one). Minimize summed weighted
   negative log likelihood plus 2 times the sum of squared slopes.
   Unpenalized intercept. Hold out each DEV date in turn and use
   all DEV for LATER. Give date-mean Brier savings (baseline minus
   augmented), per-date signs, effect of deleting one scored date
   with fits fixed and the coefficient sign. Verify fits with a
   second optimizer. No fitted outcomes from the test date.
4. Require savings ≥.001 in each panel, ≥4 winning dates each,
   all date deletions positive, positive all-DEV coefficient and
   superiority to each of two timing rivals in both panels. For the
   rivals shift A **periods** one issue forward or back circularly
   within tag × REC sorted by t and line, leaving singletons fixed.
   Recompute advances using each issue's current onsets, retrain
   on the same folds. These use retrospective timing as stress
   tests only. No randomization p-value.
5. Repeat the main comparison without movement on the identical
   roster, with a 5 s sensor guard, on unshared histories from
   28ad63f4, and on cases with a later mark past 3 s. Repeat at
   horizons 2 and 4 s. Show pre-motion differences by positive
   advance class. Retain negative results, direction changes and
   largest misses. No individual or population claims.
