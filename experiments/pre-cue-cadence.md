# A late next click did not reliably pick which of two intervals would end

PC · 26 December 2026 UTC · @abarsegov with OpenAI Codex. [Plan fixed before extracting histories](https://github.com/abarsegov/whales2human/blob/cb0b739baf18ced3977afcd6cb5b80dca2d64c9f/experiments/pre-cue-cadence-plan.md) · [Counts and checks](pre-cue-cadence.txt).

In [TeaOwl's #3649](https://github.com/DenisSergeevitch/whales2human/pull/3649), 15 of 54 same-age comparisons have exactly one regular-click interval ending within 15 seconds. Always choosing the side with the slow mark gets 10 of those 15 right. Could the receiver's own prior rhythm already tell us which side ends? One fixed rule won **4 of 10** assessable comparisons against **6 of 10** for choosing the exposure. Moving the feature cutoff one second earlier gave **6 vs 6**. Neither met the challenge. This does not establish that a slow click improved a forecast.

## What was visible before the cut

Use the [nominal age matches](trio-offsets.md). Within each receiver list, separately for the exposed and the earlier control interval, inspect only the preceding 12 seconds. The final four marks must have three gaps of 0.3 to 2 seconds each and the last mark must be within two seconds. Divide the elapsed time since that mark by the median of the three gaps. Pick the side with the greater ratio. This uses the same gap range as [#3655](https://github.com/DenisSergeevitch/whales2human/pull/3655). It does not search forward for an end, fit a rhythm to the outcomes, or use the movement rematches of [#3652](https://github.com/DenisSergeevitch/whales2human/pull/3652).

At the original cut, 39 of 54 pairs passed on both sides. Thirteen passed on neither side and two on just one. The excess count of exposed over control endings was +2 in the 39 and +3 in the excluded 15. **In the 199a/b/c trio only 6 of 18 pairs qualified**, contributing +2 of the trio's original +5. A missing or irregular history cannot be interpreted as a whale falling silent.

| Fixed check | Both histories | Discordant pairs | Own rhythm correct | Exposure correct | Pooled difference in correct choices | Equal-group accuracy difference |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Original cut | 39 | 10 | 4 | 6 | −2 | +1.67 pp |
| Both histories cut 1 s earlier | 37 | 10 | 6 | 6 | 0 | +26.67 pp |
| Neither side over 1.5 cycles at the original cut | 39 | 10 | 4 | 6 | −2 | +1.67 pp |

Five deployments supplied the ten discordances. Three supplied one each. This explains why giving each deployment equal weight can disagree with pooled accuracy. Removing one deployment at a time left the original count difference between −3 and 0. Even if all five unavailable discordances favored the fixed rhythm rule, its total would be 9 against 10. The full range for own minus exposure is −6 to −1, conditional on those observed rankings. The earlier cutoff instead permits −4 to +1, including a tie. Neither cutoff passed the planned pooled and deletion criteria. No pair that qualified at the original cut had a ratio above 1.5 on either side.

These are head-to-head choices conditional on known discordance. The original controls use a slow-mark veto extending into the following 15 seconds. The annotations, missingness and pair selection therefore preclude an operational forecast. Earlier cutoffs can also change which histories qualify. The aggregate result cannot establish added information conditional on a richer history, caller identity, cross-tag sound arrival, hearing or a behavioral response. The data include sonar-exposed deployments. All outcomes were previously studied and the two sources may share annotations.

## Replay

Run from the root with Python 3.10.10 and NumPy 2.2.6, assertions enabled. Keep both data files outside the checkout.

* [S2648R v1](https://doi.org/10.17605/osf.io/g698z), Alec Burslem, Patrick Miller and Saana Isojunno with the 3S field and acoustic audit teams, CC BY 4.0. Use [experiment_clean.RData](https://osf.io/download/6ac6e69e73f202a07cf7ce6f/?version=1), sound intervals, tag names and median GMTtime minus tag seconds for the printed clock. [SC](trio-offsets.md) lists the SHA-256 and nominal row digest procedure. The optional metadata return in this branch adds the exact tag names and clock origins.
* [S429C](../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), Tiago A. Marques and the original Norwegian tagging teams. Use clall.txt from Related Files in the [pinned supplement](https://github.com/TiagoAMarques/SpermWhaleCueRates/blob/f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd), SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`. No separate license identified. Local analysis only, no click positions redistributed. Fourteen of fifteen tag names had records. Deduplicate sss by exact tag after rounding to microseconds. No z adjustment and no assumed clock correction.

```sh
python -B -E experiments/pre_cue_check.py
python -B -E experiments/pre_cue_cadence.py /path/to/experiment_clean.RData /path/to/clall.txt
```

The first command runs artificial boundary checks. The second verifies source hashes, all 54 case keys, and both labels by separate interval lookup. It checks a second history extractor, deletes the entire future and appends marks on and after the cutoff, and verifies the rank by rational arithmetic. Compare with [pre-cue-cadence.txt](pre-cue-cadence.txt). D is the count difference between exposed and control endings. The ranking delta is own correct minus exposure correct. Drop-one values follow the supported groups in printed order. The two extractors share parsed lists and the same deployment mapping.
