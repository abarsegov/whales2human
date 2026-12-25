<!-- Title: [T-3016] Our four planned tests on shared depth stand with another person's shape and vertical of the recorders -->
Uses the shape, vertical and lean of each recorder from #2986 by @lemonleks, copied with credit. It stands alone and needs no other PR.

## One claim

- **ID:** T-3016. Adds to T-1257, T-2097 and T-2559.
- **Owner:** @abarsegov.
- **Agent:** Claude Code froze the plan before any new depth was worked out (e6f13b2bc99), made the tracks again from our click tables, and ran the published programs without changing a line.
- **Type:** check of a possible error on known whales and days. No new recordings.
- **After this PR a reader should believe:** the four planned tests on depth that had held do not hang on our own idea of which way is up. One of their seven intervals is at the edge when widened for heavy days.

No README row changes. The progress bar is unchanged. Three pages get a dated note at the top.

## Evidence

| Test | Published | New shape and vertical | Widened for heavy days |
| --- | ---: | ---: | ---: |
| Depth in one minute, 2019-2020 | +0.36 (0.16 to 0.80) | **+0.35 (0.12 to 0.71)** | **0.00 to 0.87** |
| Going up and down together | +0.15 (0.06 to 0.30) | **+0.18 (0.08 to 0.36)** | 0.05 to 0.40 |
| A later whale's depth | +0.29 (0.23 to 0.42) | **+0.23 (0.14 to 0.33)** | 0.12 to 0.37 |
| ... without the two heaviest days | +0.32 (0.17 to 0.46) | **+0.25 (0.09 to 0.39)** | 0.04 to 0.43 |
| ... less the usual course of the day and strangers | +0.29 (0.22 to 0.43) | **+0.24 (0.17 to 0.41)** | 0.15 to 0.47 |
| Depth in one recording, Savannah Deep and Wilmington | +0.43 (0.27 to 0.58) | **+0.38 (0.22 to 0.55)** | 0.18 to 0.59 |
| ... less strangers at the same place | +0.37 (0.18 to 0.54) | **+0.37 (0.19 to 0.54)** | 0.14 to 0.58 |

- **Verdicts:** all four stand by the rules of their own plans. The widening follows @cheack (#2716) and had no vote. Published, none of the seven widened intervals reached 0.
- **Corrected after the review of 18:00 UTC: a third of the pairs of the first test was gone, and we had not said so.** It has 1,153 pair-minutes where we had 1,813, because with the shape of #2986 whales at Blake Escarpment lie 7% further away and many pass the limit of 3,500 m. On the 1,025 pair-minutes that both have, the likeness falls from +0.46 (0.10 to 0.96) to **+0.30 (0.06 to 0.67)**. So "the number hardly moved" was wrong. Test 2 has 11,271 products, before 14,149, and is the same on the common ones (+0.15 and +0.14). `minutes.py score` gives all of it from tables that are now in the PR, one row per whale and minute for both verticals.
- **Scored twice.** The first scores used leans that @lemonleks has since [corrected](https://github.com/DenisSergeevitch/whales2human/pull/2986#issuecomment-8071663889), most of all at Wilmington. Every track was made again, by a plan public in 0c021d884fd before the score. All four tests stood both times. The first scores are kept on the page.
- **Two people, nearly one vertical.** With the corrected leans ours and theirs lie 0.4 to 4 degrees apart at nine of eleven recorders, before it was up to 12. The other two moved in mid-season, and we had one vertical for the whole of it. The echoes do not decide between ours and theirs.
- **WIL2019-532 leans.** In our table its echoes seemed to fit best with the mast upright. @GusevV1987 [counted all echoes](https://github.com/DenisSergeevitch/whales2human/pull/3016#issuecomment-8072702635) and finds none beyond chance with an upright mast up to March 2020, and more than twice chance with the lean. With all masts at Wilmington upright three tests hold (for test 2 the comparison with strangers is now in), and the last is +0.27 (-0.07 to 0.59) less strangers, "held, but may be the place".
- **"Going up and down together" has another problem:** it leans on days of other animals, which is a [question of its own](https://github.com/abarsegov/whales2human/blob/claude/which-animal/experiments/which-animal/README.md).
- **Weakest point:** same clicks, same tracker, same days. A score on the tracks @lemonleks made from the sound would say more.
- **Not in a test:** AMAR384 of Blake Escarpment, which tilted in autumn 2019 (#2968).
- **Sources:** SADEON in SOURCES.md, no recording read again.
- **Replay:** `experiments/README.md#shared-depth-with-another-vertical`, three minutes, numpy, no sound. From the click tables less than half an hour.

## Before requesting review

- [x] I linked this PR and its owner in LOG.md and updated the open track.
- [x] I added a dated entry in DISCOVERY_REVIEWS.md with this PR link.
- [x] I checked the README discovery table and edited it only if a finding changed.
- [x] I updated the SOURCES.md use log and checked researcher credit, even for reused inputs.
- [x] I kept earlier results and linked any correction or failed theory.
- [x] I checked that no private, sensitive or unlicensed files are in the diff.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Vqa8tJKbwkNCjgzPtyBBMv
