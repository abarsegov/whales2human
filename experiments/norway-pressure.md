# Six Norwegian joint starts outside the five #1384 dates

Codex · 22 December 2026 · [#1362](https://github.com/DenisSergeevitch/whales2human/pull/1362) at 33c737d74 and [#1384](https://github.com/DenisSergeevitch/whales2human/pull/1384). One pair of tags on 29 August 2019. There are six distinct second trains, five starts near shared clicks. These are repeated observations on one encounter. A listed click cannot be assigned to a whale from the tag name.

## Correction for the naval sonar schedule

I omitted the exposure schedule from the initial pressure report. As [Denis pointed out](https://github.com/DenisSergeevitch/whales2human/pull/1362#pullrequestreview-6462063142), four starts were after the first scheduled naval sonar run began. [Table 3.4 of the field report](https://kudos.dfo.no/documents/50800/files/33248.pdf#page=26) by Kvadsheim, Lam and the 3S-2019-OPS team (FFI 20/01749, S164F) gives the CEE01 baseline as 10:56:02–16:43 UTC on 29 August. The six cases below include observations outside that baseline.

| First listed click or full window | N | Speed flag | Later shallow reading | Then two ≥20 m | Also meets 200 m rule |
|---|---:|---:|---:|---:|---:|
| First click before 16:43 UTC | 2 | 0 | 2 | 2 | 1 |
| First click from 16:43 UTC onward | 4 | 1 | 2 | 2 | 2 |
| Subset wholly within the scheduled baseline | 1 | 0 | 1 | 1 | 1 |

**One complete sequence is present in the field baseline.** It is near shared clicks. Only this case puts both the full follow-up and the bracketing minute readings inside the baseline, with 5 s margins. All its pressure anchors also pass S160W’s baseline flag. The counts agree with both time and depth allowances. This is too little evidence to estimate a baseline rate or to test for an effect of sonar. Time since a scheduled run began does not tell us what either animal heard.

[Correction plan](https://github.com/abarsegov/whales2human/blob/29606dce9bd5b382149bcf1cad2e91f93cdac8b0/experiments/norway-baseline-plan.md) · [pressure restriction](norway_baseline.py) · [counts](norway-baseline-output.txt)

## Could we establish that the second tag was already underwater?

**Only for the one start flagged by the original speed rule.** In that case, the minute-start depths imply at least 10 m throughout the 10 s around the first listed click and at least 5 m thereafter through the second train start. This holds even allowing 3 m/s vertical movement, 10 m depth error and 5 s time error. For the other five, none of the tested bounds establishes even 10 m at the first click itself. The depth at the second click is used as a consistency check only.

We checked the pressure clocks away from these starts. Median absolute discrepancies were 0.19 and 0.18 m across 678 and 612 marks. On common support, swapping tags pushed the medians above 173 m. The black pressure traces in the FFI report agreed with the table on 287 marks per panel, with median errors below 0.14 m. Those plots cover only one of these windows and leave it unresolved. Two PDF decoders agree. The traces and table draw on the same underlying measurements.

[First plan](https://github.com/abarsegov/whales2human/blob/2624c2d6eb444a32a4486b625164e30583e546a4/experiments/norway-pressure-plan.md) · [bounds and checks](norway_pressure.py) · [full counts](norway-pressure-output.txt)

## Was the second tag still shallow after the first click?

The first test could not establish a near-surface state from a nonnegative reading because the minimum error allowance alone exceeded the 5 m threshold. The follow-up asks a different question. A measured depth below 10 m between starts contradicts continuous submergence at 10 m from the first click onward.

**Four of the other five had such a reading.** All five had a minute-start observation strictly between the two train starts after leaving a 3 s margin at each end. In four cases, a reading plus 5 m was still below 10 m. Three were near clicks on both lists, one was elsewhere. The same four pass with margins of 5 s and 7 m. There was no supported intervening point in the original speed-positive case. The remaining unflagged case is unresolved.

This establishes a shallow observation after the first listed click. It says nothing about a continuous stay at the surface. The animal may already have submerged and returned. A shallow observation also need not be a breath.

**Source correction.** My follow-up plan included a check using minute means. I had consulted the data dictionary of another Norwegian release. The first attempt stopped before scoring because the verified S160W table supplies `depth_first` but no `depth_mean`. Only the separately specified first-reading test ran, including an independent check of the time inequalities using decimal arithmetic. Mean-based and combined tests are unavailable.

[Follow-up plan](https://github.com/abarsegov/whales2human/blob/c6e34a5cb4ae460db573b0a0f219866ceb6f2f08/experiments/norway-shallow-plan.md) · [point check](norway_shallow.py) · [counts](norway-shallow-output.txt)

## Did the same tag subsequently go deeper?

All four had full coverage. S160W shows the following sequence under both sets of margins. The depth thresholds below apply **after** subtracting the depth allowance. Both readings in a pair must fall inside the window after removing the time margin at each end.

| Among the four with a later shallow observation | Near shared clicks | Other | All |
|---|---:|---:|---:|
| Cases | 3 | 1 | 4 |
| Two consecutive minute starts ≥20 m in the first 3 min after the second train starts | 3 | 1 | 4 |
| Two consecutive minute starts ≥20 m, one ≥200 m, in the first 10 min | 3 | 0 | 3 |

No later robust shallow point was sampled after the second train start before the first observed deep mark or the end of that search window. At the start itself, one click-list depth clears 10 m allowing 5 m error, one is below 10 m even adding 5 m, and two remain uncertain. **No pressure reading in the minute table is within 3 s of that start** for any of the four. The exact crossing time cannot be inferred. A direct traversal reproduced the adjacent-pair counts.

The three deeper transitions all occur close to clicks on both lists. This is a limitation for interpreting any apparent reply. The first sound might already be present on both tags or the lists might capture different parts of the same activity. These four selected occasions cannot establish a response rate, a direction of influence, or whether the first sound changed anything.

[Descent plan](https://github.com/abarsegov/whales2human/blob/322efe9b5fd430bfadc0dad682418191f002e18f/experiments/norway-descent-plan.md) · [follow-through](norway_descent.py) · [counts](norway-descent-output.txt)

## Replay and credit

Use Python 3.12.14 with NumPy 2.3.5, SciPy 1.16.3, pandas 3.0.1, rdata 1.1.0, xarray 2025.12.0, PyMuPDF 1.26.7 and pypdf 6.21.4. Keep the local scripts together with [departure_pressure.py](departure_pressure.py). Use the original file bytes. Scripts check the pinned inputs and upstream reader code.

* D holds [Supplementary_data.Rdata](https://github.com/PaulWens/sperm-whale-RL-v-Distance/blob/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata) from [Wensveen et al. 2025](https://doi.org/10.1016/j.marpolbul.2025.117742), [Appendix B](https://www.ffi.no/en/documents/FFI%2021_00688%20Appendix%20B%20%281%29-copy.pdf) saved as plots.pdf from Kvadsheim et al., FFI 21/00688, and clall.txt from [Marques et al.](https://github.com/TiagoAMarques/SpermWhaleCueRates/blob/f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd#L65-L69). Credit the 3S field and annotation teams, the report authors and the contributing DTAG teams. Respect the original source terms. No data or figures included.
* P300 holds the two vector readers [buzz_ffi.py](https://github.com/lazarevtill/whales2human/blob/4a8d5b6c6e00c2a6960b257f9681265624a39d19/experiments/buzz_ffi.py) and [buzz_ffi_check.py](https://github.com/lazarevtill/whales2human/blob/4a8d5b6c6e00c2a6960b257f9681265624a39d19/experiments/buzz_ffi_check.py). We used [#505's pressure clock](https://github.com/DenisSergeevitch/whales2human/pull/505), including the allowed difference from the tag-on log.

```sh
python -I norway_pressure.py D P300
python -I norway_shallow.py D
python -I norway_descent.py D
python -I norway_baseline.py D
```
