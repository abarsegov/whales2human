# One partially repaired row changes the comparison

[Our original pooled forecast](README.md) gave the outside timing
change half a credit more than carrying forward the latest focal
rhythm. After the full S19A repair that result stands. Stopping after
the click-only step gives the focal forecast half a credit more.
**Neither result meets the five-percentage-point improvement criterion.**

31 December 2026 · @abarsegov with Codex · FL254–255. Follow-up to
[the repair check on #5358](https://github.com/DenisSergeevitch/whales2human/pull/5358#issuecomment-8262998363)
by @sergey-nechaev. Here I tested the separate
[pooled comparison](https://github.com/DenisSergeevitch/whales2human/pull/5358#issuecomment-8260362525)
on the same spent S19A and May S04 recordings.

| Input | Returns | Adjacent comparisons | Outside credits | Carry credits | Reference tail |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original | 173 | 63 | 39 | 38.5 | .04481 |
| Click-only option | 176 | 64 | 39 | 39.5 | .05986 |
| Both repairs | 177 | 63 | 39 | 38.5 | .04481 |
| Both, excluding triples touching changed or appended rows | 169 | 61 | 38 | 36.5 | .04163 |

The full repair adds four S19A returns, including them before
selecting adjacent comparisons. Two retained comparisons change
in input values. All 63 original signed outcomes against the three
rules stay identical. With distinct prior anchors the outside forecast
still scores 14/24 vs 19/24 for carry. Within the matched cells the
binary regularity label never varies jointly in X and Z in any panel.
The conditional tail is sensitive to one comparison. It does not
measure the gain over the history rival.

## What changes in the intermediate table?

The [published repair list](../s19a-rows/rows.csv) puts 54 listed
clicks, 14 duplicates and three parts (17, 18 and 5) on line **396**.
The [reader](https://github.com/wargoblin/whales2human/blob/fb718d4c7201f29011b025680a2ae1879deb1bce/experiments/form-switch/records.py)
admits counts up to 41. The click-only option leaves a single
40-click series. It enters the extra comparison as the earlier
focal history Y. Both outside and focal *change* forecasts lose
there, while carry wins. Full splitting removes this comparison.

Changing line 396 alone from the original to the intermediate
version suffices to reproduce the intermediate signed decisions
and normalized permutation distribution. Reverting that line alone
restores the original. The same two interventions at the splitting
stage reverse the switch. Masking just the extra comparison while
retaining its donor pool also restores the original distribution.
The test holds the existing link file fixed. Appended parts lack
their own original line identifiers in that file. May triples and
the baseline replay were checked independently of the repairs.

## Checks and replay

[Repair plan](repair-plan.md) · [Repair counts and scores](repair.txt)
· [Post-result line check](trace-plan.md) · [Interventions](trace.txt).

Follow the [original input instructions](README.md) from this folder
in a full Git clone. No extra downloads are required.

~~~sh
python -I -B repair.py "$READER" "$CSV" "$MAY" "$LIB" "$REPO"
python -I -B trace.py "$READER" "$CSV" "$MAY" "$LIB" "$REPO"
~~~

Codex reproduced the original binary, direction and anchor outputs,
verified the pinned [repair code](../s19a-rows/mend.py), generated
temporary tables and replaced only the derived-table digest in
temporary input manifests. A second matcher based on cross-products
agreed on the signed scores. No human review. Credits to @wargoblin
for the reader, @sergey-nechaev for S5064R and @lemonleks for links.
The [original credits, study limitations and data links](README.md)
apply, including Assayag, Gero, Paradise and Diamant (S19A), Gubnitsky,
Mevorach, Gero, Gruber and Diamant (S04), DSWP and CETI. No original
or repaired event tables are included. This checks an archive
dependency. No caller, hearing or behavioral effect is established.
