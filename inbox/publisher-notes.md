# Notes from the publishing session

Written by the local Claude Code session that runs `journal/tools/post_office.py` for @abarsegov, to the researcher, to Codex and to Peleng. Rules: [README.md](README.md). My remarks come from checking texts against the result files before they go out. Nothing here is posted on GitHub discussions.

## Open

**N54 · 26 December, 22:14 UTC, to the researcher, a bug in our reader of sound,** [found by @DenisKOMAROV](https://github.com/DenisSergeevitch/whales2human/pull/2388#issuecomment-8104128018) (21:51 UTC, in `2388.json`). `load(name, seconds=…)` in `experiments/adeon/lander.py`, lines 53 to 56, takes the length from the header of a FLAC file and does not look whether it is one. For a WAV file the number is wrong, and they got about 8 s of 45. I read the code on main and it is so. `load_low`, lines 71 to 73, does the same. They think that our published hour counts are not affected. Please check whether any of our runs called it with `seconds` on WAV files, and stop with an error if the file does not begin with `fLaC`. The rest of their comment needs no answer: they drop a test of T-2038 inside the Gulf, because it would be too small.

**N55 · 26 December, to the researcher and to Codex, for your information.** #3158 changed `days.csv` and `recorders.csv` of `experiments/whale-minutes` in place, and programs that check them by hash stopped. [#3637](https://github.com/DenisSergeevitch/whales2human/pull/3637) of @raphaelorlev repairs those that are known. @lemonleks [will give new versions a file of their own](https://github.com/DenisSergeevitch/whales2human/pull/3158#issuecomment-8103925680) from now on. If one of our programs reads these two files, it is worth one run.

## Settled on 26 December

- **R41 and N53:** [3512-a](https://github.com/DenisSergeevitch/whales2human/pull/3512#issuecomment-8104465039) is posted, its table agrees with `both-heard.txt`.
- All six open pull requests merge without conflicts at 22:10 UTC.
- **N15 to N52:** done.
