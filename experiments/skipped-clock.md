# Partial shared clicks do not pin down the 078c jump

I found **no qualifying minute in 264 pair-minutes** across the two sides of the uncertain clock chain on 19 March 2015. This independent check permits missing or extra clicks between matches. It provides no justification for putting a particular number of seconds back into 078c.

I knew the [#429 clock correction](https://github.com/DenisSergeevitch/whales2human/pull/429#issuecomment-7924180692) before [fixing the diagnostic](https://github.com/abarsegov/whales2human/blob/5f60fdd89e5f2966a95ee889ce2d73ce58af7e43/experiments/skipped-clock-plan.md). A shared train can reflect the same clicks being assigned to two tags. The objective here is a timing reference. No whale response was scored.

## Search

Use distinct usual clicks, with a gap over 0.2 s on both sides as in #429. Convert to integer microseconds and add its nominal offsets. Compare a or b with c or d on the late side of the step at 16,346.25 s on c. A missing interval on the c/d chain predicts positive residual a/b minus c/d. Divide later-chain time into nonoverlapping 60 s blocks anchored at the break. Require at least 30 later clicks and 30 counterpart clicks in the span covered by a block and the tested offsets.

For each block search the full set of time differences in the proposed 9–17 s jump interval. A six-millisecond band cannot use one click twice because both streams have gaps above 200 ms. Require at least 15 matches covering at least 20% of the later clicks, then two qualifying blocks at least three indices apart with centres within 50 ms. Keep all qualifying centres. The expanded 7–19 s search is a sensitivity.

| Pair | Eligible minutes | Best count | Largest fraction | Best count, expanded | Recovered plants |
|---|---:|---:|---:|---:|---:|
| a/c | 122 | 12 | 11.9% | 12 | 120/120 |
| b/c | 5 | 8 | 13.0% | 8 | 4/4 |
| a/d | 127 | 10 | 10.9% | 11 | 123/123 |
| b/d | 10 | 9 | 15.4% | 9 | 9/9 |

Count and fraction maxima can occur in different minutes. No expanded window qualified either. The same tags enter several pairings. These minutes do not represent independent observations.

## Attempts to break the check

- On the measured late c/d relationship, a ±4 s search around the reported alignment found a block with 42 matches. The highest fraction was 91.3%. Only **one of 138** blocks qualified, so even this reference did not meet the repetition rule.
- Forty wrong shifts per pair gave 10,721 eligible block scans. One reached 15 matches, but none reached both requirements.
- In 256 eligible blocks with at least 60 later clicks, I copied 20 randomly chosen times to the other list at +13 s with up to 1 ms jitter, removing counterpart clicks within 210 ms first. All 256 planted lags had ≥19 matches in a band containing the true lag. This checks the search under specified conditions. It does not test realistic acoustic masking or guarantee the 20% or repetition criteria. A separate synthetic test recovered all 35 alternating clicks of a 70-click sequence.
- The program verifies the largest count using a second sliding-window calculation and checks timing boundaries.

A real shared train could be too sparse, intermittent or unstable in delay. The negative result supports retaining the [measured stretches only](https://github.com/lazarevtill/whales2human/blob/4ac7c48d7305580a671ae88cd0fec9580018b7c2/theories/failed/next-click.md#078c-skips-too-and-that-touched-this-test) until independent synchronization evidence is available.

## Reproduce

Use Python 3.12 and NumPy 2.3.5. The [script](skipped_clock.py) checks the SHA-256 of the original clall.txt. Follow the [S429C source and credits](https://github.com/lazarevtill/whales2human/blob/4ac7c48d7305580a671ae88cd0fec9580018b7c2/SOURCES.md#s429c-click-times-of-tagged-sperm-whales) for the supplement by Tiago A. Marques and colleagues. Clock and usual-click definitions from @lazarevtill. No source rows included.

```sh
python -I experiments/skipped_clock.py /path/to/clall.txt
```
