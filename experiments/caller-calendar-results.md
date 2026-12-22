# Which day does a caller sequence belong to?

22 December 2026 UTC · @abarsegov with OpenAI Codex · audit of the Dominica comparison in [@boris-timofeenko’s #1805](https://github.com/DenisSergeevitch/whales2human/pull/1805)

**The order result survives correcting the dates. The direction decision depends on how the reference sequences are reversed.** Holding call labels fixed after rebuilding, the original procedure with 5,000 sequence reversals give 0.0178. Reversing all sequences from each day together gives 0.0508. The PR's 0.025 cutoff lies between them. This check concerns the comparison data from Dominica alone.

## Evidence for a date correction

[DR-01](caller-direction-plan.md) and [replay](dr1.txt) reproduce the raw result. The [original caller selector](https://github.com/boris-timofeenko/whales2human/blob/3ef35d348b34897badff7709005eea6be47110ad/experiments/call-entropy/score.py) groups Date as written, first to choose the tag with most rows, then to form sequences by local role. Three dates have both numeric March and מרץ. Hence the 17 units marked as dates in the first replay are **strings**, representing 14 calendar dates. This project has previously handled these variants in [#1443](../theories/failed/wearer-heard-type.md).

[DR-02](caller-calendar-plan.md) and [replay](dr2.txt) apply the calendar check. Following [#244](vowel_move.py), I matched 3,621 of 3,776 S19A rows by codaNUM2018 to S01 after dropping sw133b. Every one of the 22 remaining tags had a unique S01 date. All S19A date fields on each tag agreed after normalizing the month. For rows without a direct ID match this is a tag-level check.

| Day in 2015 | Selection by raw Date | Selection by calendar day |
| --- | --- | --- |
| 2 March | 324 and 946 rows on sw061b treated separately | 1,270 together on sw061b |
| 19 March | 182 sw078a and 58 sw078c | 182 sw078a |
| 31 March | 295 sw090b and 333 sw090a | 333 sw090a |

Selecting a single tag per day now retains 3,080 rows versus 3,433 before the gap and sequence filters. Dropping 353 rows is a consequence of sample selection. It does not mean all 353 are duplicate calls.

## How the scores change

I kept the #1805 seed 1 for clustering log interclick gaps and the rule of at least 20 calls per local role within day. The 5,000-draw reference reverses each such sequence independently. The date reference has one sign per calendar date. It preserves the relative direction of multiple sequences from that date. The statistic is the sum over pairs of letters of squared directional count difference divided by their total count, after collapsing immediate repeats.

| Sample | Sequences | Calls | Statistic | Reversing sequences | Reversing calendar days |
| --- | ---: | ---: | ---: | ---: | ---: |
| As published | 41 | 3,267 | 170.675 | 0.03459 | 0.13623 |
| Correct date before grouping and fitting | 33 | 2,930 | 156.158 | 0.01780 | 0.05078 |
| Same corrected sample, original letters | 33 | 2,930 | 154.602 | 0.09258 | 0.10913 |
| Corrected letters and focal role 1 only | 11 | 1,142 | 70.654 | — | 0.13281 |

In the rebuilt full sample 416 of 8,192 sign patterns met or exceeded the observed score after fixing one sign by symmetry. Leaving out each date without refitting letters gave tails from 0.02563 to 0.12305. This sensitivity is conditional on the label construction. [Denis's review](https://github.com/DenisSergeevitch/whales2human/pull/1805#pullrequestreview-6470555747) independently flags sensitivity to the clustering start.

Using the #1805 order estimator, the whole-sequence shuffled and actual scores changed from 2.086 and 1.257 to 2.257 and 1.434 bits per call. With repeats collapsed and only sequences of eight or more retained, the mean shuffled estimate minus the observed estimate was 0.1673 before and 0.2126 bits after rebuilding. In each case zero of 200 shuffles reached a score as low as observed, giving 1/201 by the plus-one convention.

The 33 sequences still span 179 gaps longer than 60 s between successive starts. Of the 33, 32 cross raw REC values. Those values alone do not define encounter boundaries. These are local label streams, with no guarantee of continuous observation or individual identity. Neither direction reference is a test of whether one whale's coda causes another's next action. Reversing dates assumes orientation exchangeability across dates under the null. A change in behavior over time can violate that assumption.

## Could simulation noise account for the difference?

[DR-03 plan](caller-exact-plan.md) and [results](dr3.txt). An integer count with bounds matched direct enumeration on 12 sequences and the full date count. On 33 independent sequences it reached the specified three-million-node limit, leaving a wide interval of 0.00681 to 0.80610. **The exact independent-sequence tail is unresolved.** The planned additional 200,000 independent draws gave 4,033 scores at least as large as observed, plus-one estimate 0.02017 with a 99% binomial interval of 0.01936 to 0.02099. This interval describes Monte Carlo uncertainty alone. The two reversal procedures give different decisions even allowing for the estimated sampling noise.

## Replay

From `experiments/` in this commit, set `S19A` to the [Assayag et al., DSWP](../SOURCES.md#s19a-retagged-deployment) file `dswp-2014-2016-retagged-maor-2025.csv` and `S01` to [Sharma et al., DSWP and Project CETI](../SOURCES.md#s01-dominica-dialogues) `DominicaCodas.csv`. Both file hashes are checked. Tested with Python 3.12.14, pandas 3.0.1, NumPy 2.3.5 and SciPy 1.16.3. No source tables redistributed.

```sh
python -I caller_direction.py "$S19A"
python -I caller_calendar.py "$S19A" "$S01"
python -I caller_exact.py "$S19A" "$S01"
```
