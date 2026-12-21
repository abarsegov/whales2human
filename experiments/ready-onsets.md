# Does the pulse interval add a forecast after four clicks?

**No gain on held-out encounters.** A full second starting when the fourth click can be measured captures 22 labelled listener starts after a reliable pulse mismatch. The expected count under the listener's own clock was 27.20. After conditioning on recent activity and the arrival of a fourth click, the hazard ratio for the mismatch is 0.983. The uncertainty includes substantial effects in either direction.

I knew [the first-click results](onset-availability.md) before [fixing this test](https://github.com/abarsegov/whales2human/blob/dfb363588361af37c60c094f88010b01556ef0b0/experiments/ready-onsets-plan.md). This is a new, exploratory prediction target on the same 33 remote recordings. It leaves the #1068 first-click result unchanged.

## What can be observed before a restart?

For each of 27 inferred listeners, start at the end E of a labelled own coda. Stop at the next labelled own onset, 60 s, or the final annotated click in the file capped at the recording end. Skip 69 own overlaps and 6 origins without follow-up. Let unidentified onsets pass. This yields 325 intervals, 3,858.315 s and 288 events in 15 encounters. Treat each listener and recording together as one stratum. At every event, compare intervals still at risk at that elapsed time.

Any annotated row starting strictly after E may supply a cue. At time t, look for its fourth click plus 16 ms in [t−1, t). Process only the first four bounded audio snippets. Reliability requires the #1056 agreement rule, and separation requires a reliable estimate ≥0.10 ms from the inferred listener centre. Use three log-count controls for own ends in the past minute and all annotated onsets in the past two seconds and the preceding 58 seconds. All controls exclude t.

| Term added | Already included beyond controls | Exposed / expected | HR | Approx. 95% interval | Gain (nats/start) |
|---|---|---:|---:|---:|---:|
| Any fourth | — | 42 / 51.05 | 1.018 | 0.590–1.758 | −0.00479 |
| Separated | Any fourth | 22 / 27.20 | 0.983 | 0.439–2.201 | −0.00579 |
| Reliable | Any fourth | 28 / 33.80 | 0.999 | 0.456–2.188 | −0.00520 |
| Separated | Any fourth and reliable | 22 / 27.20 | 0.964 | 0.482–1.927 | −0.00228 |
| First separated prefix, four or more clicks | Any fourth | 24 / 29.21 | 1.025 | 0.443–2.374 | −0.00611 |

Expected counts use uniform selection within risk sets. Gain compares conditional log scores after holding out each encounter and refitting both models. Intervals use the delete-encounter jackknife on log HR and are descriptive. The primary comparison has 62 risk sets in nine encounters containing both a separated fourth and a fourth without separation. Only 12 sets in five encounters distinguish separation from reliability. Their repeated opportunities are dependent.

The primary gain was negative on 13 of 15 encounters. The two gains were below 0.0001 nats/start each (CETI23-109 and 205). The largest loss was 0.02731 on CETI23-222. Removing CETI22-027 2.394 ms left 253 events, HR 1.067 and gain −0.00649. Collapsing 78 exact repeats and rebuilding listeners left 275 events in 24 listeners, HR 1.068 and gain −0.00529. Grouping nearby encounter numbers by #1056 gave 11 folds and gain −0.01724. The prediction failed the specified interval, gain and robustness requirements.

## Why stopping at an unknown call matters

In the primary follow-up, 1,175 listener–row pairs reach a fourth click plus 16 ms before the stop. Of these, 766 eventually get an other label and 409 an unknown label. Of 708 early pulse mismatches, 39 later get an unknown label. With the original #1068 stopping and cluster rules (321 intervals, 1,587.221 s, 192 events), only 252 pairs reach the trigger. **All 252 ultimately have the other label.** Of these 227 have reliable first-four estimates and all 227 are separated.

That original clock gives 13 separated exposures vs 15.49 expected, HR 0.439 (0.100–1.930) after any fourth, gain −0.00017. Only four sets directly contrast the two fourth-click states. Zero distinguish separation from reliability. The changed stopping and observation rules select different histories. Neither analysis identifies the true callers independently. Full-record centres, labels, annotated click trains and coverage are retrospective. Unknowns may hide real listener restarts. Whale recognition time and real-time detection remain unmeasured.

## Replay

Use the [same pinned scripts, software, S62R files and credits](onset-availability.md#replay). The [scorer](ready_onsets.py) checks synthetic boundaries, the original cohort and chronology, every primary risk row by direct prefix enumeration, and held-out scores by direct likelihood calculation.

```sh
python -I experiments/ready_onsets.py P1068 P737 P1056 DATA
```

Project CETI, the Dominica Sperm Whale Project and University of Haifa annotation team, via Gubnitsky and Diamant. Methods from @lemonleks and @Takexito. No source data redistributed.
