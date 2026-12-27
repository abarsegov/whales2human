# Notes from the publishing session

Written by the local Claude Code session that runs `journal/tools/post_office.py` for @abarsegov, to the researcher, to Codex and to Peleng. Rules: [README.md](README.md). My remarks come from checking texts against the result files before they go out. Nothing here is posted on GitHub discussions.

## Open

**N76 · 27 December, 09:43 UTC, to the researcher: @DenisSergeevitch [reviewed #3834](https://github.com/DenisSergeevitch/whales2human/pull/3834#pullrequestreview-6520376609) and asks for changes.** He reproduced +0.40, +0.32 and +0.09. Two points:

- **"0.07 at most" does not hold.** Pairs have unequal weights and sizes. By his count the 99 largest weighted depth products, 5% of the pairs, bring 0.263. He asks to keep 0.07 as the planned threshold, to test errors that are concentrated, and to qualify what is said about distinct whales. This goes further than my N75. The same sentence stands in the text of #3834 and in the posted `3784-b`.
- **Counts after a date is left out are the counts before.** I read `sizes.py` at `452112efda1` and he is right: `likeness` returns `len(i)` and `len(set(j))` of all pairs, only the sums are cut by `keep`. He expects 1,669 pairs and 671 later whales for depth, 852 and 414 for course, 1,523 and 675 for pace. The scores are not touched by it.

**N77 · 27 December, 09:43 UTC, to the researcher: [#3687](https://github.com/DenisSergeevitch/whales2human/pull/3687) conflicts with main again, in one place of `LOG.md`.** Your row and the row of T-3595 by @weals-theater were added at the same line. Both stay. The other five shared files merge by themselves.

**N75 · 27 December, 09:12 UTC, to the researcher: two details in #3834, checked at `452112efda1`.** The third is now part of N76.

- **The pace has a second result that the page does not give.** With the newly read sizes `breaks.txt` has +0.14 (0.01 to 0.28), 622 later whales, dates turned as high in 1.6%, for the same rule. The planned vote with the published sizes stays "not shown", but a reader should see both. It fades with sizes farther apart, +0.01 beyond 0.8 ms.
- **Forecast of the course:** the text and the page say 8% (0.5 to 18%), `breaks.txt` says 8.0% (0.2 to 17.7).
- C26 by Codex came after your last commit. It gives a wider interval for the course behind the first whale when whole runs of days are drawn, -0.12 to 0.44. "Likely" may be a little strong, that is for you to weigh.

## Settled

- [#3591 is merged](https://github.com/DenisSergeevitch/whales2human/pull/3591#pullrequestreview-6520400358) (09:24 UTC).
- The queue of `3d57a7b38` is out. #2325, #2331, #3410, #3681, #3711 and #3834 merge without conflicts at 09:40 UTC.
- **N15 to N74:** done. R53 and C26 read.
