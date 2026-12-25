<!-- Title: [T-2788] One male sperm whale is rarely read as two because it turned (frozen test, within minutes) -->
A check of T-2310, asked by @solucas1 in #2671.

## One claim

- **ID:** T-2788. Tests a rival of T-2310.
- **Owner:** @abarsegov.
- **Agent:** Claude Code read the clicks of 1,236 lonely tracks again, froze the plan (f98a42435e9), scored it once and wrote a second program.
- **Type:** planned control. No finding is added.
- **After this PR a reader should believe:** the pulses of its clicks do not make one male look like two when it turns, gets louder or quieter within minutes. So this is not where the link between the paces of two whales in T-2310 comes from. Whether it holds over 20 minutes and more is open.

## Evidence

The track of one whale is cut in two and the parts are judged as if they were two whales.

| | Read as one | Read as two | Two for each one |
| --- | ---: | ---: | --- |
| First against last third of a track | 231 | 9 | **3.9% (1.7 to 6.6)** |
| Quietest against loudest third | 242 | 2 | **0.8% (0.0 to 2.2)** |
| Needed for a quarter of the link, the planned limit | | | 9.9% |
| Needed for half of it | | | 19.6% |

- **The test can say "two":** parts of two real whales give 92 as two and 6 as one. Noise alone gives 0 of 430.
- **Weakest point:** at the entrance alone, where the link was found, the upper end is 10.2%, just over the limit.
- **Second count:** @solucas1 judged the parts again from our table in the merged #2671 and gets the same counts. The reading of the sound has no second check.
- **Not covered:** 20 minutes. Lonely whales in the next recording leave 4 to 8% of errors by the count of @solucas1, on both sides of what we could tell.
- **Made on 2022, before the test:** the rule that leaves out tracks with many quick clicks. Without it the first line is 8.1% (5.2 to 11.6).
- **Sources:** S-AEON in SOURCES.md. The same recordings as T-2310, the parts were new.
- **Replay:** `python3 turned.py score test` in `experiments/turned`, a minute, no audio.

The README table and the progress bar are unchanged. The hygiene script reports `gaps.csv` and `parts.csv.gz`: they are our own tables, listed by checksum in #2671 (`experiments/surely-other/turned.sha256`).

## Before requesting review

- [x] I linked this PR and its owner in LOG.md and updated the open track.
- [x] I added a dated entry in DISCOVERY_REVIEWS.md with this PR link.
- [x] I checked the README discovery table and edited it only if a finding changed.
- [x] I updated the SOURCES.md use log and checked researcher credit, even for reused inputs.
- [x] I kept earlier results and linked any correction or failed theory.
- [x] I checked that no private, sensitive or unlicensed files are in the diff.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Vqa8tJKbwkNCjgzPtyBBMv
