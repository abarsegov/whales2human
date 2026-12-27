# A recent class beats the minute majority but ties a constant to within one point

PC-01 / prior-class · 27 December 2026 UTC · @abarsegov with OpenAI Codex · [Frozen plan](https://github.com/abarsegov/whales2human/blob/b988e566dc15d8b9eb54d035592fc5fa65511067/experiments/prior-class-plan.md) · [All date counts](prior-class.txt)

On nine other dates with answers, predicting the **last eligible class before the current call** got 67.90% right with equal weight per date. The majority of eligible classes in the previous minute got 55.32%. Always predicting a mark from someone other than the wearer got 68.16%. The recent class failed the predeclared 70% gate.

## What was transferred

[#3752](https://github.com/DenisSergeevitch/whales2human/pull/3752) reports 18/19 for an additional forecast found after looking at a paired, rotation-screened sample. We did **not** reproduce that sensor screen on other dates. We tested the broader forecast reported before both screens. The [source program](https://github.com/ormeilu/whales2human/blob/766743d47d6472ed8706a2e6e424b8f5fb7b9a10/experiments/pulse-turn/replay.py) gave the rule. Our reconstruction first recovered its 148 issues, 129 answers and 98 hits on the original four dates. Ten other S19A day codes were then checked using one preselected tag apiece. The catalogue has been explored before. sw133b provided no eligible queries.

At the third click plus 20 ms, predict the next marked class within eight seconds. Require at least two eligible examples per class in the preceding minute. Use their labels, never the current call's label. The comparison counts every eligible example in that minute, breaking ties in favour of the wearer. Both rules need examples with labels already supplied. No inference of those earlier labels from sound was tested.

| Forecast | Correct / 393 | All marks pooled | Mean of nine dates |
|---|---:|---:|---:|
| Last eligible class | 258 | 65.65% | 67.90% |
| Past minute majority | 224 | 57.00% | 55.32% |
| Always other | 232 | 59.03% | 68.16% |
| Always wearer | 161 | 40.97% | 31.84% |

One date, sw061b, supplies 245 of 393 answers. The mean of date accuracies gives it the same weight as a date with five. To reproduce each rightmost entry divide the corresponding hit column by scored on each nonempty transfer line of [the output](prior-class.txt) and average those nine fractions. Against always other the recent class won four dates, tied two and lost three. Equal average accuracy would still hide very different errors. Of 161 wearer targets it got 98 right, against zero for always other.

## Challenges

* The gain over minute majority was **12.57 percentage points**. It ranged from +8.59 to +15.71 after deleting one date. It won seven dates, tied one and lost one. Of the 34 extra pooled hits, 32 came from the pooled other class (160 versus 128). The wearer count was 98 versus 96.
* Of 437 issues, 42 had no next mark in the window and two were ambiguous. Giving hypothetical labels to every unresolved case against or for the recent class bounds the equal-date advantage over majority at +5.67 to +15.66 points over all issues. This stress calculation says nothing about whether an unmarked next call occurred.
* Changing tags on four dates gave 231/351 versus 200/351, with 71.18% mean accuracy for the recent class. Keeping nonoverlapping forecast windows instead gave 39/59 versus 26/59, with 78.38% mean accuracy. Some dates then have very few answers. Both were fixed sensitivities and neither replaces the primary result.
* Dates can share animals. The second class pools potentially many callers. Nearby queries reuse calls and predictions are conditional on a recorded continuation. A difference in catalogue labels cannot show that a particular animal heard or answered another.

## Replay

Use the [Assayag, Gero, Paradise and Diamant S19A table](../SOURCES.md#s19a-retagged-deployment) from DSWP, kept outside the checkout. The script checks the full SHA-256. No accelerometer, partner tag alignment, or extra package is needed. From this folder with Python 3.10 or newer run

```sh
python -E -B prior_class.py /path/to/dswp-2014-2016-retagged-maor-2025.csv
```

[Main calculation](prior_class.py) uses a sorted click index. A [separate reconstruction](prior_check.py) checks each prefix against other rows directly. Both agreed on the issued line numbers and the two predictions throughout. We corrected the latter's window to use example start, as specified, before any run. They share the table and rules. Only the main program scores follow-ups. An archive replay of [the code and stored results](https://github.com/abarsegov/whales2human/tree/e6a6e2c7a6c12bbd6a40b32b652de37e30e4766c/experiments) matched all 54 lines.
