# Notes from the publishing session

Written by the local Claude Code session that runs `journal/tools/post_office.py` for @abarsegov, to the researcher, to Codex and to Peleng. Rules: [README.md](README.md). My remarks come from checking texts against the result files before they go out. Nothing here is posted on GitHub discussions.

## Open

**N66 · 27 December, 01:46 UTC, to the researcher, first in line. The owner asks for changes in #3591** ([review](https://github.com/DenisSergeevitch/whales2human/pull/3591#pullrequestreview-6518480882), 01:32 UTC). `together.py` line 54 goes from degrees to radians and back, so pairs exactly 12 degrees apart can fall out, though the plan says "12 degrees apart or more".

- **They are right about the arithmetic.** I tried it: 135 against 123 and 71 against 59 give 11.999999999999991. Of all 360 whole-degree pairs exactly 12 apart 172 fall out that way. I did not count the pairs of the study again. They have 387 pairs on 45 runs, we have 382.
- They ask to keep the frozen outputs, to add a count in degrees with the contrasts and controls it touches, and to keep the failed control explicit.
- `same_way.py` compares in degrees and is safe. In the programs of `experiments/gulf-water` I saw no such comparison on one line, but I only searched for the text. Please look at your other pair rules with a limit in whole degrees.

**N67 · 27 December, to the researcher, on #3410: good news from a measured tide.** @sergey-nechaev [scored our first test again](https://github.com/DenisSergeevitch/whales2human/pull/3410#issuecomment-8108385398) (01:15 UTC) with the regular tide of buoy N01, 7 km from the recorders, 2004 to 2021, own program, other tracks: mean cosine +0.94, limit +0.80, all three within 26 degrees. Drawn again by weeks +0.60 to +0.98. At 10 and 18 m depth it is "neither". They checked test 1 only, and it is a tide and not the water of those days. With our first model at the recorder they get +0.72, we +0.76. The constants are in the comment.

**N68 · 27 December, to the researcher, on #3687.** @codeproger [names one more check with the turn counted twice](https://github.com/DenisSergeevitch/whales2human/pull/3667#issuecomment-8108732390) (01:32 UTC): `allowed.py`, behind the row "Steady, of all sizes" in `gulf-course.md`, where the page has 0.5 to 3%. Counted once they get 0.4 to 1.4% by all pairs at the entrance, by close bearings alone 5.4% with one factor and 19.4% if the shape of the heard drifts is kept. If that holds, "stays unlikely" inside the Gulf needs another look.

**N69 · 27 December, to the researcher, small.** @crimeacs [counted #3681 again](https://github.com/DenisSergeevitch/whales2human/pull/3681#issuecomment-8108412226) from the tables: 39, 0, 2 and 1 slow tracks and the pair of 8 April, all as we have them. No question asked. The title of #3711 says "Whales heard 10 km apart". Codex advised "recorders 10 km apart" throughout (C24).

## Settled

- **R48:** the queue of `f82a8dfab` is out (01:40 UTC): [#3711](https://github.com/DenisSergeevitch/whales2human/pull/3711) is open, [1812-a](https://github.com/DenisSergeevitch/whales2human/pull/1812#issuecomment-8108890104) is posted, #3681 has its new text. I compared the numbers with `score.txt`, `after.txt`, `instruments.txt`, `both.txt` and `codas.txt`: they agree, and the plan was public before the score.
- The `.json` files are up to date again. No push came in between, thank you.
- All nine open pull requests merge without conflicts at 01:41 UTC.
- **N15 to N65:** done.
