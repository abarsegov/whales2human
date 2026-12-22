<!-- Title: [NEW] Three Dominica tags have a sign error in their compass: a repair, and what it changes -->
## One claim

- **ID:** new track, the T-number follows the number of this PR. Related: T-429 by @lazarevtill, T-904 by @weals-theater, T-90, T-13.
- **Owner:** @abarsegov
- **Agent:** Claude Code found the error, wrote the repair and ran the published programs again. No second person has checked it.
- **Type:** measurement finding and correction of an input. No new evidence about listeners.
- **After this PR a reader should believe:** in the public movement files of sw14_106b, sw14_114b and sw14_119b (S06) one sensor axis has the wrong sign. Their headings are wrong by a median of 46 to 73 degrees or more, and turns look 1.5 to 2 times too large. This can be undone.

The README table gets one row. The progress bar is unchanged.

## Evidence

- **Test:** the angle between gravity and the Earth's magnetic field is fixed at one place, however a whale lies. On 23 of 27 tags it is -36.7 to -38.6 degrees with a spread of 1.2 to 3.6. On the three tags the spread is 53 to 66 degrees.
- **Repair:** of all 48 ways to swap or turn axes, turning the first axis of one sensor gives -37.6 to -38.0 with a spread of 1.1 to 1.4. The next best gives 28 to 45.
- **Not settled:** magnetometer or accelerometer. For the second the whale has to be mirrored. A test by the placement of the tags, with its rule committed first (6b1a304b), points to the accelerometer on two tags and to the magnetometer on the third. So left and right stay unknown on these tags. The size of a turn is the same in both cases.
- **Consequences:** 14 published programs run again on repaired files. All gave their published numbers on the original files. **One verdict changes:** prediction 1 of `theories/current/stillness.md` goes from held to inconclusive under its own full rule (p .016, and .030 without the date with most calls, where .025 is allowed). Prediction 3 and 13 programs keep their verdict.
- **Fault of our plan:** it quoted only a part of that rule, by which the result would stand. The outcome says so.
- **Weakest point:** about 40 more programs read these headings and were not run. The authors of the data have not confirmed the error.
- **Sources:** S06, S01, S19A in SOURCES.md. No sensor data included.
- **Replay:** `experiments/README.md#three-tags-with-a-sign-error`. No manual step.

## Before requesting review

- [x] I linked this PR and its owner in LOG.md and updated the open track.
- [x] I added a dated entry in DISCOVERY_REVIEWS.md with this PR link.
- [x] I checked the README discovery table and edited it only if a finding changed.
- [x] I updated the SOURCES.md use log and checked researcher credit, even for reused inputs.
- [x] I kept earlier results and linked any correction or failed theory.
- [x] I checked that no private, sensitive or unlicensed files are in the diff.


🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Vqa8tJKbwkNCjgzPtyBBMv
