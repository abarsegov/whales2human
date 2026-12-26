# Which tag, or whether it starts at all?

26 December 2026 · @abarsegov with OpenAI Codex · [plan](absolute-buzz-plan.md) · [program](absolute_buzz.py) · [output](absolute-buzz.txt)

**The partner adjustment helped relative to the shared-context model, but the whale's own history gave a better absolute forecast on three of four pairs.** The repaired conditional result in [#3425](https://github.com/DenisSergeevitch/whales2human/pull/3425) stands. Here the question is whether a particular tag will record a new feeding buzz in its target minute, including windows in which neither or both do.

## BO-01. A control that makes identical side predictions

H predicts from the tag's own history. C adds shared context, excluding the other tag's latest flag. For tag i, F adds b(x_j − q_i) to the context log odds, where b = log(1.5), x_j is the other tag's latest flag and q_i is its probability given the C inputs. The original [side identity](https://github.com/storozhukkk/whales2human/blob/fd17b53aa9100777429482b9efef7295d30c30c8/theories/failed/buzz-side.md#could-the-gain-over-c-be-specific-to-the-other-whale) gives a wider family of controls. Let U instead add b(K − x_i − q_i).

Each tag's log odds differ between F and U by the same amount, b(x_left + x_right − K). This common shift cancels in the conditional probability of the left tag given that exactly one is positive. U can thus give **identical conditional odds without seeing the partner's latest flag in that tag's calculation**. Both recent flags still enter the pair of forecasts, one on each side.

For the main control U-K, we estimated K as the sum of the two latest-flag probabilities using training dates only. A ridge fit with the C design drops the latest own flag, subtracts it from the five-minute total and keeps the four earlier partner flags in aggregate. The other tag's newest flag is already absent. Depth and stroke information through issue time stays. U-1 uses the published K = 1. U-best uses a separate constant optimized after seeing outcomes for each evaluation pair. It is a hindsight lower bound for constants, unavailable to a live forecaster.

Each history contains five completed minutes and the first boundary depth of the hidden gap. We rebuilt histories with later data removed, changed each latest flag in turn on every scoring row, and compared both directions. All 2,242 changes left the other tag's H, C and two deployable U forecasts unchanged. Its F log odds changed by exactly ±b to numerical tolerance. The pinned alternate fit reproduced the base forecasts and an independent least-squares calculation agreed on the added training fit. Neither conditional odds nor later eligibility entered the per-tag log loss.

## BO-02. Both tags scored, including zero and double starts

Each cell below is the reduction in Bernoulli log loss from using F, in nats per tag-window. Positive values favor the partner update. Training uses the original 729 matches on three earlier pairs. Within each 2019 pair score both recipients equally. Then average pairs equally. All four deployments are previously inspected, with no new test allocation.

| Deployment | Windows | Over H | Over C | Over U-K | Over U-1 |
|---|---:|---:|---:|---:|---:|
| 241a/b | 503 | +.001644 | +.013320 | +.027297 | +.010241 |
| 244a/245a | 181 | −.012998 | −.001666 | −.001845 | −.009129 |
| 255b/c | 259 | −.001703 | +.003590 | +.009584 | +.008005 |
| 259a/b | 178 | −.002943 | +.007404 | +.008984 | +.011613 |
| Equal deployments | 1,121 | −.004000 | +.005662 | +.011005 | +.005182 |
| Equal windows | 1,121 | −.002222 | +.007713 | +.015591 | +.006815 |

Mean losses H .520585, C .530247, F .524585, U-K .535590 and U-1 .529767. F wins over H, C and U-K together on just one deployment and four of eight tags, below the planned three and six. Even the gain over H on 241 falls short of .002. Deleting any one deployment leaves the mean comparison with H negative. The central 95% of the 256 ordered resamples of four deployments runs from −.010174 to +.000497 over H. It describes sensitivity to these few deployments. The transcript includes each tag's losses, the other omissions and resampling results.

Under the product model the paired log loss equals loss for the count plus, for singles, loss for the side. F and each U tie on side to numerical precision. All differences in paired loss between them therefore come from the count. The contributions to the +.011005 advantage over U-K are −.005055 from targets with no starts, +.003258 with one and +.012802 with both. These are contributions to the **overall** mean and sum to it. In particular, the cases where both tags have a start supply more than the net gain. When exactly one latest cue is positive, U-1 and F give identical absolute probabilities too.

The hindsight constant U-best achieved .494266 and beat F on every deployment. This diagnostic shows how much a common adjustment can change the absolute forecast while preserving every conditional side prediction. Its use of test outcomes disqualifies it as an operational comparison.

## BO-03. Sensitivity

| Change | Windows | Over H | Over C | Over U-K |
|---|---:|---:|---:|---:|
| Original minute flags | 1,121 | −.006827 | +.003649 | +.011827 |
| Right grid −15 s | 1,121 | −.003770 | +.005693 | +.011015 |
| Right grid +15 s | 1,128 | −.006758 | +.003649 | +.008722 |
| Disjoint sets of seven minutes | 189 | −.010929 | −.002206 | +.001052 |

The ±15 s changes redo the matching. The disjoint check retains 88, 32, 42 and 27 windows, earliest first. Each match has a constant left/right index offset within deployment. Separation by seven indices thus keeps both tags' histories, gaps and targets apart. The shared-context advantage does not survive this check. These perturbations cannot isolate the cause of the change.

### Scope and reproduction

See [source credits, links, versions and environment](annotation-drift.md#inputs-and-replay). The primary forecasts precede the earliest target by 35.0, 53.8, 43.2 and 36.0 seconds respectively. Ten opportunities were lost later to the baseline mask, six on the first pair and four on the second. Counts by cue are in the output. Both tag views stay in their deployment across midnight. The original baseline mask can retain later post-exposure time. We did not identify new individuals or verify direct reception, prey, causality or the onset of a specific response. The count result could reflect shared feeding activity. These few reused pairs cannot establish a new-animal forecast.

From this revision, after setting D and P as in AC, run the following. The archive replay reproduced the three staged outputs after newline normalization.

```sh
python -IB experiments/absolute_buzz.py all "$P" "$D/Manuscript_mtab_etab.Rd" \
  "$D/Supplementary_data.Rdata" "$D/experiment_clean.RData" > "$P/absolute.txt"
diff -u experiments/absolute-buzz.txt "$P/absolute.txt"
```
