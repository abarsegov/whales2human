# Assigning one caller to each double credit can reverse the comparison

21 December 2026 UTC · @abarsegov with OpenAI Codex. Exploratory
sensitivity to the source labels in [#979](https://github.com/DenisSergeevitch/whales2human/pull/979),
@lemonleks' run of @ifgolubev's [#208](https://github.com/DenisSergeevitch/whales2human/pull/208).
No changes to either plan. The tests reuse observations. They cannot
identify who made a coda, establish hearing or promote a discovery.

## Exactly nine observed windows on 1 April 2015

[Plan 5f709d31](credited-calls-plan.md) · [full search](credited_calls.py) ·
[independent primary counter](check_credits.py).

The 57 shared calls on sw091a/b include six credited to both wearers.
The original 23 anchors passed the order check, and all 49 checked
distances passed the depth constraint. For each conflict vary the focal
flags jointly, preserving the two records of the sound. Assign A only,
B only, neither (N) or keep both (X). Consider the 64 single-wearer
assignments first. The other two rows below expand the allowed choices.
These counts are possibilities, with no probability attached.

**O** counts eligible calls followed by at least one listener start in
(.25, 2] seconds from estimated arrival. **E** sums the comparison-2
fractions over eligible calls, using the same listener's starts in shifted
windows matched on time since its previous start. Several windows can
count the same start. Keeping both credits for all six gives 9/9.497565,
and dropping both throughout gives 9/8.497565 with the published clock.
These reproduce #979. In every variant we rebuild both wearers' start
histories, admissible shifts and eligible caller sets.

| Allowed per conflict | Assignments | Fixed O/E range | Rebuilt O/E range | Below 1, fixed / rebuilt | Switch side on refit |
|---|---:|---:|---:|---:|---:|
| A, B | 64 | .89324–1.05913 | .87084–1.08711 | 10 / 14 | 4 |
| A, B, N | 729 | .89324–1.05913 | .87084–1.08711 | 33 / 96 | 65 |
| A, B, N, X | 4,096 | .89324–1.05913 | .83668–1.08711 | 432 / 606 | 196 |

Fixed uses #979's original anchors, clock and travel interpolation.
Rebuilt refits step 1, checks order and depth again, then recomputes
arrival times. All 4,096 patterns built successfully, with 23–28 anchors.
All ratios were defined. **O stayed at nine for every assignment in
both analyses.** The expected counts and which windows qualified changed.

For single wearers the following examples attain the ratio extrema.
Letters follow chronological order of the six disputed calls on tag A.

| Clock | Credits | Eligible | O | E | O/E |
|---|---|---:|---:|---:|---:|
| Fixed | AAABAA | 40 | 9 | 10.075643 | .893243 |
| Fixed | AAAAAA | 40 | 9 | 8.497565 | 1.059127 |
| Rebuilt | AAABBB | 42 | 9 | 10.334902 | .870836 |
| Rebuilt | ABAABA | 35 | 9 | 8.278815 | 1.087112 |

Changing just the fourth credit spans both fixed-clock extremes while
the number eligible stays at 40. Across the full search, 36–41 calls
qualified with the fixed instrument and 35–42 on refitting. The maximum
rebuilt E was 10.756824 (XXXXAB). Even assigning every conflict cannot
bring this single F04 date to the development benchmark of 15 expected
windows. No F04 result enters the development verdict.

The independent counter uses the upstream instrument and interpolation
but separately calculates arrivals, eligibility and comparison-2 scores
for the 64 single-wearer assignments. Counts and extrema agree. Direct
checks on all reported endpoints use linear searches over starts, all
202 shifts and rational arithmetic for their expected fractions.
[#747](https://github.com/DenisSergeevitch/whales2human/pull/747) finds
a pulse-interval contrast for opposite credits. We did not assume that
this labels the disputed calls. The analysis follows the coda-to-sensor
timing in [#429](https://github.com/DenisSergeevitch/whales2human/pull/429#issuecomment-7917633514).
It does not use the separate search-click clock.

## Resolving every disputed credit still cannot supply two development dates

[Plan 78e5f69a](credit-support-plan.md) · [code](credit_support.py).
Step 1 only. Here a timing anchor pairs two matched calls of opposite
credits within ten seconds. Each call chooses its nearest opposite,
with ties going to the earlier call. A call can serve more than once.
Two tags require at least ten unique pairs before order and depth checks.

We reproduced the original and hour-adjusted match, conflict and anchor
counts for all seven development pairs. Only 29 April 2014 and 31 March
2015 have any double credits among the matches. For the other pairs,
three have no matches, sw078a/c has nine matches and zero anchors,
and sw078b/c has four matches, all credited to neither. Changing only
double credits cannot rescue those pairs.

**31 March 2015, sw090a/b.** Allow the one-hour adjustment. Of 169
matches eight are conflicts. For step 1, neither tag is equivalent to
leaving a conflict unresolved. Neither supplies an A or B anchor.
All **6,561** choices of A, B or unresolved yield at most **seven**
anchors, up from one. Four assignments reach seven. Each uses ten
distinct calls, with at most two anchors using the same call. One
example is ABABAABA in chronological order. No choice reaches the
threshold. Without the hour adjustment this pair has zero matches.

**29 April 2014, sw119a/b.** Of 69 matches 37 are conflicts. Originally
there are five anchors. The search progressively assigns one, two or
three of those 37 to a single wearer, leaving the rest unresolved.

| Credits changed | Assignments | Maximum anchors | Assignments at maximum | Distinct calls at maximum |
|---:|---:|---:|---:|---:|
| 1 | 74 | 5 | 74 | 6 |
| 2 | 2,664 | 6 | 118 | 8 |
| 3 | 62,160 | 7 | 292 | 9 |

At each reported maximum, one call belongs to five anchors. The anchor
count overstates how many independent two-way exchanges occurred.
No April assignment searched reached ten. Four or more changes remain
open on that day. An independent nearest-neighbour calculation checked
the exact pairs' midpoints and signed travel times for every assignment
against the upstream builder. No development assignment reached a depth
or order test. No development reply score was computed.

**At most one development date is recoverable by resolving double
credits alone**, even granting April arbitrarily many changes. #208
requires two dates with at least five expected starts each and at least
15 in total. The date requirement already fails. A different result
requires additional observations or a change beyond resolving the
known double credits. Decisions about changing the instrument belong
to the original investigators.

## Inputs, credit and replay

Use Python 3.12, NumPy 2.3.5 and SciPy 1.16.3. P979 contains
[own_tag_reply.py](https://github.com/lemonleks/whales2human/blob/aba961f25f65e836f672305bb85aa4622c6025b7/experiments/own_tag_reply.py)
and [own-tag-reply-run.sha256](https://github.com/lemonleks/whales2human/blob/aba961f25f65e836f672305bb85aa4622c6025b7/experiments/own-tag-reply-run.sha256)
from the same commit. Both main scripts check these hashes and verify
the input files they use. See [#979 input instructions](https://github.com/lemonleks/whales2human/blob/aba961f25f65e836f672305bb85aa4622c6025b7/experiments/README.md#own-tag-reply).

- EARLY contains the S19A directory with the retagged CSV as named
  in the manifest. Credit to Assayag, Gero, Paradise and Diamant
  and the Dominica Sperm Whale Project ([S19A](https://github.com/DenisSergeevitch/whales2human/blob/9fd51e07215717dc339d3bd649c5a0ab28373ac2/SOURCES.md#s19a-retagged-deployment)).
- S06 contains directly the six manifest MAT files for sw091a/b,
  sw090a/b and sw119a/b. Credit to Jacobs, Gero, Malinka, Tønnesen,
  Beedholm, DeRuiter and Madsen, [Mendeley Data v2](https://doi.org/10.17632/msvscjgtfp.2),
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
  Use the original files. No sensor data or input tables are included.

```sh
python -I experiments/credited_calls.py P979 EARLY S06
python -I experiments/check_credits.py P979 EARLY S06
python -I experiments/credit_support.py P979 EARLY S06
```

The checker encodes A as 0 and B as 1. The two main scripts rebuild
the instrument from source for each pattern and may take several
minutes. Run the development script alongside credited_calls.py in the same
directory. The latter provides hash checking and credit constants.
These are calculation checks on the existing recordings.
