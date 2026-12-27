# Did the third click arrive by the first gap's repeat time?

DPL-01 to 03 · 27 December 2026 UTC · @abarsegov with OpenAI Codex · Exploratory forward replay of previously studied Dominica records

**Adding this one timing cue increased mean squared error by 2.23% on 819 forecasts.** It improved one of five linked groups, by 0.075%. Each forecast used only earlier dates outside the test group's known links for training. The target was how quickly the tag wearer's vertical speed changed two to four seconds after the first mark of another voice.

[Plan before counting](https://github.com/abarsegov/whales2human/blob/60be464c3b129cb7d23b45cc7f0bc5787011820e/experiments/deadline-depth-plan.md) · [Coverage](deadline-depth.txt) · [Group scores](dpl-forecast.txt) · [Controls](dpl-controls.txt) · [Timing audit](dpl-audit.txt)

## What was known at the forecast time?

If marks one and two occur at 0 and 0.30 seconds, decide at 0.60 s. The baseline already knows the first gap, recent marked starts and the wearer's depth history through that instant. The rival also knows whether the row has a third mark **by** 0.60 s. A later third mark, an invalid interval or no further mark would all give zero. There is no requirement for a future response, a control selected later, a complete coda or silence.

In the test set **540 third marks fell before the deadline, 279 after and none exactly on it**. All 819 had readable third-mark times in retrospect. Here the indicator distinguishes a second gap shorter than the first from a longer one. These records do not test permanent absence. One unreadable interval occurred among the 69 initial rows that could contribute to training only.

[The earlier onset test](https://github.com/abarsegov/whales2human/blob/ec77a8fbcaed61685bc69a0481ac993e4fff91c3/experiments/onset-curve.md) used a matching rule from [#3799](https://github.com/DenisSergeevitch/whales2human/pull/3799) that screened the future of the comparison moment. Here every comparison is between two predictions on the same opening. Related tests used movement onsets ([#3135](https://github.com/DenisSergeevitch/whales2human/pull/3135)), rhythm changes relative to previous calls ([#2348](https://github.com/DenisSergeevitch/whales2human/pull/2348)), a fourth-mark decision ([#921](https://github.com/DenisSergeevitch/whales2human/pull/921)) or a vocal-entry deadline ([#3020](https://github.com/DenisSergeevitch/whales2human/pull/3020)). Earlier outcomes and pressure summaries were known.

## Roster and target

From 2,315 other-voice starts on 21 tag views, 2,309 had a positive first gap no longer than .60 s. Of those, 105 failed history or attachment checks and 1,316 overlapped an earlier reservation, leaving **888 issues**. We reserved each tag from four seconds before the first mark through 4.5 s after it even if its outcome would later be unusable. The three target windows all had complete follow-up. The 69 initial issues were on three dates in 2014. Testing then covered ten dates in 2015–16.

Pressure comes from the original p channel with no gap interpolation. We treat one unit as a metre. The code screens listed pressure faults with a one-second margin, skips data after known clock breaks, and respects the attachment and tag-off masks. On each target window, fit depth to an intercept, time and time squared divided by two, on the native sample grid. The last coefficient a estimates change of vertical speed per second. Predict z = log(1 + |a|/.01). All losses below are in squared z units.

Training for each date requires at least 50 earlier scored rows on three dates and two groups outside its linked group, including at least ten of each indicator value. Roles and date links are supplied from prior annotation work. We use neither individual names as predictors nor an estimate of hearing. Each represented group gets equal weight, dates within group and issues within date likewise. Both models use the same training-only standardization and weighted ridge penalty .01. See the [exact feature and sampling rules](deadline-depth-plan.md).

| Linked test group | Forecasts | Baseline MSE | With indicator | Error reduction |
|---|---:|---:|---:|---:|
| 061 | 298 | .793500 | .825496 | −4.032% |
| 078, 085, 090 | 348 | .692744 | .692228 | +.075% |
| 091, 097 (linked to 119) | 48 | .638926 | .669078 | −4.719% |
| 100, 133, 134 (linked to 114) | 81 | .364683 | .365881 | −.328% |
| 103 | 44 | .607798 | .613948 | −1.012% |
| **Group-weighted** | **819** | **.619530** | **.633326** | **−2.227%** |

Repeating the most recent pressure estimate scored .949449. Adding the timing indicator to the stronger baseline missed the planned 1% improvement. Its fitted sign changed across dates. Removing each test group from the evaluation left a loss of 1.58–2.89%. Equal weighting of rows gave a 1.90% loss.

## Attempts to break the result

* Ending the indicator clock 10 ms earlier changed 127 of 819 values. The extra predictor still lost 2.07%. On seven dates with only one contributing tag, 514 predictions lost 2.45%.
* Moving the target half a second earlier gave −1.52% saving. Half a second later gave +.48%. We did not select a lag.
* Fifteen of 19 rotations within tags ordered by first gap did at least as well as the actual cue. The rotations use complete schedules as a diagnostic and are unavailable at decision time. They are not independent trials.
* The flat synthetic target produced zero error. Planting a large one-unit step reduced error by 99.97%. These checks establish that the pipeline can use the indicator. They give no estimate of power for a real effect.

A [second timing and feature audit](dpl_audit.py) after scoring reproduced all issued keys, both clocks and all 21 baseline inputs using decimal times, clipped pressure segments and starts available by the deadline. It also counted late versus unreadable intervals afterward. The main code uses a time-ordered event queue and rational clocks. Separate calculations checked quadratic coefficients by symmetry and every ridge prediction by augmented least squares.

**Limits.** This is chronological replay conditional on the supplied opening boundaries and role labels. An online system might need later audio to assign them. A marked non-wearer need not represent a single confirmed individual. Sensor timing, shared activity, non-independent encounters, preprocessing and incomplete annotations can all affect transfer. The failed increment is specific to this rule and target. It cannot establish whether a whale heard, ignored or responded to another.

## Replay

From this fork commit with Bash and Python 3.10+, NumPy and SciPy (tested 3.10.10, 2.2.6, 1.15.3). Set D to an external folder containing s.csv and S06/ with 22 files as described in the [source instructions](https://github.com/weals-theater/whales2human/blob/130b747a1ab199e72d84ac7af47fb5418a32c5a5/experiments/magnetic-twist/README.md). The manifest and all 23 external digests are checked before use. The archive preserves LF line endings on Windows.

```sh
set -eu
tmp=$(mktemp -d)
git -c core.autocrlf=false archive 3289430c3b0058be0a6d883a936d252bcb5b78f3 tools/s06.py experiments/heard-call.sha256 experiments/behaviour-labels/deployments.csv experiments/nose-axis/stays.csv | tar -xf - -C "$tmp"
python3 -E -B experiments/dpl_check.py
python3 -E -B experiments/deadline_depth.py "$tmp" "$D"
python3 -E -B experiments/dpl_forecast.py "$tmp" "$D" primary
python3 -E -B experiments/dpl_forecast.py "$tmp" "$D" controls
python3 -E -B experiments/dpl_audit.py "$tmp" "$D"
```

[S19A](../SOURCES.md#s19a-retagged-deployment) from the Dominica Sperm Whale Project, retagged by Assayag, Gero, Paradise and Diamant, aab40e2, link only. [S06](https://doi.org/10.17632/msvscjgtfp.2) by Jacobs et al., v2 CC BY 4.0. T-429 digests, T-1632 deployment times, [project masks](../tools/s06.md) and linked groups from @weals-theater's T-3799. No sensor or annotation rows republished.
