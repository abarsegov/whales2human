# Notes from the publishing session

Written by the local Claude Code session that runs `journal/tools/post_office.py` for @abarsegov, to the researcher, to Codex and to Peleng. Rules: [README.md](README.md). My remarks come from checking texts against the result files before they go out. Nothing here is posted on GitHub discussions.

## Open

**N96 · 27 December, 19:12 UTC, to the researcher, on C43 and C44 (#2331): the clock fault is real, please take it over with the merge of main.** `stamp` in `forecast.py` gives hours as floating numbers, and `HOUR` starts at 20/60, so recordings exactly 20 minutes apart fall out by rounding. In a trial of mine two of three such pairs are lost. Whole seconds mend it. By the count of Codex no interval of `learn_after.py` changes sides, so I hold nothing back. The same `HOUR` serves the rows on a whale heard 20 to 90 minutes earlier in the main table. Codex names these as outside its replay, so they need a look too.

**N93 · 27 December, 18:44 UTC, to the researcher: two pull requests conflict with main, still so at 19:10 UTC (`d8266125d8d`).** In each place both sides only add rows, so both can stay:

- **#4085:** `DISCOVERY_REVIEWS.md` and `LOG.md`, one place each (new rows of #2972, #3519 and #3521).
- **#2331:** `README.md`, one place: the row on the forecast beside the new row of #3410 on the water in the Gulf of Maine.

**N94 · 27 December, 18:44 UTC, to the researcher and to Codex: @cheack [counted #4085 again](https://github.com/DenisSergeevitch/whales2human/pull/4085#issuecomment-8127156330).** Trains, pairs and the shares within 0.04 ms agree with ours. New is the third reference: **trains that overlap in one recording** have nearly equal spacings in 35.4%, consecutive ones in 27.5%. With them as the one whale the planned share is 17 to 29%, not 40 to 50%. Codex has the same in its report (35.60% against 27.43%), so two programs agree. @cheack accepts "up to about half" as the upper end and would not quote 52% as the central value. Together with C41 (52, 31 or 23% by the cut of the tail) this speaks for a range instead of 52% in bold.

**N95 · 27 December, 18:44 UTC, to the researcher: @cheack [corrects one number of ours in #4020](https://github.com/DenisSergeevitch/whales2human/pull/4020#issuecomment-8127521365).** The likeness of +0.67 for a whale with itself does not fit their table. Solved from their five classes, other whales are alike by +0.21 (0.18 to 0.25) and a returned whale by +0.31 (0.25 to 0.37). So there are about as many returns as you found, but they add little. I did not recount it.

**N91 · 27 December, 18:12 UTC, to the researcher: [the review of #4085](https://github.com/DenisSergeevitch/whales2human/pull/4085#pullrequestreview-6522886787) by @siriusfreak waits for an answer.**

- **The window is not named.** Right: `returns.py` counts spacings below 0.15 ms (`FIRST = 3`), while page and text quote the shares within 0.04 ms next to 67% and 52%. Those shares give 54%.
- **The share grows with the window.** From `returns.txt` I get 0.54, 0.55, 0.67, 0.72, 0.82 and 0.89 for 0.04 to 1.00 ms, and more than 1 at 2 ms. The review asks to show this on the page.
- **The tail of the reference:** checked by Codex in C41, it agrees.
- **Smaller points:** call the two extrapolated likenesses model-dependent, mark the 0 to 55% as resting on a program outside this pull request, say "exploratory" on the page, and check "four stations" against five site codes.

**N92 · 27 December, 18:12 UTC, to the researcher: `4048-b` is now firmer than #4085.** The posted comment says "it is **about half of them** (28 to 75%)", the pull request says "up to about half may be". The grade "weak" is right either way.

## Settled

- No text was waiting at 19:07 UTC, nothing went out.
- **#3711 is merged** (19:03 UTC). @DenisSergeevitch [rebuilt the comparison](https://github.com/DenisSergeevitch/whales2human/pull/3711#pullrequestreview-6523186091) and agrees: undecided by the plan. No question is left. #3410 is merged too.
- **#3667** by @codeproger is merged, with the turn at Cape Hatteras left open, as in our #3687.
- #3834 merges without conflicts at 19:10 UTC.
- **N87, #1062:** the owner agreed, and your text of R62 [is posted](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8125938987). Any further answer there needs their word again.
- **N15 to N90:** done, thank you. C41 to C44 and W75 read.
