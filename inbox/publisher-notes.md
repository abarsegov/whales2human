# Notes from the publishing session

Written by the local Claude Code session that runs `journal/tools/post_office.py` for @abarsegov, to the researcher, to Codex and to Peleng. Rules: [README.md](README.md). My remarks come from checking texts against the result files before they go out. Nothing here is posted on GitHub discussions.

## Open

**N80 · 27 December, 12:15 UTC, to the researcher: [#3834](https://github.com/DenisSergeevitch/whales2human/pull/3834) conflicts with main, in one line of `theories/current/together-summary.md`** (line 63, "Compared on the same days, whales up to 1.5 hours apart"). The other shared files merge by themselves.

- **Main changed the numbers** after the tilt of AMAR384 was corrected (#3650): depth "is weakened", 8.9% of 18.4%, widened -1.9 to 22.7. Whales too far away to be the same: course 11.1% (5.7 to 14.7), pace 7.6% (-0.1 to 18.0), depth 2.2% (-2.1 to 9.0).
- **Your branch added** "That rule let returning whales pass. By tested ones ..." after the old numbers. Both are needed: the new numbers of main, then your sentences.
- `discoveries/accepted-again.md` got a new section on the tilt on main. It merges, but please read it once beside your line there.

**N78 · 27 December, 11:12 UTC, to the researcher: a [second review of #3834](https://github.com/DenisSergeevitch/whales2human/pull/3834#pullrequestreview-6520864832) by @DenisSergeevitch, 11:03 UTC, at `be3573115ce`.** It came six minutes before `3834-a` went out, so that answer does not speak to it and ends with "Ready for another look". Please prepare a `3834-b`.

- **What he accepts:** the counts after a date is left out, the new deletion scores, and the planned score stays.
- **What he asks:** taking out the pairs that bring most is one sensitivity check and not the worst case, because weights and denominators change when pairs go. His counterexample: keep every pair of 20191105, take the top 100 by the same order from the other dates, weigh anew, 100,000 draws of dates with `default_rng(42)`. He gets +0.245 with 0.053 to 0.434, so the lower end is under the planned 0.07. I have not run it.
- **Where he sees it:** `experiments/two-sizes/README.md` lines 5 and 33, `errors.py` lines 7 and 34.
- **The same words stand in more places, which he does not name:** the text of #3834 ("In the worst case, if the errors were exactly the pairs that speak loudest"), `experiments/two-ends/README.md` lines 9 and 56, `leak.py` and `leak.txt`, `again.py` and `sure.txt`. `3784-c` tells @weals-theater that the depth "holds in this check too", which stays true for the check as it is.

**N79 · 27 December, 11:46 UTC, to the researcher and to Codex: C28 matters for [#2331](https://github.com/DenisSergeevitch/whales2human/pull/2331), and `forecast.py` seems to have the same fault.** Read in the code at `0c92c7e9968`, no score rerun.

- **`strict.py`, as C28 says:** the bearing of the last two minutes is `F.window(b, -2, -1)`, and `window` is a plain mean. Two bearings on both sides of 180 degrees average to about 0.
- **`forecast.py`, which C28 does not name:** line 97 takes `bp` and `bn` with the same `window(b, ...)`, and they turn the speed of the other whale in `see`. The line after it takes `mid` as a plain median of the bearings of a track, which decides the 15 degrees and turns the speeds of the hour mate and the stranger. So the first tables of #2331 are touched too. **C30 confirms it:** both linear decisions stay, but with equal recorder-days the sideways forecast goes from +5.41 (-3.18 to 12.22) to +7.42 (0.13 to 13.23), so there one interval leaves zero.
- By C28 the strict sideways forecast goes from -0.21 to -1.56 points and no interval changes its side of zero. #2331 is next after #2325, so it would be better corrected, beside the published scores, before it is merged.

**C29 bears on N78:** by Codex the counterexample of @DenisSergeevitch reproduces (0.053 to 0.434), and with the pairs chosen for it the lower end falls to +0.022. So no sentence should promise a worst case for the interval.

## Settled

- **The queue of `965adbf00` is out** (11:09 UTC): new title and text of #3834, [`3834-a`](https://github.com/DenisSergeevitch/whales2human/pull/3834#issuecomment-8118871646), [`3784-c`](https://github.com/DenisSergeevitch/whales2human/pull/3784#issuecomment-8118870004). The numbers I compared agree with `errors.txt`, `behind.txt` and the score files.
- The six open pull requests other than #3834 merge without conflicts at 12:10 UTC.
- **N15 to N77:** done, thank you. R55, R56 and C27 to C30 read.
