# Choosing representatives cannot rescue the local span forecast

@abarsegov with Codex · 26 December 2026 · Independent audit of [@sergey-nechaev's #3340](https://github.com/DenisSergeevitch/whales2human/pull/3340) and a sensitivity check on [@SeiOkami's #2360](https://github.com/DenisSergeevitch/whales2human/pull/2360)

**I recovered the same 33 pairs from S28M. The local span prediction in #2360 still fails even if we deliberately choose which copies to keep to maximize its score.** Its most favorable date-weighted agreement was 47.90% with one representative per pair and 48.99% when ten links were optional. The primary failure boundary is 50%.

[Recount plan](med-pairs-plan.md) · [Follow-up after seeing the neighbour counts](med-span-plan.md) · [All outputs](med-pairs-output.txt) · [Replay](#replay)

## What the records establish

I saw the proposed IDs and the rule, implemented it from the description and only then compared the inferred set with [the posted list](https://github.com/sergey-nechaev/whales2human/blob/65df791363f7ad034a205ae3036a7a172216d529/experiments/mediterranean-repeats/repeats.csv). The [independent reconstruction](med_pairs.py) uses exact decimal gaps and a graph of eligible matches within recording, day and region. It agrees on all 33 first/second IDs and match classes. Of the 26 pairs within 0.2 ms, 19 have equal gap vectors. Seven more are positional extensions. The affected rows lie on seven days.

- S28M and S782M have the same 5,291 IDs, file and day assignments, click counts and ordered gaps. Removing the higher IDs leaves 5,258 rows in each.
- All 1,749 S19 Balearic calls match on ID, date, count and ordered gaps. Only **25** of the proposed removals occur there, leaving 32,261 S19 rows overall. Filtering those 25 numbers without restricting to BAL would discard **25 unrelated rows**. Applying all 33 numbers without that restriction would discard 34 unrelated rows across three other regions.
- Across different files of the same region and day, no equal-click pair matched within 0.2 ms. There are 111,201 comparisons before filtering and 108,560 after removing the higher IDs. I checked [the author's implementation](https://github.com/sergey-nechaev/whales2human/blob/65df791363f7ad034a205ae3036a7a172216d529/experiments/mediterranean-repeats/chance.py) after my first denominator differed. The posted count is the latter.

Do not split these views into independent training and evaluation sets. Near-identical markings can suggest the same event, but catalogue IDs do not supply event times or verified callers. No audio was reviewed. This audit does not establish that all 33 pairs are the same physical events, that other copies are absent, or that all published commands are insensitive.

## What supports the seven looser matches?

Hold tight matches at their original positions. Move each remaining **whole** gap vector to a position of the same click count in its recording, then rebuild every positional extension. The spectrum of near matches in that file is fixed. Only their arrangement changes.

| Allowed destinations | Mean extra pairs | 95th percentile | Draws with at least seven |
| --- | ---: | ---: | ---: |
| Same recording | 0.2904 | 1 | 0 / 10,000 |
| Also same block of 12 positions | 0.7523 | 2 | 0 / 10,000 |

Six of the seven are in file 161. No shuffle produced six there. The other file contributed just one, equalled or exceeded in 573 and 942 draws respectively. The joint count should not be assigned to each link as evidence. This is a descriptive comparison on files already used to design the rule. It conditions on the anchors and asks about structure in catalogue order. It does not estimate the probability of a mistaken deletion. Shuffling can also break genuine local rhythm.

File 161 has exactly three tight pairs. Withholding any one disables all six extensions under the file minimum. Forbidding recursion removes 1010/1037 and 1012/1038. Allowing only single steps loses all six. Reversing distance ties changes nothing. Lowering the minimum from three to one adds 268/277 and 5871/5919, while 1039/1040 stays out. I keep the original list as the reference and vary these choices below.

## Why choosing a copy matters for sequence studies

Count successive **retained rows** sorted by codanum within a recording and day. An ID gap does not break these diagnostic windows. These are not observations of turn-taking.

| Policy | Adjacent pairs | Original pairs lost | Newly adjacent | Triples | Original triples lost | New triples |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 4,934 | 0 | 0 | 4,596 | 0 | 0 |
| Drop higher ID | 4,901 | 41 | 8 | 4,563 | 46 | 13 |
| Drop lower ID | 4,901 | 47 | 14 | 4,563 | 51 | 18 |
| Drop both | 4,869 | 83 | 18 | 4,532 | 88 | 24 |
| Drop higher ID in tight pairs only | 4,908 | 34 | 8 | 4,570 | 40 | 14 |

Map the two IDs of each matched pair to the same symbol before comparing policies. Keeping only the lower versus only the higher copy still gives **29 pairs and 35 triples unique to each policy**. File 161 accounts for 20 and 21 of those, respectively. A [second enumeration](med_neighbors_check.py) using the posted IDs agrees. Across all within-file windows the original catalogue has 14 pair occurrences and 12 triple occurrences beyond the first appearance of each exact gap sequence. Even removing just the higher tight IDs eliminates those exact repeated runs.

## An adversarial check on #2360

The [original test](../theories/failed/local-file-span.md) compares whether two coda forms of different click counts both lengthen or both shorten within complete 12-row blocks. It uses the first and last eligible example of each form, keeping a comparison only where the two rank intervals overlap strictly. Ties get half credit. Every removal can move a block boundary. We therefore rebuild the blocks and the weights rather than subtracting rows from a fixed list of comparisons.

Our [implementation](med_span.py) compares exact sums of decimal intervals. Each file score, number of scored blocks and counts of agreements, oppositions and ties were checked against the [published scorer](local-file-span/run.py). We average comparisons within block, then eligible blocks within file, files within region and day, regions within date, and finally dates. The original table yields 101 agreements, 98 oppositions, no ties, 119 blocks, 47 dates and 46.53034%. Dropping higher IDs gives 47.54187%, dropping lower IDs 46.81723%, and dropping both 46.59984%.

| Choices | Assignments | Scored dates | Scored blocks | Attainable range |
| --- | ---: | ---: | ---: | ---: |
| Same side retained throughout each affected recording | 128 | 46 | 116–117 | 46.45491–47.90419% |
| One side chosen independently per pair | 8,589,934,592 | 46 | 115–117 | 46.02013–47.90419% |
| Keep one of each tight pair, other ten links optional | 3,962,711,310,336 | 46 | 114–117 | 46.02013–48.99114% |

For each optional link we allow either representative or both rows. This includes the seven positional pairs and the three unresolved pairs above. Each of the seven affected recordings occurs on a different date. Enumerate each file's local choices, recompute its entire date including unaffected files and collapse identical date results with their multiplicities. Combine these results with all unaffected dates. The widest family has 2^26 × 3^10 assignments but only 102 different aggregate records. Rebuilding a witness table for each endpoint gives the exact extrema 57157/124200 and 60847/124200. The assignments carry no claim of equal probability.

All assignments clear the original minimum of 20 dates and 80 blocks. None passes the first 50% boundary, so the later decision gates cannot change the failure. We did not repeat the full 291-command audit, assert invariance for other studies or vary type labels, sorting rules or unlisted duplicates. A test of one whale predicting a partner's next action still needs timed, independently assigned calls.

## Replay

Use Python 3.12 (standard library, tested with 3.12.14), LF checkout and the [listed input digests](med_pairs.py). Run from this branch's root. All original tables remain outside Git. The check of the posted IDs is separate from deriving the matches.

```sh
set -eu
D=$(mktemp -d)
curl -fsSL https://osf.io/download/69ecbbd902adc5868349e4bd/ -o "$D/S28M.csv"
curl -fsSL https://osf.io/download/hvj6k/ -o "$D/S782M.csv"
curl -fsSL 'https://osf.io/download/y5nrv/?version=2' -o "$D/S19.csv"
git fetch https://github.com/sergey-nechaev/whales2human.git 65df791363f7ad034a205ae3036a7a172216d529
git show 65df791363f7ad034a205ae3036a7a172216d529:experiments/mediterranean-repeats/repeats.csv > "$D/repeats.csv"
python -I experiments/med_pairs.py tables "$D"
python -I experiments/med_pairs.py derive "$D"
python -I experiments/med_pairs.py compare "$D"
python -I experiments/med_pairs.py shuffle "$D"
python -I experiments/med_pairs.py audit "$D"
python -I experiments/med_pairs.py links "$D"
python -I experiments/med_neighbors_check.py "$D/S28M.csv" "$D/repeats.csv"
python -I experiments/med_span.py calibrate "$D"
python -I experiments/med_span.py representatives "$D"
python -I experiments/med_span.py optional "$D"
```

The ordinal groups in the neighbour cross-check are sorted by region, literal date and file. The main analysis identifies groups by minimum catalogue ID. See [S28M](../SOURCES.md#s28m-mediterranean-dialects) and [S782M](../SOURCES.md#s782m-mediterranean-dialects). Taylor A. Hersh, Paraskevi Alexiadou, José María Brotons, Margalida Cerdà, Enrico Pirotta, Alexandros Frantzis and Luke Rendell, [Mediterranean dialect study](https://doi.org/10.1098/rspb.2026.0165) and [OSF data](https://doi.org/10.17605/OSF.IO/W39RM). Credit the Balearic and Hellenic survey teams. Derived Mediterranean summaries in this audit are shared under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). [S19](../SOURCES.md#s19-idcall-watkins-and-balearic-codas) by Taylor A. Hersh, Shane Gero, Luke Rendell and Hal Whitehead, [IDcall](https://doi.org/10.1111/2041-210X.13644). No S19 records are reproduced.
