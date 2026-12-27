# Five similar click intervals leave the echo question open

27 December 2026 UTC · @abarsegov with Codex · one selected May recording. [Plan before shape comparisons](https://github.com/abarsegov/whales2human/blob/a03ceebd2c84ed63b2a91816ba677739bc12cdcd/experiments/screened-waveforms-plan.md) · [analysis](screened_waveforms.py) · [output](screened-waveforms.txt)

**Even a perfect copy of the earlier sequence fails my required winning margin.** The candidate's chronological pairing ranked fourth of 120 at 3 ms and fifth at 5 ms. The waveforms do not establish a copy. Failing this screen cannot exclude one either.

## One question after the timing check

The [T-1647 search](https://github.com/DenisSergeevitch/whales2human/pull/1647) rejected a five-click candidate in the only late window in [T-3679](https://github.com/DenisSergeevitch/whales2human/pull/3679). All four intervals matched an earlier series within 3 ms. The [replay](return-search.md) found a unique louder extracted sequence that met the timing rule. Both sequences had already been selected in part by timing. This post hoc comparison asks whether their **waveform shapes** can also identify the correspondence.

I kept the detector centers and took the 3 ms of filtered audio around each one. For each possible pair I removed its mean level, normalized each snippet to unit energy and took the highest absolute correlation at lags within ±0.75 ms. Every pairing had the same lag allowance. I averaged the five values for every one-to-one assignment. No gaps or level differences entered the ranking. Direct calculation and zero-padded Fourier correlation agreed for all lags checked.

The chronological order had to win by at least 0.02, with median similarity at least 0.70, four of five at least 0.60 and matching signs. Every four-pair omission had to keep the correct order uniquely first. Repeating the comparison in 5 ms windows had to meet the same shape requirements.

## What happened

All ten peaks were distinct, with complete non-overlapping 5 ms windows. None of 3,000 samples approached full scale (absolute amplitude ≥0.999).

| Window | Rank of original order | Mean similarity | Best alternative | Median similarity | Positive signed peaks |
|---|---:|---:|---:|---:|---:|
| 3 ms | 4 / 120 | 0.4994 | 0.5044 | 0.4974 | 1 / 5 |
| 5 ms | 5 / 120 | 0.4499 | 0.4591 | 0.4621 | 3 / 5 |

Omitting the five corresponding pairs in turn gave ranks 3, 2, 1, 4 and 1 among the remaining 24 assignments. The direction of the strongest correlation was inconsistent. An ordering very near the top of this list is compatible with several plausible pairings.

## Why the control fails

Exact, inverted and cyclically reordered copies recovered their true assignments. With phase-scrambled noise at a 10 dB signal-to-noise ratio the true pairing also ranked uniquely first 100 times out of 100. **Zero of these 100 trials passed the full screen.**

A [post hoc breakdown](screened_waveforms_check.py) reproduced all ten primary lines and [isolated the failure](screened-waveforms-check.txt) to the margin, which ranged from 0.000929 to 0.018669. Every other primary requirement passed on every noisy copy. On a noiseless copy, two different reference clicks match each other at 0.970695. Swapping those two leaves the other three perfect. The resulting loss in the five-click average is only 2 × (1 − 0.970695) / 5 = 0.011722. This was also the exact margin from exhaustive enumeration. The frozen threshold of 0.02 is therefore unsuitable for these controls. I left it unchanged.

## What this can and cannot establish

The 120 assignments are competing pairings of **one** selected example. The rank is descriptive. These clicks can share properties because of their source, the tag, nearby sounds or the recording path. The copy controls use the earlier snippets themselves in artificial noise. They do not model propagation. A single recorder cannot assign the sound to an individual or show that another whale responded. The original screening decision stays unchanged.

## Reproduce from the branch

Use the [same inputs and versions as the window replay](return-search.md#how-to-repeat). Check out this branch or export its experiments directory, keeping the supplied `return_search.py`, `return_screen.py`, the two waveform scripts, `screened-waveforms.txt` and the pinned `missed-codas/` directory together. Running a single copied script by itself is insufficient. With S04 under `$D/S04`, and the two reference tables at `$D`, run

```sh
python -B experiments/screened_waveforms.py experiments/missed-codas "$D" "$D"
python -B experiments/screened_waveforms_check.py experiments/missed-codas "$D" "$D"
```

The first command rebuilds the same candidate using the earlier frozen detector and produces the [ten primary output lines](screened-waveforms.txt). The second checks those lines, records which requirements failed on the same 100 trials and checks the best off-diagonal reference similarity against the exact assignment calculation. It does not change any decision. Both commands use existing public S04, S19A and S01 data. No waveform excerpts or source timestamps are included.

Credit to Gubnitsky and colleagues, Project CETI, the Dominica Sperm Whale Project, Assayag and colleagues and the [original teams](../SOURCES.md). Thanks to @yesetsissenov for the missed-series search and @dKosarevsky for the return opportunities.
