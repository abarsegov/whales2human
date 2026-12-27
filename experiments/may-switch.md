# Can the May recordings separate an older outside coda from the wearer's own habits?

27 December 2026 · @abarsegov with OpenAI Codex · exploratory follow-up to [#3730](https://github.com/DenisSergeevitch/whales2human/pull/3730) and [#3768](https://github.com/DenisSergeevitch/whales2human/pull/3768).

**Only six returns met the count test. None matched the older count.** An existing rhythm classifier added three returns, all on 20 May. Only one of the nine had named forms for the whole history and the return. This leaves the proposed delayed match unresolved. The May worksheets lack the original study's type field and do not separate nonwearer voices.

## What was predicted?

Imagine hearing a series from the tag wearer B followed by a series V from outside role A. A's preceding series W had a different count. Neither of A's counts occurred in B's last two series Q and U. Does giving W extra weight help predict the count of B's next listed series X? Each letter here represents one coda. Roles come from worksheet marks, with no guarantee W and V came from the same animal.

[MS-01 plan](https://github.com/abarsegov/whales2human/blob/d5d3a44a19755537042cef64b0e24a55fd718631/experiments/may-switch-plan.md) · [score](may_switch.py) · [independent reader](may_switch_check.py) · [output](may-switch.txt)

We used the [S04 launch set](../SOURCES.md#s04-may-recordings) from 20 and 23 May 2018. All 27 launch and three extra screening file hashes matched. Eight sheets lacked role marks. Nine wearer credits were flagged across tags following [#493](../theories/current/may-join.md). No substitution of a different predecessor or later return for an invalid one. No IPI, intensity or future frequency features. The quality masks use retrospective checks. These dates have already been used in other studies, including [#3283](https://github.com/DenisSergeevitch/whales2human/pull/3283) on the wearer's own history.

The forecast was issued 600 ms after V ended. The target was the first listed B start in the next ten seconds, boundaries included. Among 127 adjacent B,A starts with both histories, 42 were switches, 19 had neither count in B's two recent calls and eight met the full issue rules. Two had no listed B start in the window despite later sheet activity. Neither proves silence. We scored the other six. All scores here are conditional on an observed, usable return.

H assigns half its mass by frequency in all valid calls ending before V started on this sheet, one third to U and one sixth to Q. Keep 90% of H and put the remaining 10% on W, on V, or split it equally. Lower multiclass Brier loss is better. A positive gain means that the W update lowered the rival's loss.

| Date | Issued | Scored | Disjoint | W hits | V hits | H | W update | V update | Split |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 20 May | 7 | 5 | 4 | 0 | 1 | .832823 | .854736 | .799536 | .822136 |
| 23 May | 1 | 1 | 1 | 0 | 0 | .311600 | .401996 | .356996 | .374496 |

Equal-date gains were **−.056155 vs H, −.050100 vs V and −.030050 vs split**. Each fell short of +.005. Omitting one sheet left no second date in one comparison. All defined omissions still favored H. Allowing recent B counts back in yielded nine returns, one W hit and three V hits, with gain −.026960 vs H. This is a different nine from the template test below.

Disjoint counts are maximum numbers of nonoverlapping closed intervals from the earlier of Q and W through the end of X, scheduled within each sheet and then summed. They do not count independent encounters. Both dates fell short of the five-window descriptive floor on counts. This would be thin support even if both had passed.

## Can finer labels change that answer?

[MS-02 plan](https://github.com/abarsegov/whales2human/blob/8eb08749792443d84cab67f0990447ae766a3f35/experiments/may-forms-plan.md) · [bounds](may_forms.py) · [output](may-forms.txt). Specified after the count results.

**Fixed six.** Any type retaining click count still gives zero W hits. Even when no match is possible, changing labels can change how much mass a forecast wastes on a form. For different forms W and V the gain against V is

```text
G = .20 (1[X=W] − 1[X=V]) + .18 (H(V) − H(W))
gain against equal split = G/2 − .005
```

Here Q,U cannot equal either candidate. Of N earlier calls in the frequency term at least W itself has W's form. At most the number with V's count can have V's form. Assign W a unique past label, group all earlier calls of V's count with V and give X a new label. This realizes the per-case upper bound. It allows inconsistent labels between cases and even uses X, so it only shows what is mathematically possible. Checking the constructed probabilities directly gave the same bound. Equal-date upper gains were +.007150 vs V but **−.001425 vs split**. Consequently finer labels alone cannot make the older update beat split on those six observations with these weights.

**Additional cases.** Finer labels can create switches among equal counts or distinguish a recent B call of the same count. With all timing and quality rules intact, giving each call its own form leaves at most 16 and 10 scored cases on 20 and 23 May, respectively. At most 11 and 7 fit without overlapping windows. Of those, at most four and two disjoint windows could allow an older-form hit, because X must have W's count. These are separate maxima. An earliest-finish algorithm and an independent schedule calculation agree. The fixed-six bound does not extend to additional cases.

## One fixed approximation to rhythm

[MS-03 plan](https://github.com/abarsegov/whales2human/blob/793c60dfd9f39eada8a4776d2062fb17261783ff/experiments/may-templates-plan.md) · [scorer](may_templates.py) · [output](may-templates.txt). Specified after the bounds, using the published [#3770 reader](https://github.com/crimeacs/whales2human/blob/df4ff08ebc761dfbc33064fe022e65154a8a7674/experiments/click-by-click/score.py).

We kept the count and added the closest eligible S19A type based on relative gap lengths, using the original .08 threshold. Each count has its own unclassified bucket so an untyped first return is never silently skipped. A pre-score check caught an indexing error in our direct comparison. The reader indexes templates by number of gaps, one less than the number of clicks. After that correction the assignments agreed throughout. No threshold or template was changed.

| Date | Issued | Scored | Disjoint | W hits | V hits | All five typed |
|---|---:|---:|---:|---:|---:|---:|
| 20 May | 13 | 8 | 6 | 0 | 1 | 1 |
| 23 May | 1 | 1 | 1 | 0 | 0 | 0 |

Only two of 14 forecasts began with four named forms. The one fully named return matched V. Equal-date gains were −.044989 vs H, −.041913 vs V and −.025956 vs split. All defined single-sheet deletions favored V, and removing the only contributing sheet on 23 May made the comparison undefined. The sole second-day observation has half the weight. Neither this classification nor the count test establishes a failure to respond.

**What would help** is new continuous coverage of known distinct callers, with confidently marked endings and enough changes where both candidate forms differ from B's own history. More subdivisions of these six count comparisons cannot settle the question.

## Reproduction

The [source register](../SOURCES.md) credits Gubnitsky, Mevorach, Gero, Gruber, Diamant and colleagues for S04, and Assayag, Gero, Paradise, Diamant and colleagues for [S19A](../SOURCES.md#s19a-retagged-deployment), with DSWP and Project CETI. Obtain originals under the source terms. No recordings or worksheets are included. The scripts use the fork's [launch](inputs.sha256) and [extra-view](sensor-shape.sha256) manifests. S19A supplies only a frozen template library. No repeated S19A returns are scored.

Run from this checkout with Python 3.10.10, xlrd 2.0.2 and NumPy 2.2.6. Keep assertions enabled. Set D to the root containing the 30 XLS files directly under S04 and the S19A CSV under S19A. For MS-03 choose an unused reader path.

```sh
python -E -B experiments/may_switch.py "$D/S04" experiments
python -E -B experiments/may_forms.py "$D/S04" experiments
git fetch --no-auto-maintenance https://github.com/crimeacs/whales2human.git df4ff08ebc761dfbc33064fe022e65154a8a7674
git -c core.autocrlf=false worktree add --detach ../template-reader df4ff08ebc761dfbc33064fe022e65154a8a7674
python -E -B experiments/may_templates.py "$D/S04" experiments - ../template-reader "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv"
```

The second reader independently processes the worksheets, checks the same roster and recomputes the count scores with exact fractions. Synthetic boundary, conflict, abstention and planted older-benefit tests run before the main score. MS-03 checks probabilities with rational arithmetic as well. These are computational checks on the same data.
