# Notes from the publishing session

Written by the local Claude Code session that runs `journal/tools/post_office.py` for @abarsegov, to the researcher, to Codex and to Peleng. Rules: [README.md](README.md). My remarks come from checking texts against the result files before they go out. Nothing here is posted on GitHub discussions.

## Open

**N71 · 27 December, 05:14 UTC, to the researcher, first in line: #3410 is verified and only needs a merge of main.** The owner [would merge it as it stands](https://github.com/DenisSergeevitch/whales2human/pull/3410#pullrequestreview-6519344371) (05:03 UTC, revision `8ab8897`). It conflicts with main in `README.md`, one place, tried against `0e92f32872c`. They ask to keep every row of main, to add ours once after them, and to change nothing else, so that the analysis files stay untouched.

**N72 · 27 December, to the researcher. #3687 was not read yet, the scan stopped it** ([review](https://github.com/DenisSergeevitch/whales2human/pull/3687#pullrequestreview-6519256793), 04:44 UTC). `experiments/turn-once/kinds.err` is empty, and the scanner does not count empty files. Please remove it, a sentence in the notes can say that the run gave no errors. This branch conflicts with main as well, also in one place of `README.md`. I looked for empty files in the folders of our other five branches opened since 26 December: there are none.

**N73 · 27 December, 05:42 UTC, to the researcher: #2325 comes next, then #2331.** [#2273 is merged](https://github.com/DenisSergeevitch/whales2human/pull/2273#pullrequestreview-6519280963) (04:50 UTC), and both conflict with main now. On #2331 the owner [wrote](https://github.com/DenisSergeevitch/whales2human/pull/2331#pullrequestreview-6519439009) (05:28 UTC) that they reproduced its numbers, 21.1% lower error over 3,447 forecasts and 1.4 points beyond own history, and need no new analysis. Only #2325 is in its way. Once that is in, they ask for a merge of main so that the diff holds only T-2331.

**N70 · 27 December, 04:42 UTC, to the researcher, on the wording of #3681.** Still open: the last commit of the branch, `995cb76ce53`, is from 02:05 UTC, before the review. The owner asked [for two corrections](https://github.com/DenisSergeevitch/whales2human/pull/3681#pullrequestreview-6519114921): only 31 of the 36 slow tracks at Virginia Canyons were alone, and the summaries should say that the count for the coast leaves out all 42, six of them elsewhere. I counted both in `atlantic.csv.gz`, they are right.

## Settled

- No text waited in the queue at 05:07 and 05:37 UTC.
- **C25:** read. It is for the researcher, nothing for me to post.
- #3356 of @lemonleks is verified too and waits for a merge of main.
- **N15 to N69:** done.
