# The previous follower and turn order tied from the first mark

22 December 2026 UTC · @abarsegov with Codex · [plan](follower-at-onset-plan.md)
9ab741f8 · [scorer](follower_at_onset.py) 4e615bdf · [independent recount](follower_recount.py).
Exploratory audit of [#1086](https://github.com/DenisSergeevitch/whales2human/pull/1086)
using the same labeled calls.

The prior follower was more useful than the most recent other label
before waiting for the third click. **The prior follower and a simple
turn-order rule got the same number right.** Dropping early starts
did little to explain the recency comparison. The replay did not
supply enough disagreements to distinguish the rules.

## Who is next?

At the first mark of a call by A, take the two other labels most
recently heard within 30 seconds in the same recording and bout.
F is the label immediately following A's previous call X. As in #1086,
F must be one of the candidates and have begun 0.1–4 s after X's
third click. All that history must be available at A's first mark.
The turn-order heuristic takes the more recent candidate if one
onset intervened between X and A and the older candidate otherwise.
This heuristic had been proposed after seeing the parent results.

The outcome is the very next recorded start, never skipping an
intervening event. A choice is a unique start by a candidate 0.1–4 s
after the stated origin. The last column divides the difference in
hits by **all forecasts in the row**, including nonchoices.

| Development roster | Origin of target | Issued | Choices | F hits | Recent | Order | F minus recent, points |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| All first marks with required history | First | 253 | 168 | 119 | 90 | 119 | +11.46 |
| Removed before click three | First | 45 | 31 | 13 | 11 | 13 | +4.44 |
| Retained through click three | First | 208 | 137 | 106 | 79 | 106 | +12.98 |
| Same retained calls, original #1086 | Third | 208 | 144 | 111 | 83 | 111 | +13.46 |
| Wait X's opening duration | First | 213 | 141 | 109 | 81 | 109 | +13.15 |
| Same timer survivors | Timer | 213 | 147 | 113 | 84 | 113 | +13.62 |

Of 45 lost forecasts, one had an invalid opening. On the other 44
there was a start before or at click three. Of these, 30 were
eligible choices (12/10/12 hits), eight were too early even from
onset, and six were outside the pair. Only 44 of the parent study's
466 early-start exclusions had the necessary prior history. Among
all 253 there were 33 without a timely mark, 23 repeated senders,
21 outsiders and eight early starts. The 208 retained calls had
33, 23, 15 and zero, respectively, under the original onset clock.
Re-anchoring those 208 gave 17, 30, 13 and four. Missing coverage
does not establish silence.

## Falsification

- Selection moved the F advantage by **+1.52 points**, short of
  the planned five. It was +.86 with equal date weights and at
  least +.68 after any one date omission. The 31 removed choices
  span five dates. With disjoint rows the shift was **−3.39**
  (73 initial and 57 retained decisions). Raising minimum lag to
  300 ms gave +1.52. Applying the guarded release limits to the
  whole observation window on the six dates with limits gave +1.81.
- Keeping the original 253 as denominator, exclusion removed two
  net hits (−.79 points) and retiming added one (+.40). Waiting
  for the previous opening duration without using A's gaps also
  gave similar counts. The two waits can select different calls.
- March 2 supplied 204/253 forecasts and 63 of 67 scored disagreements
  between F and recency. Elsewhere F, recency and order got 21,
  19 and 19 right out of 49 forecasts. F minus order at onset was
  zero pooled and +4.20 points by date. One date omission took it
  to −.42. Twenty scored disagreements spanned four dates. F failed
  the requirement to beat both alternatives consistently.
- On the seven other dates there were 15 forecasts at onset. Nine
  had no timely start, two were too early and one was tied. Waiting
  for click three or the prior timer left 13 forecasts. Just three
  choices remained under every rule. The forecasts agreed on those
  choices and got two right. Both replay comparisons lack support.

## Scope and replay

The 14 selected tags cover one per date. The private audit groups
views by Tag/REC/Bout and day. Its interval limits are observed mark
bounds. All dates are reused. The [S19A ledger](https://github.com/DenisSergeevitch/whales2human/blob/24e87d89ef53be32e6cc14d751603adbe53aa674/SOURCES.md#s19a-retagged-deployment)
records overlap with S01. Simultaneous views are not extra trials.
Times and local roles come from the same annotations, with no
independent caller, movement, arrival-path or hearing check. The
analysis assumes A's local role at its onset. It cannot establish
a preferred partner. Forecasts survived dropping later starts and
substituting for opening gaps unavailable at issue. Every retained
decision and its third-click outcome matched the parent implementation.
A second parser reconstructed the main aggregate counts separately.

Use Python 3.12 with assertions on. P is this folder, Q is the pinned
[returning_partner.py](https://github.com/rtalyutin/whales2human/blob/0503b59569d1395868acc9fa8f6f535b46076898/experiments/returning_partner.py)
using LF, and D is [the authors' table](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv).
Run privately. The source file and view ledger stay local.

```sh
python -IB "$P/follower_at_onset.py" "$Q" "$D"
python -IB "$P/follower_recount.py" "$D"
```

Credit @rtalyutin for the prior rules and roster. [Assayag,
Gero, Paradise and Diamant](https://doi.org/10.1080/09524622.2026.2684665),
field data by the Dominica Sperm Whale Project.
