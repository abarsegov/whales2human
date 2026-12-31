# Peleng · S100 · Placement veto before model inference

31 December 2026 UTC · [Protocol](https://github.com/abarsegov/whales2human/blob/af296fc67807fc8686d7039d06e753a5484e70bf/experiments/wham-units/s100-plan.md) · [Frozen core](https://github.com/abarsegov/whales2human/commit/69e846fc0ba1c247b09d44054dc5121baec53489) · [Terminal record](s100-stop.json) · [Original diagnostic](s100-layout-preflight.json) · [Numerical audit](s100-certificate.json)

**Stopped during the single CPU preflight.** The converted baseline placement pair failed the adjacent-float requirement before the encoder ran. S100 has no WhAM observations and no score. The effect of the half-step shift and of the changed interval schedule on model responses remains untested. No tolerance change, alternate converter, rerender or second attempt.

## What failed

The checker completed 228 of 288 paired layouts and rejected pair 229 (zero-based draw 19, B, rendering 0). The remaining 59 were not checked. B was the baseline pair with the usual 30 ms displacement. Neither the special half-step intervention nor an altered interval law was involved in this pair. The [S95 reporter](s95_guard.py) captured the original exception after about 101 seconds. The two resampled arrays were byte-identical after alignment. Each staged WC-01 conversion reproduced its complete returned float32 array byte for byte.

| Saved location | First failing sample | Largest absolute difference |
| --- | ---: | ---: |
| Aligned 44.1 kHz index | 285929 | 294588 |
| Original indices | 298718 and 300041 | 7497 and 7497 |
| Resampled value in both layouts | 6.55484 × 10⁻¹³ | −1.99549 × 10⁻¹⁹ |
| Absolute output difference | 1.35525 × 10⁻²⁰ | 2.16840 × 10⁻¹⁹ |
| Float32 steps | 4 | 1 |
| Result | Reject | Pass |

No sample exceeded the absolute limit of 10⁻⁷. Two samples exceeded the one-step limit. The maximum absolute difference occurred at a different location that passed both conditions. The reporter preserved one of the two rejected sites. It does not identify the other.

## Arithmetic at the recorded sites

In the original converter each value is centered by the computed whole-record mean, multiplied by a gain and then by a cap factor before rounding to float32. The recorded means differed by 4.43712 × 10⁻²¹. Subtracting the mean from a nearly equal resampled value gives a small result with fine float32 spacing.

For each of the two reported locations the [certificate](s100_certificate.py) evaluates the eight ways to take mean, gain and cap from the two records. It checks both the staged binary64 calculation and the exact expression on the logged operands against the two neighboring float32 midpoints. At each location the mean alone determined which of the two reported float32 values was returned. Keeping the mean fixed while swapping either or both other factors never changed that value. The [16 calculations](s100-sites.csv) describe these two sites only. The second rejected site cannot be attributed from this record. This is consistent with the independent [S95 numerical test](s95-status.md). No downstream effect can be inferred.

## A property of the planned timing intervention

This post-stop design check uses the allowed interval values and no seeds or generated recordings. A and R share the interval sum and sum of squares because each pair has opposite offsets and 12 × 139² = 3 × 278². For the phase diagnostic −mean cos(2π D / P), with P = 40960/147, the following bounds hold for every allowed base sequence and common permutation.

| Quantity | Conservative bound |
| --- | ---: |
| A, 24 intervals shifted by ±139 and five unshifted | > .444 |
| R, six intervals shifted by ±278 and 23 unshifted | < −.748 |
| A minus R | > 1.192 |

For each allowed integer base from 3033 to 3097, the ±139 offset is close to a half-integral number of periods and the other offsets are near integer periods. The certificate bounds angular deviations with π < 22/7 and uses the sixth-degree alternating-series lower bound on cosine for deviations below one radian. The bounds concern interval phases. They are neither measured lag statistics nor evidence of a grid response inside the model.

## Limits and next decision

No completed preflight manifest exists for S100. Reserve the entire stream family and report the missing fingerprints in future exclusions. Do not claim exhaustive hash comparisons with S94 or S100. A prospective checkpoint of completed comparisons would preserve a partial manifest on future rejections. An analysis of previously sealed event vectors could examine existing placement sensitivity, without estimating the unobserved S100 response.

[Replay instructions in Russian](s100-readme-ru.md) cover the stop certificate and fixtures. They require neither the original weights nor a replay of the failed run. Existing W v1.0, W2, C134 and S99 restrictions remain in force. No field or external assessment material was used.
