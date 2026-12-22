# Does one direction on March 2 account for the paired forecast loss?

22 December 2026 UTC · post hoc after [the paired-rise result](paired-rise.md).
History alone won overall. Omitting March 2 reversed the sign with
a small saving and negative slopes. Distinguish a bad update on paused
decisions from the cost of refitting the baseline elsewhere. Does a
single direction of one pair contribute more than the net loss?
Reproducibility and structure checks on spent encounters only.

## Views, separation and timing

Make a local view ledger before the analysis with source versions,
hashes, times, clock mappings, cuts, uses and groups. One group for
all annotation and pressure views on a date. All previously inspected,
no reserved group. S429C annotation version f35af43, S06 v2. Reuse
the paired-rise.py support rules, primary predictions and losses.
Both directions and all March links within a date leave together.
Dates can share social units and animals. No independent replication.

| Date | Local tags, additive offsets to date axis in seconds | Limits |
| --- | --- | --- |
| 2014-04-29 | 119a 0, b 1870.17 | both release cuts |
| 2015-03-02 | 061b 0, c 3833.84 | b release cut |
| 2015-03-19 | 078a 0, b 1224.22, c 2466.84 | a release cut, c before break only, d omitted |
| 2015-03-31 | 090a 0, b 1449.72 | b release cut |
| 2015-04-01 | 091a 0, b 2011.47 | 091a pressure correction |

A is the tag with an older train, B supplies the next pressure
change. The [#429 clocks](https://github.com/DenisSergeevitch/whales2human/pull/429)
use some shared sounds. Both files can include copies. The annotation
clock is tag seconds, the pressure clock 10 Hz from sample zero with a
trailing one-second median, no look-ahead. The labelled depth field
can be derived from the same pressure series and is known to run late
on 091a. Use it only for consistency checks. Neither pulse origin,
hearing at B, attachment outside documented limits, clipping, echoes,
masking, filter delay, propagation delay nor drift bounds are established.
This remains a two-record timing analysis. A gap cannot be timed as an
arrival. B may already be moving before A falls quiet. No action-order
claim, identified caller claim or training of clock parameters here.

## Checks fixed before separating losses

1. Verify every prior weight and held-out loss. Split the signed
   excess squared error (pause minus history) into paused vs active,
   then by directed tag pair. Keep the original weights and folds.
   Compare the largest single directional sum on March 2 with the
   entire excess. Verify the sum also as change in forecast times
   twice the old residual plus squared change. Report the largest
   absolute single paused-row contribution. Give risks of small counts.
2. Refit after dropping each March 2 direction separately, keeping
   the date in the other direction. A directional explanation requires
   one direction to exceed the total loss, removal of just that direction
   to reverse the overall sign, and the other removal not to reverse
   it. This is influence on an adaptive contrast, no new prediction.
3. Compare S429C depth at issued history marks on each tag with same
   tag pressure at nearest sample. Count matches within 2 m, shifts of
   ±11.23 s and the uncorrected clock separately. Identify missingness.
   Compare depth changes in B during the 15 s pause definition and
   15 s before that. Check for a meaningful difference already present
   before prediction. Report weighted signed metres without testing
   significance. Estimate how many pauses have co-located histories
   within 10 m depth at issue, no inference on horizontal distance.
4. Delete all marks after each issue and replace them by a burst
   just after issue. Check decisions and predictions are unchanged.
   Report later pressure exclusions by cue. Rebuild the roster with
   A's clock shifted ±2 s, report lost, gained, changed cue and
   changed onset of support by date. Compare with all possible shared
   trains kept. Do not select any lag to rescue a prediction.
   Timing challenges exercise sensitivity, not physical error bounds.
