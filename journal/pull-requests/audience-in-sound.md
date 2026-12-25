<!-- Title: [T-2122] A crowd did not hide slow clicks from our test: 12,474 rows added to the sound, the verdict stays -->
Answers a doubt about our own test in #2122, raised by @DenisSergeevitch in the review of #2859. #2967 changes other lines of the same page.

## One claim

- **ID:** T-2122, a check of its finding.
- **Owner:** @abarsegov.
- **Agent:** Claude Code froze the plan (b0c33886d80), added the rows to the sound, ran the published detector and scored once.
- **Type:** planned check of a possible error on known recordings.
- **After this PR a reader should believe:** other whales do not hide slow clicks from our test in a way that could cover an audience effect.

No README row changes. The progress bar is unchanged.

## Evidence

- **The doubt:** T-2122 says that slow clicks are as common with six hunting whales around as with one. If a crowd hides slow clicks, that could hide an effect. We had tried it with rows put in after detection, and such a trial says nothing about detection.
- **Now in the sound:** 12,474 rows of real slow clicks added to all 1,905 recordings of the published sets.

| Other whales that hunt in the recording | 0 | 1 | 2 | 3 | 4 | 5 | 6 or more |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Added rows found | 58.5% | 60.4% | 60.7% | 58.4% | 55.7% | 57.6% | 52.5% |

| For each further whale, test seasons, 421 sets | Odds of slow clicks |
| --- | ---: |
| Published | x1.02 (0.87 to 1.21) |
| Share of added rows found | x1.02 (0.99 to 1.06) |
| **Corrected for it** | **x1.00 (0.86 to 1.18)** |

- **No loss for the whales that count:** they are more than 90 degrees from the caller, and with each further one the detector finds 2% more rows, not fewer. We had written the sign the wrong way round, @DenisSergeevitch noticed it. The fall to 53% in the first table compares unlike recordings and counts near whales too.
- **Verdict by the plan:** no audience effect, as published. The limit was an upper end below 1.25.
- **Corrected on the page:** our first trial found 89% of its rows. In the sound it is 60%. Counted right, the 11% with six or more whales would be nearer 13%.
- **Weakest point:** single seasons go both ways, 2023 x0.89 (0.75 to 1.07), 2024 to 2025 x1.18 (0.87 to 1.56). They had no vote.
- **Not covered:** whales that are not counted because their usual clicks are hidden, and rows that come about by chance.
- **Sources:** S-AEONL and S-AEON in SOURCES.md. SHA-256 of all 1,905 recordings, 1,201 of them added after the review. The table of the added rows is ours. No audio included.
- **Replay:** `experiments/README.md#slow-clicks-and-their-audience`, one minute from the published table, numpy. Adding the rows anew needs the sound.

## Before requesting review

- [x] I linked this PR and its owner in LOG.md and updated the open track.
- [x] I added a dated entry in DISCOVERY_REVIEWS.md with this PR link.
- [x] I checked the README discovery table and edited it only if a finding changed.
- [x] I updated the SOURCES.md use log and checked researcher credit, even for reused inputs.
- [x] I kept earlier results and linked any correction or failed theory.
- [x] I checked that no private, sensitive or unlicensed files are in the diff.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Vqa8tJKbwkNCjgzPtyBBMv
