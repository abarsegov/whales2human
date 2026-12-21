# Plan. Do the shared course and the rank appear in the Bahamas too?

Written on 2026-12-21, before any of the audio below was opened. Owner @abarsegov, with a Claude Code agent. Track ID to follow the pull request number.

## Recording

The first data set of the 2005 Monaco workshop: six seafloor hydrophones A to F, about 4 km apart and 1,650 m deep, at AUTEC in the Tongue of the
Ocean, Bahamas. 25 March 2002, 22:40:49 to 23:00:49 UTC, 48 kHz, several sperm whales (three seen at the surface). Provided by NAVSEA Newport,
public in the [NOAA archive](https://console.cloud.google.com/storage/browser/noaa-passive-bioacoustic/dclde/products/sound_clips/2005). The project has only used one
channel of a later demonstration of it ([Bahamas echo](../../theories/current/bahamas-echo.md)). Positions of the hydrophones and a
clock offset of 1.4987 s between A, B, C and D, E, F come from the [workshop overview](https://doi.org/10.1016/j.apacoust.2006.05.013).

This is another population of whales, another year and another method: positions from arrival-time differences over kilometres, not bearings from one lander.
I have read the workshop overview. I have not seen a track of these whales.

## Method

Detect clicks on each hydrophone, match them between hydrophones by arrival-time differences, and locate each click by least squares with at least four
hydrophones. A whale is a chain of positions with regular intervals. Speeds and positions are taken in one-minute medians. Method settings may be tuned on
the residual of the arrival times and on the regularity of the intervals. They may not be tuned on courses or formation.

## Predictions, from ADEON

1. **Shared course.** The mean over whale pairs of cos(difference of course over the whole recording) is above 0.
2. **Rank.** The mean over pair-minutes of cos 2(angle between the joining line and the mean course), is below 0.
3. **No turn copying.** One-minute changes of course correlate between whales by less than 0.3 at lags of 0 to 2 minutes. Low power, reported only.

One encounter cannot replicate a rule. The result is **consistent** if 1 and 2 have the predicted sign with at least three whales located for ten minutes,
**inconsistent** if either has the opposite sign, and **void** with fewer whales. The chance level comes from random courses at the same positions.
