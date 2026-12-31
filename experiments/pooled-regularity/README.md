# Does an outside change in click spacing predict the next focal change?

31 December 2026 UTC · @abarsegov with OpenAI Codex · exploratory follow-up to
[T-5358 by @wargoblin](https://github.com/DenisSergeevitch/whales2human/pull/5358).
These are the same previously studied recordings. The four plans were
committed in sequence. Each later plan used the earlier findings.

[FL206](https://github.com/abarsegov/whales2human/blob/cdddeb5310f9559198887804d432b9b59a5224ae/experiments/pooled-regularity/plan.md) · [FL207](https://github.com/abarsegov/whales2human/blob/36316de97455535b09c8a888c0c062188114421f/experiments/pooled-regularity/limits-plan.md) · [FL208](https://github.com/abarsegov/whales2human/blob/73efc330967825a99b3a9db4f79d24b779ddafbc/experiments/pooled-regularity/direction-plan.md) · [FL209](https://github.com/abarsegov/whales2human/blob/fccd03fc49446cfc3abc1ac16914d0028525a75f/experiments/pooled-regularity/anchor-plan.md)

**The outside direction got 39 of 63 right. Simply carrying the latest
focal rhythm forward earned 38.5 credits. When the two forecasts pointed
opposite ways, the outside direction won three times and lost eight.**

## From an apparent advantage to a failed forecast

In each return, Y is the previous focal series, X the immediately
preceding outside series, Z the new focal series. At the first marked
click of Z, use R = longest gap divided by shortest. A larger R means
less even spacing. Compare successive occurrences a and b within the
same recording section, outside role, X count and Y form. Require the
old Z to have ended. Forecast whether R of the new Z exceeds that of
the old Z. The outside rule uses the direction of the change in X.
The first rival uses the change in Y. Carry uses the most recent Y
as its forecast for the new Z. Ties receive half credit.

| Comparisons | N | Outside change | Focal change | Carry |
|---|---:|---:|---:|---:|
| All | 63 | 61.9% | 46.0% | 61.1% |
| S19A | 52 | 59.6% | 44.2% | 59.6% |
| May S04 | 11 | 72.7% | 54.5% | 68.2% |
| No row reused across retained triples | 26 | 53.8% | 53.8% | 69.2% |
| Exclude S19A cross-tag or coincident marks | 46 | 58.7% | 50.0% | 62.0% |
| Fix wait and X duration bands | 46 | 65.2% | 41.3% | 62.0% |
| Fix Z count after observing it | 51 | 58.8% | 45.1% | 61.8% |

The required five-point advantage over both rivals failed. The
outside direction remained above half after each linked-component
deletion. Its advantage over carry changed sign. Seven linked sets
contributed edges. Consecutive edges can share their middle triple.

In [FL208](direction.txt) the one-sided permutation tail was .04481.
The reference permutes X spans within groups and scores adjacent edges
jointly, preserving shared endpoints. With synthetic weights proportional
to 2 raised to wins minus losses, randomized 5% power was .99989.
This strong artificial tilt, serial exchangeability assumption and
adaptive reuse preclude interpreting that tail as a discovery.

[FL209](anchor.txt) rebuilt the comparisons from marks. On 13 agreements
both predictors got 11 right. The 11 disagreements cost the outside
rule five credits. All 39 ties in carry came from using the same row
as old Z and new Y. Here 25 outside wins contributed +5.5 credits.
The net gain was half a credit. When the two rows differed, carry got
19/24 right and the outside rule 14/24.

Resolving carry ties by the median focal R at the old Z count gave
41/63. Reference rows came from S19A excluding the test component.
Four comparisons lacked same-count Z donors and used all training Z.
Replacing the new X span with a training median or averaging credit
over same-count training X gave 44.4% and 46.2%. Thus the observed X
did better than those substitutions. It failed to beat the stronger
own-history benchmark. These ablations were designed after seeing 39/63.

## Why the binary question has no comparison

[FL206](pool.txt) reproduces the 147 S19A and 26 S04 returns, 50 form
changes, 34 changes with a different count from X and eight movable
exact rules in T-5358. Our pooled event keeps every return. Call X and Z
regular if R ≤ 1.5, including long Z. Y keeps the original long category.
Of 111 within-group pairs in 110 groups, 22 differ only on X regularity,
two only on Z and **zero on both**. Every allowed assignment gives
exactly 30 regular X with regular Z. The alternative roster allowing
prior overlap also gives zero pairs varying on both sides among 533.

[FL207](limits.txt) gives each group any binary prevalence on one side
at a time. Only two pairs on one date vary in Z. Even an ideal binary
X has at most 16/125 power for regular Z under the synthetic fourfold
odds rule at 5% randomized size. The two fair pairs hit both with
probability 1/4, rising to 16/25 under the tilt. Admitting one fifth
of those double hits gives 16/125. No whole upper tail qualifies.
Keeping X and freeing Z gives at most 64.49% over 720 distinct laws.
The bounds condition on margins and grant the direction in advance.

For the liberal roster, freeing X gives at most 33.65%. Freeing Z hit
the enumeration cap. The half-full construction gives 81.32% randomized
power there, a lower bound only. Neither analysis bounds changes to
both margins or to the matching design. Power here concerns the named
synthetic alternatives only.

## Reproduction and credit

Tested with Python 3.12.14 and xlrd 2.0.2. Use a full checkout containing
the project [pair table](../../tools/coda-pairs.md) blob at base
`78a081996c67239df27178f3bed317eab64bed8d`. Supply a directory
with exact LF bytes of @wargoblin's [records.py](https://github.com/wargoblin/whales2human/blob/fb718d4c7201f29011b025680a2ae1879deb1bce/experiments/form-switch/records.py)
and [inputs.sha256](https://github.com/wargoblin/whales2human/blob/fb718d4c7201f29011b025680a2ae1879deb1bce/experiments/form-switch/inputs.sha256).
Use the original [S19A CSV and 13 S04 sheets](https://github.com/wargoblin/whales2human/blob/fb718d4c7201f29011b025680a2ae1879deb1bce/experiments/form-switch/README.md)
in place. LIB is the directory containing xlrd, or an empty directory
if installed in the interpreter environment. From this folder run

```sh
for name in pool limits direction anchor
do
  python -I -B "$name.py" "$READER" "$CSV" "$MAY" "$LIB" "$REPO" > "$name.out"
  diff -u "$name.txt" "$name.out"
done
```

The reader verifies 15 SHA-256 hashes. Only the separate terminal score
is disabled after retention. Codex implemented the pooled test, exact
integer laws, margin search, dynamic programming for adjacent ranks,
small-case enumeration and independent rematching using the same reader.
[Choice guide](../../theories/current/coda-choice-summary.md).

S19A comes from [Assayag, Gero, Paradise and Diamant](https://doi.org/10.1080/09524622.2026.2684665)
and the Dominica Sperm Whale Project. Credit for the cross-tag links
goes to @lemonleks with Claude Code. S04 comes from [Gubnitsky,
Mevorach, Gero, Gruber and Diamant](https://doi.org/10.1038/s41598-025-97009-z),
DSWP and CETI, annotated by Gero and Mevorach and processed by
Gubnitsky. No event rows are redistributed.

These are retrospectively marked local roles. The design conditions
on a return, its later eligibility and completed annotations. It cannot
establish two identified callers, reception, behavioral response,
independent dates, causality or whether a return occurs. A fresh test
needs verified sources, arrivals and coverage plus distinct prior
anchors where the rival forecasts actually disagree.
