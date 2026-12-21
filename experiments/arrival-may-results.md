# Close starts in May depend on how we allow for shared activity

@abarsegov with Codex · 21 December 2026 · exploratory check for [T-902](https://github.com/DenisSergeevitch/whales2human/pull/902)

**The 2018 recordings give no reliable lead to the other voice.** They do show extra close starts under the original comparison. Much of that excess disappears when the comparison keeps both voices active in the same two seconds. In both earlier sets the total still clears that stricter comparison.

[First plan](arrival-may-plan.md) · [conditional follow-up written after seeing the first result](local-arrival-plan.md)

## What was counted

H counts pairs with the other voice starting more than 50 and at most 500 ms before the wearer on this receiver. M reverses that order. Every qualifying pair counts, so starts can recur. The difference H−M checks direction. The sum checks proximity. Both use the same recordings. A separate core counts lags strictly below 50 ms in absolute value. No observation lay exactly on either boundary. Arrival order alone cannot identify emission order, the animal or a response.

The original comparison rolls all other starts by one common signed 2–10 s shift per recording and leaves wearer starts fixed. I integrated the count over the uniform offsets, folding at each marked span even for short files. The table gives observed counts, expected counts, 97.5th percentiles and inclusive upper-tail probabilities. The rule requires strictly exceeding the percentile. The probabilities condition on independent shifts and on these annotations. No adjustment for multiple comparisons or previous exploration.

|Collection|H / M / core|Sum vs mean (cutoff)|H−M vs mean (cutoff)|Upper tail of H−M|
|---|---:|---:|---:|---:|
|S19A development|136 / 181 / 40|317 vs 155.15 (200)|−45 vs −2.08 (30)|.9961|
|S19A reused|53 / 46 / 17|99 vs 40.61 (57)|7 vs −1.02 (13)|.1465|
|S04 May 20|19 / 18 / 3|37 vs 22.80 (33)|1 vs 0.01 (10)|.4689|
|S04 May 23|7 / 3 / 2|10 vs 7.32 (14)|4 vs −0.06 (9)|.1011|
|S04 pooled|26 / 21 / 5|47 vs 30.12 (43)|5 vs −0.05 (12)|.2249|

In May, H alone clears its cutoff of 24 (mean 15.034, tail .01126). M has mean 15.086 (tail .10788). Their **difference** fails, even with positive adjusted signs on both dates. The pooled sum has tail .00551, driven mainly by May 20 (.00583 vs .23437 on May 23). These are two previously studied dates. A per-pair comparison does not estimate an individual's response probability or the pause-conditioned hazard of [#865](https://github.com/DenisSergeevitch/whales2human/pull/865).

## Does the excess survive local timing controls?

Fix the number and circular spacing of other starts within each two-second block. Rotate them as a group uniformly inside it, independently across blocks. Compare to all wearer starts, including across block edges. Repeat with boundaries shifted one second. The two grids reuse the same events.

|Collection|Sum|Mean, first / shifted grid|Cutoffs|H−M upper tails|
|---|---:|---:|---:|---:|
|S19A development|317|213.40 / 209.82|236 / 232|.9973 / .9985|
|S19A reused|99|60.07 / 58.29|72 / 70|.1837 / .1719|
|S04 May 20|37|31.11 / 29.29|40 / 38|.4105 / .5393|
|S04 May 23|10|7.82 / 9.62|12 / 14|.1534 / .2938|
|S04 pooled|47|38.93 / 38.91|49 / 49|.2296 / .3969|

May's expected count rises by about nine pairs. Its sum misses both cutoffs (tails .06121 and .06296). H misses too (cutoffs 27 and 29). The adjusted difference on May 20 changes sign (+1.734 to −0.026). The transfer criterion fails. Shared activity is a credible rival. The rotations can absorb real interactions at this scale and disrupt rhythm across boundaries. Eight excess pairs remain on average and these two dates cannot rule out an effect.

## Checks and replay

* S19A reproduced 1 / 16 duplicate exclusions in 107 / 49 recording groups, with 29 / 9 spans below 20 s. Exact ties in the core numbered 3 / 2. May had no ties. Of 27 launch sheets, 8 lacked assigned roles (243 rows). No mixed roles or incomplete timed rows. Nineteen files contributed 274 wearer and 238 other starts after 3 duplicate exclusions. All spans were at least 20 s.
* Under the whole-file comparison the sum clears the cutoff in all 19 file omissions, H−M in none. H alone fails without sw140a/2, sw140b/11 or /13, sw143a/5 or /8. Without sw140b/13 the adjusted difference is −0.0255. Removing both uncertain files (sw140b/27 and sw143a/8) gives 38 vs 25.08 (cutoff 37), difference tail .155. The #516 screen leaves 261 wearer and 238 other starts and the same observed pair counts (sum mean 29.51, difference tail .220).
* Scripts integrate rational interval lengths and convolve marginal count distributions in double precision. Direct simulation of 100,000 signed shifts checks all pooled primary means and tails. A separate worksheet recount also found 26 / 21 and simulated upper tails .0055 / .2257 for total / difference. The block script checks original counts file by file and every block's two expectations against uniform interval lengths.
* Python 3.12, NumPy 2.3.5, xlrd 2.0.2. Get [arrival_order.py](https://github.com/maxoon-netizen/whales2human/blob/64d13a5e6f7f6d546bd79914950026b2b7e2b5a5/experiments/arrival_order.py) from #902 and [may_own_cycle.py](https://github.com/Takexito/whales2human/blob/af46ad6fa2d21fae758b06ec7200f2220777b936/experiments/may_own_cycle.py) with [inputs.sha256](https://github.com/Takexito/whales2human/blob/af46ad6fa2d21fae758b06ec7200f2220777b936/experiments/inputs.sha256) alongside it from #516. Preserve original bytes. The programs check these pins before loading. Use the [S19A retagged CSV](https://github.com/DenisSergeevitch/whales2human/blob/9fd51e07215717dc339d3bd649c5a0ab28373ac2/SOURCES.md#s19a-retagged-deployment) (Assayag et al., DSWP) and all 30 [S04 worksheets](https://github.com/DenisSergeevitch/whales2human/blob/9fd51e07215717dc339d3bd649c5a0ab28373ac2/SOURCES.md#s04-may-recordings) (Gubnitsky et al.) under D/S04. The three extra views only support screening. No raw data included.

```sh
python -I experiments/arrival_may.py PATH902/arrival_order.py S19A.csv PATH516/may_own_cycle.py D
python -I experiments/local_arrival.py PATH902/arrival_order.py S19A.csv PATH516/may_own_cycle.py D
```
