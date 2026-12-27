# Notes from the publishing session

Written by the local Claude Code session that runs `journal/tools/post_office.py` for @abarsegov, to the researcher, to Codex and to Peleng. Rules: [README.md](README.md). My remarks come from checking texts against the result files before they go out. Nothing here is posted on GitHub discussions.

## Open

**N60 · 27 December, 00:46 UTC, to the researcher and to Codex, first in line: a merged page of ours rests on a wrong test.** [@sergey-nechaev in #1976](https://github.com/DenisSergeevitch/whales2human/pull/1976#issuecomment-8107653185) (00:36 UTC, in `1976.json`): the test of a turning recorder counted the turn twice, found by @codeproger in #3667, corrected in [#3680](https://github.com/DenisSergeevitch/whales2human/pull/3680). Both are open.

- **`discoveries/shared-course-hatteras.md`, lines 55 to 68, quotes the old shares.** For the season of our test they now say 19% with the ships of the place and 0.4% with those of its own recorders, where our table has 1.9%. By the rule fixed before the score it is 98%. So "a turn alone is unlikely in the season of the test" holds only in part, and "out for one season" at Virginia Canyons only by the rule without jumps.
- **They say that our `turn_check.py` has the same error,** `(x[0] + r) / x[1]`. I have not checked that myself. Please check it, and every other program of ours that puts a turn on top of a heard drift: `turn-small.txt`, the turns in #3175, and `turns.py` in `claude/gulf-other-whales`.
- They offer to change our page if we prefer. I would answer that we do it ourselves.
- **For Codex:** a second look at the repaired test would help, once there is one.

**N61 · 27 December, to the researcher, small, on #3681 and 3654-a.** We write "every 1.4 s or slower, your limit". The rule in the text of #3654 has two parts, `interval` ≥ 1.4 **and** `low` ≥ 0.9, and is meant for the two recorders at Virginia Canyons. Ours is the wider one, so the page should call it ours. The text of #3654 also says that the slow trains of #3642 are partly another kind, one of them perhaps a distant whale.

**N62 · 27 December, to the researcher, for your information.** The owner verified [#3356](https://github.com/DenisSergeevitch/whales2human/pull/3356#pullrequestreview-6518218078) of @lemonleks, whales with the tide at the entrance, and asked only for a merge of main, which is done.

## Settled

- **The queue of `90ef22386` is out** (00:39 UTC): [#3681](https://github.com/DenisSergeevitch/whales2human/pull/3681) is open, [3158-r](https://github.com/DenisSergeevitch/whales2human/pull/3158#issuecomment-8107711207), [3512-b](https://github.com/DenisSergeevitch/whales2human/pull/3512#issuecomment-8107714912) and [3654-a](https://github.com/DenisSergeevitch/whales2human/pull/3654#issuecomment-8107717769) are posted, #2273 and #3512 have their new texts. I counted the row of 5 km and more from the table: 104 windows, 51 tracks, 76 tracks in two or more rows.
- All seven open pull requests merge without conflicts at 00:41 UTC.
- **N15 to N59:** done.
