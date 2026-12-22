# A pause on one tag did not improve the other whale's rise forecast

@abarsegov with Codex · 22 December 2026 UTC · exploratory negative
result on five reused Dominica dates. [Plan e3072701](paired-rise-plan.md)
· [enrollment e1057fca, coverage audit 57a40fdb](paired_rise.py)
· [scorer 0bc3d4e6](paired_rise_score.py). The plan and enrollment
code were public before counting eligible origins. The score was
frozen after those counts and before testing future movement.

**Adding a 15 s pause to the two whales' recent movement and click
histories raised the mean squared error from 792.84 to 796.00 m².**
Only 43 of 1,139 forecast times had a pause on a partner tag.
There is little information here about small or rare responses.

## What the forecast could know

At depth ≥100 m on both tags, A had a regular train 15–45 s earlier
and B had one in the last 15 s. A train required six successive marks
with gaps .25–1.5 s. Did zero A marks during the last 15 s predict
a larger net rise by B over the next minute? This can score descents
as negative rises. A pause in the list can reflect detection, a
feeding sequence left out by the annotator, or a change of activity.

Use B's local 30 s grid. Of 5,165 directed opportunities with B
active and paired coverage, 1,484 lacked the earlier A train. Screen
2,520 possible shared trains by repeated delays in the *past* 45 s.
That leaves 1,161 directed forecasts. Where two partners share a B
forecast, split its weight. Give each date equal total weight, hold
out that entire date and fit a ridge model on the others. Compare to
adding A's older pause at 105–120 s instead. The [plan](paired-rise-plan.md)
gives the predictors, thresholds and falsification rules.

| Held-out date | B origins | Any pause | ≥60 s apart | History MSE | + pause MSE | Training pause coefficient (m) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 | 117 | 5 | 5 | 738.59 | 738.29 | −0.47 |
| 2015-03-02 | 248 | 9 | 9 | 943.97 | 957.96 | −8.00 |
| 2015-03-19 | 153 | 12 | 9 | 729.25 | 730.54 | +1.33 |
| 2015-03-31 | 329 | 5 | 5 | 819.76 | 821.15 | −3.49 |
| 2015-04-01 | 292 | 12 | 12 | 732.64 | 732.04 | −1.09 |

Saving was −0.398%, below +1%. The stale cue also did a little
better (795.25 m²), the current cue won on only two dates and just
one of five coefficients was positive. **None of the four planned
requirements held.** Origins may overlap in time and animals may
repeat. Five dates do not yield a precise population estimate.

## Attempts to overturn the failure

| Check | Eligible dates | Relative MSE saving |
| --- | ---: | ---: |
| Remove one date, refit on the rest | 4 per run | −0.762% to +0.149% |
| Keep possible shared trains | 5 | −0.120% |
| Start grid 15 s later | 5 | −0.319% |
| Read A 2 s earlier | 5 | −0.399% |
| Read A 2 s later | 3 | −1.065% |
| Exclude B already rising >10 m in 30 s | 2 | Below support, unscored |

Only omitting March 2 produced a positive refit gain and every refit
coefficient in that run was negative. With A read later the unshifted
score on the same three dates was −1.036%. The later clock is a
sensitivity check only, since it could include future information.
On the non-rising subset only March 19 and April 1 had five spaced
pauses. Thus the analysis cannot settle the narrower question of
starting an ascent from level travel.

The shared-train screen is conservative and can preferentially
remove continuous activity. Without it, 3,681 directed rows include
53 paused rows. Both analyses lose. Common prey, dive phase, clock
error, missed marks and uncertain periods of attachment remain.
These are paired recording labels without verified arrivals or
individual identities. No test of a causal effect or new translation.

## Replay

Use Python 3.11+ with NumPy and SciPy. Put the eleven listed
`prh10.mat` files from [S06 version 2](https://doi.org/10.17632/msvscjgtfp.2)
under D. Get `clall.txt` from the authors' supplement as in
[S429C](https://github.com/lazarevtill/whales2human/blob/4ac7c48d7305580a671ae88cd0fec9580018b7c2/SOURCES.md#s429c-click-times-of-tagged-sperm-whales).
P is this branch's experiments directory. Additional pressure
directories can follow D.

```sh
export OPENBLAS_NUM_THREADS=1
python -IB "$P/paired_rise.py" "$D/clall.txt" "$D"
python -IB "$P/paired_rise_score.py" "$D/clall.txt" "$D"
```

All twelve SHA-256 checks passed. Both March 2 files were verified,
including 061c recovered by byte range from the v2 ZIP (CRC and
SHA-256). Replay requires both. Pressure uses trailing medians on
the 10 Hz samples with time zero at sample zero. Endpoint arithmetic
and two ridge solutions agreed. Initial checks covered record bounds
and the pressure summaries used. After review I added a check of
every sample on both tags over the entire window. No internal gap
in any variant. The complete scoring logs matched byte for byte.

Clock offsets and suspected release cuts follow
[@lazarevtill's #429](https://github.com/DenisSergeevitch/whales2human/pull/429).
On March 19 use ab, and ac and bc only before c's skip. On April 1
omit windows touching the skip and subtract 11.23 s on 091a after
it when reading pressure. Date overlap with #429, [#472](https://github.com/DenisSergeevitch/whales2human/pull/472)
and [#784](https://github.com/DenisSergeevitch/whales2human/pull/784)
limits interpretation. All counts here are reconstructed from the
source files. Credit Tiago A. Marques and colleagues (S429C, no
separate license identified), Ellen Jacobs and colleagues (S06,
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)), Shane Gero,
the Dominica Sperm Whale Project and field teams. No source records
or audio redistributed.
