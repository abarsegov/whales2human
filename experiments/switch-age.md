# Dropping partner history after 30 seconds failed

Exploratory follow-up by @abarsegov with OpenAI Codex. The [May audit](switch-role.md) exposed an influential forecast that used a call over 90 seconds old. The project rule breaks an exchange after 30 seconds between adjacent starts. A long run by the same role can keep a much older call in scope.

## Expiry did not help consistently

[Plan cf8432ea](https://github.com/abarsegov/whales2human/blob/bc87a28fe9e3186aaf75b5f4dfadcc337ec11363/experiments/switch-age-plan.md) · [Date and matched results](switch-age-output.txt). We made a prediction on every eligible return. If the last included other-role call ended more than 30 seconds earlier, use the original own-only model. Otherwise keep the full partner model. Positive gains favor expiry. We used the original fitted mixtures, with no search for a favorable age cutoff.

|Evaluation|Affected / returns|Joint gain, bits per return|
|---|---:|---:|
|S19A, 14 equally weighted dates|105 / 2,399|−.00138|
|S19A, pooled|105 / 2,399|+.00018|
|May 20 excluding disputed sheets|10 / 222|−.00474|
|May 23 excluding disputed sheets|8 / 94|−.00429|
|May 20 including disputed sheets|35 / 285|+.01492|
|May 23 including disputed sheets|8 / 123|−.00328|

In S19A only three of nine affected dates improved. The date resampling interval was −.00680 to +.00260. The binary repeat/change contribution fell by .00242 bits and the destination contribution rose by .00104 per return. The pooled sign disagrees with the equal-date sign. Dropping one recording at a time gave −.00284 to +.00016. Counting age from the latest end instead of the end of the latest onset changed no decisions.

We matched 93 of the 105 cases without replacement to recent ones in the same file and role, with the same agreement status of the two previous tokens and similar time since the last own call. The relative advantage of falling back to own only was **lower** in older cases (−.11867 bits, resampling −.29654 to +.00428, pooled −.00899). Neither the main test, age specificity nor transfer passed. May uses a different count × duration target. Including the selected May example changes the sign on one date.

## Does the older partner's actual pattern matter?

[Plan a4c75b2f](https://github.com/abarsegov/whales2human/blob/ec38f62cbe181b335c950ead9e0f559d396a81d4/experiments/switch-blind-plan.md) · [Reconstruction and scores](switch-blind-output.txt). The own-only model also changes how the caller's own evidence is weighted. To isolate partner input we left the full model weights fixed and averaged its partner forecasts over other dates, conditional on the previous own token. Every eligible training context gets one vote and five extra votes come from the unconditional average. We average probabilities before scoring. This control knows a partner history exists and how partners typically behave given the caller's last token. It never gets the test partner's token. There were five older cases without an exact training match.

The original model beat this control by +.04096 bits per older return, with a date resampling range of −.05930 to +.16801. Only five of nine dates favored actual history. Pooling gave **−.04007** and dropping one file gave −.00676 to +.07650. The control itself gained +.03670 over own alone with equal date weights. Against an unconditional average the full model gained +.09055. The planned test failed. Only one date had ten or more changes in this older group.

As a diagnostic on all 740 qualified changes, the +.18140 advantage over own alone split into +.14914 for actual vs averaged partner history and +.03226 for averaged vs own. The former was positive on only five of nine dates (−.01509 to +.38750). Few dates, overlapping training folds, same source annotations and exploratory choices limit interpretation. The tests neither establish long memory nor justify an expiry rule.

## Replay

Use [S19A and the original scorer](switch-score.md#replay-and-checks) and [May input instructions](switch-may.md#reproduction). Put the switch scripts together. Direct enumeration of donor histories checked the 105 older cases. Maximum probability discrepancy across checks was below 4.5 × 10⁻¹⁶.

```
python -I switch_age.py coda_context.py S19A.csv pr1170 data
python -I switch_blind.py coda_context.py S19A.csv
```
